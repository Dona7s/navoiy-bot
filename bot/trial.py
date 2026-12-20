"""Bepul sinov darsi: bo'sh vaqtlar jadvali (content.yaml -> trial) va yozilishlar (data/bookings.json)."""
import json
import logging
import threading
import uuid
from dataclasses import asdict, dataclass
from datetime import date, datetime, time, timedelta
from pathlib import Path

from .storage import BERLIN

log = logging.getLogger(__name__)

DAY_CODES = {"du": 0, "se": 1, "cho": 2, "ch": 2, "pa": 3, "ju": 4, "sha": 5, "sh": 5, "ya": 6}
DAY_NAMES = {
    "uz": ["Dushanba", "Seshanba", "Chorshanba", "Payshanba", "Juma", "Shanba", "Yakshanba"],
    "ru": ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота", "Воскресенье"],
    "de": ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"],
}
DAY_SHORT = {
    "uz": ["Du", "Se", "Cho", "Pa", "Ju", "Sha", "Ya"],
    "ru": ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"],
    "de": ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"],
}
MONTHS = {
    "uz": ["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentabr", "oktabr",
           "noyabr", "dekabr"],
    "ru": ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября",
           "ноября", "декабря"],
    "de": ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober",
           "November", "Dezember"],
}
KEY_FMT = "%Y%m%d%H%M"


def now() -> datetime:
    return datetime.now(BERLIN)


def slot_key(dt: datetime) -> str:
    return dt.strftime(KEY_FMT)


def parse_key(key: str) -> datetime:
    return datetime.strptime(key, KEY_FMT).replace(tzinfo=BERLIN)


def fmt_date(dt: datetime, lang: str) -> str:
    """"Shanba, 10-yanvar, 10:00" ko'rinishida."""
    day, month = DAY_NAMES[lang][dt.weekday()], MONTHS[lang][dt.month - 1]
    if lang == "uz":
        return f"{day}, {dt.day}-{month}, {dt:%H:%M}"
    if lang == "ru":
        return f"{day}, {dt.day} {month}, {dt:%H:%M}"
    return f"{day}, {dt.day}. {month}, {dt:%H:%M} Uhr"


def fmt_short(dt: datetime, lang: str) -> str:
    """Tugma uchun qisqa: "Sha 10.01 · 10:00"."""
    return f"{DAY_SHORT[lang][dt.weekday()]} {dt:%d.%m} · {dt:%H:%M}"


def _hhmm(value) -> time:
    if isinstance(value, int):  # YAML 10:00 ni ba'zan son deb o'qiydi
        return time(value // 60, value % 60)
    h, m = str(value).strip().split(":")
    return time(int(h), int(m))


class Schedule:
    """content.yaml dagi `trial:` bo'limi."""

    def __init__(self, raw: dict | None):
        raw = raw or {}
        self.slots: list[tuple[int, time, int]] = []
        for s in raw.get("slots") or []:
            try:
                day = DAY_CODES[str(s["day"]).strip().lower()]
                self.slots.append((day, _hhmm(s["time"]), int(s.get("seats", 4))))
            except Exception:
                log.error("trial.slots da noto'g'ri qator: %r", s)
        self.closed: set[date] = set()
        for d in raw.get("closed") or []:
            try:
                self.closed.add(d if isinstance(d, date) else date.fromisoformat(str(d).strip()))
            except ValueError:
                log.error("trial.closed da noto'g'ri sana: %r", d)
        self.weeks_ahead = int(raw.get("weeks_ahead", 3))
        self.min_hours = float(raw.get("min_hours_before", 12))
        self.remind_time = _hhmm(raw.get("remind_time", "18:00"))
        self.duration = int(raw.get("duration_min", 60))
        self.place: dict = raw.get("place") or {}

    @property
    def enabled(self) -> bool:
        return bool(self.slots)

    def upcoming(self, at: datetime | None = None) -> list[tuple[datetime, int]]:
        """Kelgusi vaqtlar: (sana-vaqt, o'rinlar soni), vaqt bo'yicha tartiblangan."""
        at = at or now()
        earliest = at + timedelta(hours=self.min_hours)
        out = []
        for offset in range(self.weeks_ahead * 7 + 1):
            d = at.date() + timedelta(days=offset)
            if d in self.closed:
                continue
            for weekday, t, seats in self.slots:
                if d.weekday() == weekday:
                    dt = datetime.combine(d, t, tzinfo=BERLIN)
                    if dt >= earliest:
                        out.append((dt, seats))
        return sorted(out)

    def seats_for(self, dt: datetime) -> int | None:
        """Bu vaqt hozir ham jadvalda bo'lsa — o'rinlar soni."""
        for slot_dt, seats in self.upcoming():
            if slot_dt == dt:
                return seats
        return None

    def remind_at(self, dt: datetime) -> datetime:
        return datetime.combine(dt.date() - timedelta(days=1), self.remind_time, tzinfo=BERLIN)


@dataclass
class Booking:
    id: str
    user_id: int
    lang: str
    slot: str           # YYYYmmddHHMM (Berlin vaqti)
    child_name: str
    child_age: str
    phone: str
    parent: str         # Telegram ismi / @username
    created: str
    status: str = "active"   # active | cancelled
    reminded: bool = False
    confirmed: bool = False

    @property
    def dt(self) -> datetime:
        return parse_key(self.slot)


class Bookings:
    """Yozilishlar ro'yxati (data/bookings.json). Bot qayta ishga tushsa ham saqlanadi."""

    def __init__(self, data_dir: Path):
        self.path = data_dir / "bookings.json"
        self._lock = threading.Lock()
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            self.items: list[Booking] = [Booking(**b) for b in raw]
        except (FileNotFoundError, json.JSONDecodeError, TypeError):
            self.items = []

    def _save(self) -> None:
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps([asdict(b) for b in self.items], ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(self.path)

    def add(self, **fields) -> Booking:
        with self._lock:
            b = Booking(id=uuid.uuid4().hex[:8], **fields)
            self.items.append(b)
            self._save()
            return b

    def update(self, b: Booking, **fields) -> None:
        with self._lock:
            for k, v in fields.items():
                setattr(b, k, v)
            self._save()

    def get(self, booking_id: str) -> Booking | None:
        return next((b for b in self.items if b.id == booking_id), None)

    def taken(self, slot: str) -> int:
        return sum(1 for b in self.items if b.slot == slot and b.status == "active")

    def active_for_user(self, user_id: int, at: datetime | None = None) -> list[Booking]:
        at = at or now()
        return sorted((b for b in self.items if b.user_id == user_id and b.status == "active" and b.dt > at),
                      key=lambda b: b.slot)

    def upcoming(self, at: datetime | None = None) -> list[Booking]:
        at = at or now()
        return sorted((b for b in self.items if b.status == "active" and b.dt > at), key=lambda b: b.slot)

    def due_reminders(self, schedule: Schedule, at: datetime | None = None) -> list[Booking]:
        at = at or now()
        return [b for b in self.items
                if b.status == "active" and not b.reminded and schedule.remind_at(b.dt) <= at < b.dt]
