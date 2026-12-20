"""content.yaml faylini o'qish."""
from pathlib import Path

import yaml

from .texts import DEFAULT_LANG
from .trial import Schedule


class Content:
    def __init__(self, path: Path):
        with open(path, encoding="utf-8") as f:
            self.raw = yaml.safe_load(f)
        self.path = path
        school = self.raw["school"]
        self.phone = school.get("phone", "")
        self.email = school.get("email", "")
        self.channel_url = school.get("channel_url", "")
        self.faq = self.raw.get("faq", [])
        self.trial = Schedule(self.raw.get("trial"))

    def text(self, section: str, lang: str) -> str:
        value = self.raw[section]
        if isinstance(value, dict):
            return (value.get(lang) or value[DEFAULT_LANG]).strip()
        return str(value).strip()

    def school_name(self, lang: str) -> str:
        names = self.raw["school"]["name"]
        return names.get(lang) or names[DEFAULT_LANG]

    def address(self, lang: str) -> str:
        addr = self.raw["school"]["address"]
        return addr.get(lang) or addr[DEFAULT_LANG]

    def faq_question(self, i: int, lang: str) -> str:
        q = self.faq[i]["question"]
        return q.get(lang) or q[DEFAULT_LANG]

    def faq_answer(self, i: int, lang: str) -> str:
        a = self.faq[i]["answer"]
        return a.get(lang) or a[DEFAULT_LANG]

    def quote(self, lang: str) -> str:
        q = self.raw.get("quote") or {}
        return (q.get(lang) or q.get(DEFAULT_LANG) or "").strip()

    def welcome_image(self) -> Path | None:
        name = self.raw.get("welcome_image")
        if not name:
            return None
        path = (self.path.parent / name).resolve()
        return path if path.exists() else None

    def knowledge_base(self) -> str:
        """AI uchun hamma ma'lumot bitta matnda."""
        return yaml.safe_dump(self.raw, allow_unicode=True, sort_keys=False)
