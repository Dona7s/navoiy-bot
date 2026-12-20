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


# Mini ilova bosh sahifasi uchun qo'shimcha matnlar
UI_EXTRA = {'uz': {'subtitle_home': "Germaniyadagi bolalar uchun o'zbek tili va madaniyati",
        'home_form': "Anketa to'ldirish",
        'home_form_sub': 'Farzandingizni darslarga yozdiring',
        'home_trial': 'Bepul sinov darsi',
        'home_trial_sub': 'Vaqtni chatda tanlaysiz',
        'home_quiz': 'Daraja testi',
        'home_quiz_sub': '2 daqiqa, chatda',
        'home_about': 'Biz haqimizda',
        'home_courses': 'Kurslar',
        'home_prices': 'Narxlar',
        'home_faq': 'Savol-javob',
        'home_contact': 'Aloqa',
        'back': '← Orqaga',
        'loading': 'Yuklanmoqda…',
        'load_err': "Ma'lumotni yuklab bo'lmadi. Internetni tekshirib, qayta oching.",
        'addr': 'Manzil',
        'tel': 'Telefon',
        'mail': 'Email',
        'channel': 'Telegram kanal'},
 'ru': {'subtitle_home': 'Узбекский язык и культура для детей в Германии',
        'home_form': 'Заполнить анкету',
        'home_form_sub': 'Запишите ребёнка на занятия',
        'home_trial': 'Бесплатный пробный урок',
        'home_trial_sub': 'Время выберете в чате',
        'home_quiz': 'Тест на уровень',
        'home_quiz_sub': '2 минуты, в чате',
        'home_about': 'О нас',
        'home_courses': 'Курсы',
        'home_prices': 'Цены',
        'home_faq': 'Вопросы и ответы',
        'home_contact': 'Контакты',
        'back': '← Назад',
        'loading': 'Загрузка…',
        'load_err': 'Не удалось загрузить данные. Проверьте интернет и откройте снова.',
        'addr': 'Адрес',
        'tel': 'Телефон',
        'mail': 'Email',
        'channel': 'Telegram-канал'},
 'de': {'subtitle_home': 'Usbekische Sprache und Kultur für Kinder in Deutschland',
        'home_form': 'Anmeldeformular',
        'home_form_sub': 'Melden Sie Ihr Kind zum Unterricht an',
        'home_trial': 'Kostenlose Probestunde',
        'home_trial_sub': 'Termin im Chat wählen',
        'home_quiz': 'Niveau-Test',
        'home_quiz_sub': '2 Minuten, im Chat',
        'home_about': 'Über uns',
        'home_courses': 'Kurse',
        'home_prices': 'Preise',
        'home_faq': 'Fragen & Antworten',
        'home_contact': 'Kontakt',
        'back': '← Zurück',
        'loading': 'Wird geladen…',
        'load_err': 'Daten konnten nicht geladen werden. Bitte Internet prüfen und erneut öffnen.',
        'addr': 'Adresse',
        'tel': 'Telefon',
        'mail': 'E-Mail',
        'channel': 'Telegram-Kanal'}}

for _lang, _extra in UI_EXTRA.items():
    UI[_lang].update(_extra)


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
