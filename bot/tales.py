"""Audio ertaklar va she'rlar.

Ro'yxat (nomi, qisqacha mazmuni, tinglagandan keyingi savol) — content.yaml -> ertaklar.
Ovozlar — admin guruhiga "#ertak Nomi" izohi bilan yuborilgan audio/ovozli xabarlar.
Ular data/tales.json ga Telegram file_id sifatida saqlanadi (fayl serverga yuklanmaydi).
"""
import json
import re
import threading
from pathlib import Path

from .storage import now_berlin
from .texts import DEFAULT_LANG

_SLUG_RE = re.compile(r"[^a-z0-9]+")
_TR = str.maketrans({"ʻ": "", "ʼ": "", "'": "", "‘": "", "’": "", "`": ""})


def slug(title: str) -> str:
    s = title.lower().translate(_TR)
    return _SLUG_RE.sub("_", s).strip("_")[:40] or "ertak"


def _norm(text: str) -> str:
    return slug(text).replace("_", "")


class Tale:
    """content.yaml dagi bitta yozuv + (bo'lsa) yuklangan ovoz."""

    def __init__(self, raw: dict, audio: dict | None):
        self.raw = raw
        self.id: str = str(raw["id"])
        self.emoji: str = raw.get("emoji", "🎧")
        self.kind: str = raw.get("kind", "ertak")
        self.audio = audio

    def _get(self, field: str, lang: str) -> str:
        value = self.raw.get(field) or ""
        if isinstance(value, dict):
            return (value.get(lang) or value.get(DEFAULT_LANG) or "").strip()
        return str(value).strip()

    def title(self, lang: str) -> str:
        return self._get("title", lang) or (self.audio or {}).get("title", self.id)

    def about(self, lang: str) -> str:
        return self._get("about", lang)

    def question(self, lang: str) -> str:
        return self._get("question", lang)

    def text(self) -> str:
        return self._get("text", "uz")


class Tales:
    def __init__(self, data_dir: Path, catalog: list[dict] | None):
        self.path = data_dir / "tales.json"
        self.catalog = [c for c in (catalog or []) if isinstance(c, dict) and c.get("id")]
        self._lock = threading.Lock()
        try:
            self.audio: dict[str, dict] = json.loads(self.path.read_text(encoding="utf-8"))
        except (FileNotFoundError, json.JSONDecodeError):
            self.audio = {}

    def _save(self) -> None:
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.audio, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(self.path)

    def all(self) -> list[Tale]:
        """Avval content.yaml tartibida, keyin admin qo'shgan yangi nomlar."""
        known = {str(c["id"]) for c in self.catalog}
        out = [Tale(c, self.audio.get(str(c["id"]))) for c in self.catalog]
        for tid, a in self.audio.items():
            if tid not in known:
                out.append(Tale({"id": tid, "title": a.get("title", tid), "emoji": "🎧"}, a))
        return out

    def get(self, tid: str) -> Tale | None:
        return next((x for x in self.all() if x.id == tid), None)

    def find(self, name: str) -> Tale | None:
        """Admin yozgan nom yoki id bo'yicha ro'yxatdan topish."""
        key = _norm(name)
        if not key:
            return None
        for x in self.all():
            names = [x.id] + [x.title(lang) for lang in ("uz", "ru", "de")]
            if any(_norm(n) == key for n in names if n):
                return x
        return None

    def attach(self, name: str, file_id: str, media: str, duration: int, by: str) -> tuple[Tale, bool]:
        """Ovozni ertakka biriktiradi. Ro'yxatda yo'q nom bo'lsa — yangi ertak yaratiladi.
        Qaytaradi: (ertak, yangi_qo'shildimi)."""
        found = self.find(name)
        tid = found.id if found else slug(name)
        with self._lock:
            old = self.audio.get(tid, {})
            self.audio[tid] = {"file_id": file_id, "media": media, "duration": duration,
                               "title": found.title("uz") if found else name.strip(),
                               "added": now_berlin(), "by": by, "plays": old.get("plays", 0)}
            self._save()
        return self.get(tid), found is None

    def remove(self, name: str) -> Tale | None:
        found = self.find(name)
        if not found or found.id not in self.audio:
            return None
        with self._lock:
            self.audio.pop(found.id, None)
            self._save()
        return found

    def played(self, tid: str) -> None:
        with self._lock:
            if tid in self.audio:
                self.audio[tid]["plays"] = self.audio[tid].get("plays", 0) + 1
                self._save()
