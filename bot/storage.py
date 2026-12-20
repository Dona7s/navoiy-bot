"""Ma'lumotlarni saqlash: Google Sheets (asosiy) + CSV (zaxira nusxa, har doim)."""
import asyncio
import base64
import csv
import json
import logging
import threading
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

log = logging.getLogger(__name__)
BERLIN = ZoneInfo("Europe/Berlin")


def now_berlin() -> str:
    return datetime.now(BERLIN).strftime("%Y-%m-%d %H:%M")


def _parse_credentials(raw: str) -> dict:
    """JSON matnni yoki base64 ko'rinishidagi JSON'ni qabul qiladi."""
    raw = raw.strip()
    if not raw.startswith("{"):
        raw = base64.b64decode(raw).decode("utf-8")
    return json.loads(raw)


class Storage:
    def __init__(self, data_dir: Path, sheet_id: str = "", credentials: str = ""):
        self.data_dir = data_dir
        self._lock = threading.Lock()
        self._sheet = None
        self._worksheets: dict[str, object] = {}
        if sheet_id and credentials:
            try:
                import gspread

                gc = gspread.service_account_from_dict(_parse_credentials(credentials))
                self._sheet = gc.open_by_key(sheet_id)
                log.info("Google Sheets ulandi: %s", self._sheet.title)
            except Exception:
                log.exception("Google Sheets'ga ulanib bo'lmadi — faqat CSV ishlatiladi")
        else:
            log.warning("Google Sheets sozlanmagan — ma'lumotlar faqat data/*.csv ga yoziladi")

    @property
    def sheets_ok(self) -> bool:
        return self._sheet is not None

    # ---------- yozish ----------
    async def append(self, sheet_name: str, headers: list[str], row: list[str]) -> bool:
        """Qator qo'shadi. Google Sheets'ga yozilsa True qaytaradi."""
        return await asyncio.to_thread(self._append_sync, sheet_name, headers, row)

    def _append_sync(self, sheet_name: str, headers: list[str], row: list[str]) -> bool:
        with self._lock:
            self._append_csv(sheet_name, headers, row)
            if not self._sheet:
                return False
            try:
                ws = self._worksheet(sheet_name, headers)
                ws.append_row([str(v) for v in row], value_input_option="RAW")
                return True
            except Exception:
                log.exception("Google Sheets'ga yozishda xato (%s)", sheet_name)
                self._worksheets.pop(sheet_name, None)
                return False

    def _worksheet(self, name: str, headers: list[str]):
        if name in self._worksheets:
            return self._worksheets[name]
        import gspread

        try:
            ws = self._sheet.worksheet(name)
        except gspread.WorksheetNotFound:
            ws = self._sheet.add_worksheet(title=name, rows=1000, cols=max(len(headers), 10))
        if not ws.row_values(1):
            ws.append_row(headers, value_input_option="RAW")
            ws.format("1:1", {"textFormat": {"bold": True}})
            ws.freeze(rows=1)
        self._worksheets[name] = ws
        return ws

    def _append_csv(self, sheet_name: str, headers: list[str], row: list[str]) -> None:
        path = self.data_dir / f"{sheet_name}.csv"
        new = not path.exists()
        with open(path, "a", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            if new:
                writer.writerow(headers)
            writer.writerow(row)

    def count_rows(self, sheet_name: str) -> int:
        path = self.data_dir / f"{sheet_name}.csv"
        if not path.exists():
            return 0
        with open(path, encoding="utf-8-sig") as f:
            return max(sum(1 for _ in f) - 1, 0)


class UserPrefs:
    """Foydalanuvchi tanlagan tilni eslab qoladi (data/users.json)."""

    def __init__(self, data_dir: Path):
        self.path = data_dir / "users.json"
        self._lock = threading.Lock()
        try:
            self._data: dict[str, dict] = json.loads(self.path.read_text(encoding="utf-8"))
        except (FileNotFoundError, json.JSONDecodeError):
            self._data = {}

    def get_lang(self, user_id: int) -> str | None:
        return self._data.get(str(user_id), {}).get("lang")

    def set_lang(self, user_id: int, lang: str) -> None:
        with self._lock:
            self._data.setdefault(str(user_id), {})["lang"] = lang
            self._data[str(user_id)]["seen"] = now_berlin()
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(self._data, ensure_ascii=False), encoding="utf-8")
            tmp.replace(self.path)

    def __len__(self) -> int:
        return len(self._data)
