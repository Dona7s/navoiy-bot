"""Mini ilova (Web App) uchun docs/form.json faylini bot/forms.py dan yaratadi.

Anketa savollari o'zgarsa, qayta ishga tushiring:  python tools/build_webapp.py
(Test ham docs/form.json eskirgan bo'lsa ogohlantiradi.)
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from bot.forms import PARENT_FORM  # noqa: E402
from bot.texts import LANGS  # noqa: E402

OUT = ROOT / "docs" / "form.json"

# Anketa bo'limlari (qaysi savol qaysi bo'limda)
SECTIONS = [
    ("parent", ["parent_name", "phone", "city"]),
    ("child", ["child_name", "child_age", "nationality", "uz_level"]),
    ("lessons", ["format", "time"]),
    ("extra", ["source", "comment"]),
]

UI = {
    "uz": {
        "kicker": "Alisher Navoiy nomidagi", "title": "Ta'lim va madaniyat markazi", "city": "Berlin",
        "subtitle": "Farzandingizni o'zbek tili darslariga yozdiring",
        "sec_parent": "Ota-ona", "sec_child": "Farzand", "sec_lessons": "Darslar", "sec_extra": "Qo'shimcha",
        "other": "Boshqa…", "other_ph": "O'zingiz yozing", "optional": "ixtiyoriy",
        "age_unit": "yosh", "phone_ph": "+49 …",
        "consent": "Ma'lumotlarim faqat men bilan bog'lanish va darslarni tashkil qilish uchun ishlatilishiga roziman "
                   "(GDPR/DSGVO). O'chirishni istalgan vaqtda /privacy orqali so'rashim mumkin.",
        "submit": "Yuborish", "required": "Iltimos, to'ldiring", "bad_phone": "Telefon raqami noto'g'ri",
        "need_consent": "Rozilik belgisini qo'ying", "outside": "Bu anketani bot ichidan oching: @NavoiZentrumBot",
    },
    "ru": {
        "kicker": "Имени Алишера Навои", "title": "Центр образования и культуры", "city": "Берлин",
        "subtitle": "Запишите ребёнка на уроки узбекского языка",
        "sec_parent": "Родитель", "sec_child": "Ребёнок", "sec_lessons": "Занятия", "sec_extra": "Дополнительно",
        "other": "Другое…", "other_ph": "Напишите сами", "optional": "необязательно",
        "age_unit": "лет", "phone_ph": "+49 …",
        "consent": "Я согласен(на), что мои данные используются только для связи со мной и организации занятий "
                   "(GDPR/DSGVO). Удаление можно запросить в любой момент через /privacy.",
        "submit": "Отправить", "required": "Пожалуйста, заполните", "bad_phone": "Неверный номер телефона",
        "need_consent": "Отметьте согласие", "outside": "Откройте анкету внутри бота: @NavoiZentrumBot",
    },
    "de": {
        "kicker": "Alisher Navoi", "title": "Zentrum für Bildung und Kultur", "city": "Berlin",
        "subtitle": "Melden Sie Ihr Kind zum Usbekisch-Unterricht an",
        "sec_parent": "Eltern", "sec_child": "Kind", "sec_lessons": "Unterricht", "sec_extra": "Sonstiges",
        "other": "Andere…", "other_ph": "Bitte eintragen", "optional": "optional",
        "age_unit": "Jahre", "phone_ph": "+49 …",
        "consent": "Ich bin einverstanden, dass meine Angaben nur zur Kontaktaufnahme und Kursorganisation "
                   "verwendet werden (DSGVO). Die Löschung kann ich jederzeit über /privacy verlangen.",
        "submit": "Absenden", "required": "Bitte ausfüllen", "bad_phone": "Ungültige Telefonnummer",
        "need_consent": "Bitte Einwilligung bestätigen", "outside": "Bitte im Bot öffnen: @NavoiZentrumBot",
    },
}

EMOJI_RE = re.compile(r"^[^\w«„\"']+\s*")
HINT_RE = re.compile(r"\s*\([^)]*\)\s*$")


def clean(q: str) -> str:
    """Savoldan boshidagi emoji va oxiridagi (izoh)ni olib tashlaydi."""
    return HINT_RE.sub("", EMOJI_RE.sub("", q)).strip()


def build() -> dict:
    steps = {s.key: s for s in PARENT_FORM}
    fields = {}
    for s in PARENT_FORM:
        fields[s.key] = {
            "kind": s.kind, "optional": s.optional, "other": s.other,
            "label": {lang: clean(s.q[lang]) for lang in LANGS},
            "options": [{"key": k, "label": labels} for k, labels in s.options],
        }
    placed = [k for _, keys in SECTIONS for k in keys]
    missing = [k for k in steps if k not in placed]
    if missing:
        raise SystemExit(f"SECTIONS ga qo'shilmagan savollar: {missing}")
    return {"sections": [{"id": sid, "fields": keys} for sid, keys in SECTIONS], "fields": fields, "ui": UI}


def render() -> str:
    return json.dumps(build(), ensure_ascii=False, indent=1) + "\n"


if __name__ == "__main__":
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(render(), encoding="utf-8")
    print("yozildi:", OUT)
