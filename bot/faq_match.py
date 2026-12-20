"""AI o'chiq bo'lganda: savolni FAQ'dagi eng o'xshash savolga oddiy so'z mosligi bilan bog'lash."""
import re

from .content import Content

WORD_RE = re.compile(r"[\w']+", re.UNICODE)
STOP = {
    # uz
    "va", "bu", "men", "siz", "bormi", "qanday", "nima", "uchun", "qancha", "qaysi", "bilan", "ham",
    # ru
    "и", "в", "на", "что", "как", "это", "для", "у", "вы", "есть", "ли", "мой", "моя",
    # de
    "und", "der", "die", "das", "ist", "es", "ich", "sie", "wie", "was", "gibt", "ein", "eine", "mein",
}


def _words(text: str) -> set[str]:
    words = {w.lower().strip("'") for w in WORD_RE.findall(text)}
    # 5 harfgacha qisqartirish — o'zbek/rus qo'shimchalarini (kelishik) e'tiborsiz qoldirish uchun
    return {w[:5] for w in words if len(w) > 2 and w not in STOP}


def match_faq(content: Content, question: str, min_score: float = 0.34) -> int | None:
    q = _words(question)
    if not q:
        return None
    best, best_score = None, 0.0
    for i, item in enumerate(content.faq):
        for variant in item["question"].values():
            v = _words(variant)
            if not v:
                continue
            score = len(q & v) / min(len(q), len(v))
            if score > best_score:
                best, best_score = i, score
    return best if best_score >= min_score and len(q) >= 1 else None
