"""Sozlamalar — hammasi muhit o'zgaruvchilaridan (.env fayl yoki Railway "Variables") olinadi."""
import os
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:  # pragma: no cover
    pass

BASE_DIR = Path(__file__).resolve().parent.parent


def _int(name: str, default: int = 0) -> int:
    value = os.getenv(name, "").strip()
    try:
        return int(value) if value else default
    except ValueError:
        raise SystemExit(f"{name} raqam bo'lishi kerak, hozir: {value!r}")


@dataclass(frozen=True)
class Config:
    bot_token: str
    admin_chat_id: int
    admin_ids: frozenset[int]
    google_sheet_id: str
    google_credentials: str
    anthropic_api_key: str
    ai_model: str
    ai_daily_limit: int
    content_path: Path
    data_dir: Path

    @property
    def ai_enabled(self) -> bool:
        return bool(self.anthropic_api_key)

    @property
    def sheets_enabled(self) -> bool:
        return bool(self.google_sheet_id and self.google_credentials)


def load_config() -> Config:
    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        raise SystemExit("BOT_TOKEN topilmadi. .env fayliga yoki Railway Variables'ga BOT_TOKEN qo'shing.")
    admin_ids = frozenset(
        int(x) for x in os.getenv("ADMIN_IDS", "").replace(" ", "").split(",") if x.lstrip("-").isdigit()
    )
    data_dir = Path(os.getenv("DATA_DIR", BASE_DIR / "data"))
    data_dir.mkdir(parents=True, exist_ok=True)
    return Config(
        bot_token=token,
        admin_chat_id=_int("ADMIN_CHAT_ID"),
        admin_ids=admin_ids,
        google_sheet_id=os.getenv("GOOGLE_SHEET_ID", "").strip(),
        google_credentials=os.getenv("GOOGLE_CREDENTIALS_JSON", "").strip(),
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY", "").strip(),
        ai_model=os.getenv("AI_MODEL", "claude-opus-5-5").strip(),
        ai_daily_limit=_int("AI_DAILY_LIMIT", 30),
        content_path=Path(os.getenv("CONTENT_PATH", BASE_DIR / "content.yaml")),
        data_dir=data_dir,
    )
