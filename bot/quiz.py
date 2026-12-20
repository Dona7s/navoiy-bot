"""Bolaning o'zbek tili darajasini aniqlash uchun mini-test (6 ta rasmli savol).

Savollarni o'zgartirsangiz, rasmlarni qayta yarating:  python tools/make_images.py
"""
from dataclasses import dataclass

from .forms import L


@dataclass
class Question:
    card_title: str              # rasmdagi savol (o'zbekcha)
    prompt: dict[str, str]       # ota-onaga ko'rsatma (3 tilda)
    options: list[str]           # javob variantlari
    correct: int
    card_emoji: str | None = None
    card_text: str | None = None


QUESTIONS: list[Question] = [
    Question("Bu nima?", L(
        "Farzandingizga rasmni ko'rsating va so'rang: «Bu nima?»",
        "Покажите ребёнку картинку и спросите по-узбекски: «Bu nima?» (Что это?)",
        "Zeigen Sie Ihrem Kind das Bild und fragen Sie auf Usbekisch: «Bu nima?» (Was ist das?)"),
        ["Uzum", "Olma", "Non"], 1, card_emoji="🍎"),
    Question("Bu kim?", L(
        "So'rang: «Bu kim?»",
        "Спросите: «Bu kim?» (Кто это?)",
        "Fragen Sie: «Bu kim?» (Wer ist das?)"),
        ["Mushuk", "It", "Qush"], 0, card_emoji="🐱"),
    Question("Nechta yulduz?", L(
        "So'rang: «Nechta yulduz?»",
        "Спросите: «Nechta yulduz?» (Сколько звёзд?)",
        "Fragen Sie: «Nechta yulduz?» (Wie viele Sterne?)"),
        ["Ikkita", "Beshta", "Uchta"], 2, card_emoji="⭐⭐⭐"),
    Question("Qaysi rasm mos keladi?", L(
        "Gapni farzandingizga o'qib bering. U gapga mos rasmni tanlasin.",
        "Прочитайте ребёнку фразу. Пусть выберет подходящую картинку.",
        "Lesen Sie Ihrem Kind den Satz vor. Es soll das passende Bild wählen."),
        ["🍞", "🏫", "⚽"], 1, card_text="«Men maktabga boraman.»"),
    Question("Qaysi qo'shimcha to'g'ri?", L(
        "Farzandingiz gapni o'qib, bo'sh joyga mos qo'shimchani tanlasin.",
        "Пусть ребёнок прочитает фразу и выберет правильное окончание.",
        "Ihr Kind liest den Satz und wählt die richtige Endung."),
        ["-da", "-ni", "-ga"], 1, card_text="Men kitob___ o'qiyapman."),
    Question("Maqolni davom ettiring", L(
        "Farzandingiz o'zbek maqolini to'ldirsin.",
        "Пусть ребёнок закончит узбекскую пословицу.",
        "Ihr Kind soll das usbekische Sprichwort vervollständigen."),
        ["daraxt", "uy", "quduq"], 2, card_text="Ilm olish — igna bilan ___ qazigandek."),
]

DONT_KNOW = L("🤷 Bilmaydi", "🤷 Не знает", "🤷 Weiß nicht")


def level_for(score: int) -> str:
    """Natijani anketadagi daraja kalitiga aylantiradi (forms.py: uz_level)."""
    if score <= 1:
        return "none"
    if score <= 3:
        return "beginner"
    if score <= 5:
        return "intermediate"
    return "advanced"


GROUP = {
    "none": L("Boshlang'ich guruh", "Начальная группа", "Anfängergruppe"),
    "beginner": L("Boshlang'ich guruh", "Начальная группа", "Anfängergruppe"),
    "intermediate": L("O'rta guruh", "Средняя группа", "Mittelstufe"),
    "advanced": L("Yuqori guruh", "Продвинутая группа", "Fortgeschrittene"),
}

PRAISE = {
    "none": L("Ajoyib boshlanish! Har bir katta yo'l birinchi qadamdan boshlanadi. 🌱",
              "Отличное начало! Каждый большой путь начинается с первого шага. 🌱",
              "Ein toller Anfang! Jeder große Weg beginnt mit dem ersten Schritt. 🌱"),
    "beginner": L("Barakalla! Farzandingiz o'zbek tilida ilk so'zlarni biladi. 👏",
                  "Молодец! Ребёнок уже знает первые узбекские слова. 👏",
                  "Super! Ihr Kind kennt schon die ersten usbekischen Wörter. 👏"),
    "intermediate": L("Zo'r natija! Farzandingiz o'zbek tilini yaxshi tushunadi. 🌟",
                      "Отличный результат! Ребёнок хорошо понимает узбекский. 🌟",
                      "Tolles Ergebnis! Ihr Kind versteht Usbekisch gut. 🌟"),
    "advanced": L("Qoyil! Farzandingiz o'zbek tilini a'lo darajada biladi! 🏆",
                  "Потрясающе! Ребёнок отлично знает узбекский! 🏆",
                  "Hervorragend! Ihr Kind spricht ausgezeichnet Usbekisch! 🏆"),
}
