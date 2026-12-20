"""Anketa savollari.

Savol qo'shish/olib tashlash uchun shu ro'yxatlarni tahrirlang.
Har bir qadam:
  key       — ichki nom (Google Sheets ustuni uchun ham ishlatiladi)
  header    — Google Sheets'dagi ustun nomi
  q         — savol matni 3 tilda
  kind      — text | phone | email | choice | age | file
  options   — choice uchun variantlar: (kalit, {uz, ru, de})
  optional  — True bo'lsa "O'tkazib yuborish" tugmasi chiqadi
  other     — True bo'lsa choice savoliga o'z javobini yozish ham mumkin
"""
from dataclasses import dataclass, field


@dataclass
class Step:
    key: str
    header: str
    q: dict[str, str]
    kind: str = "text"
    options: list[tuple[str, dict[str, str]]] = field(default_factory=list)
    optional: bool = False
    other: bool = False


def L(uz: str, ru: str, de: str) -> dict[str, str]:
    return {"uz": uz, "ru": ru, "de": de}


FORMAT_OPTIONS = [
    ("offline", L("🏫 Oflayn (Berlin)", "🏫 Офлайн (Берлин)", "🏫 Vor Ort (Berlin)")),
    ("online", L("💻 Onlayn", "💻 Онлайн", "💻 Online")),
    ("both", L("🔄 Farqi yo'q", "🔄 Без разницы", "🔄 Egal")),
]

PARENT_FORM: list[Step] = [
    Step("parent_name", "Ota-ona ismi",
         L("👤 Ismingiz va familiyangiz?", "👤 Ваше имя и фамилия?", "👤 Ihr Vor- und Nachname?")),
    Step("phone", "Telefon",
         L("📱 Telefon raqamingiz? (yoki pastdagi tugmani bosing)",
           "📱 Ваш номер телефона? (или нажмите кнопку ниже)",
           "📱 Ihre Telefonnummer? (oder tippen Sie unten)"),
         kind="phone"),
    Step("city", "Shahar",
         L("🏙 Qaysi shaharda yashaysiz?", "🏙 В каком городе вы живёте?", "🏙 In welcher Stadt wohnen Sie?"),
         kind="choice", other=True,
         options=[("Berlin", L("Berlin", "Берлин", "Berlin")),
                  ("Potsdam", L("Potsdam", "Потсдам", "Potsdam"))]),
    Step("child_name", "Bola ismi",
         L("🧒 Farzandingizning ismi?", "🧒 Имя ребёнка?", "🧒 Name des Kindes?")),
    Step("child_age", "Bola yoshi",
         L("🎂 Farzandingiz necha yoshda?", "🎂 Сколько лет ребёнку?", "🎂 Wie alt ist Ihr Kind?"),
         kind="age"),
    Step("nationality", "Millati",
         L("🌍 Farzandingizning millati?", "🌍 Национальность ребёнка?", "🌍 Herkunft/Nationalität des Kindes?"),
         kind="choice", other=True,
         options=[("uzbek", L("O'zbek", "Узбек(чка)", "Usbekisch")),
                  ("mixed", L("Aralash oila", "Смешанная семья", "Gemischte Familie")),
                  ("other", L("Boshqa", "Другая", "Andere"))]),
    Step("uz_level", "O'zbek tili darajasi",
         L("🗣 Farzandingiz o'zbek tilini qay darajada biladi?",
           "🗣 Как ребёнок знает узбекский язык?",
           "🗣 Wie gut spricht Ihr Kind Usbekisch?"),
         kind="choice",
         options=[("none", L("Umuman bilmaydi", "Совсем не знает", "Gar nicht")),
                  ("beginner", L("Boshlang'ich (bir oz tushunadi)", "Начальный (немного понимает)", "Anfänger (versteht etwas)")),
                  ("intermediate", L("O'rta (gapiradi)", "Средний (говорит)", "Mittel (spricht)")),
                  ("advanced", L("Yuqori (erkin gapiradi, o'qiydi)", "Продвинутый (свободно говорит, читает)", "Fortgeschritten (fließend, liest)"))]),
    Step("format", "Dars formati",
         L("🏫 Qaysi format qulay?", "🏫 Какой формат удобен?", "🏫 Welches Format passt Ihnen?"),
         kind="choice", options=FORMAT_OPTIONS),
    Step("time", "Qulay vaqt",
         L("🕐 Qaysi vaqt qulay?", "🕐 Какое время удобно?", "🕐 Welche Zeit passt Ihnen?"),
         kind="choice", other=True,
         options=[("sat", L("Shanba", "Суббота", "Samstag")),
                  ("sun", L("Yakshanba", "Воскресенье", "Sonntag")),
                  ("weekday", L("Hafta ichi kechqurun", "Будни вечером", "Wochentags abends")),
                  ("any", L("Farqi yo'q", "Без разницы", "Egal"))]),
    Step("source", "Qayerdan eshitdi",
         L("📣 Biz haqimizda qayerdan eshitdingiz?", "📣 Откуда вы о нас узнали?", "📣 Wie haben Sie von uns erfahren?"),
         kind="choice", other=True, optional=True,
         options=[("telegram", L("Telegram", "Telegram", "Telegram")),
                  ("instagram", L("Instagram", "Instagram", "Instagram")),
                  ("friends", L("Tanishlardan", "От знакомых", "Von Bekannten")),
                  ("other", L("Boshqa", "Другое", "Sonstiges"))]),
    Step("comment", "Izoh",
         L("✍️ Qo'shimcha izoh yoki savolingiz bormi? (bo'lmasa — o'tkazib yuboring)",
           "✍️ Есть комментарий или вопрос? (если нет — пропустите)",
           "✍️ Haben Sie Anmerkungen oder Fragen? (sonst überspringen)"),
         optional=True),
]

TEACHER_FORM: list[Step] = [
    Step("full_name", "Ism familiya",
         L("👤 Ismingiz va familiyangiz?", "👤 Ваше имя и фамилия?", "👤 Ihr Vor- und Nachname?")),
    Step("phone", "Telefon",
         L("📱 Telefon raqamingiz?", "📱 Ваш номер телефона?", "📱 Ihre Telefonnummer?"),
         kind="phone"),
    Step("email", "Email",
         L("✉️ Email manzilingiz?", "✉️ Ваш email?", "✉️ Ihre E-Mail-Adresse?"),
         kind="email", optional=True),
    Step("city", "Shahar",
         L("🏙 Qaysi shaharda yashaysiz?", "🏙 В каком городе вы живёте?", "🏙 In welcher Stadt wohnen Sie?"),
         kind="choice", other=True,
         options=[("Berlin", L("Berlin", "Берлин", "Berlin"))]),
    Step("education", "Ma'lumoti",
         L("🎓 Ma'lumotingiz va mutaxassisligingiz? (masalan: TDPU, o'zbek tili va adabiyoti)",
           "🎓 Ваше образование и специальность? (например: ТГПУ, узбекский язык и литература)",
           "🎓 Ihre Ausbildung und Fachrichtung? (z. B. Pädagogische Universität Taschkent, Usbekisch)")),
    Step("experience", "Tajriba",
         L("📅 Bolalar bilan ishlash / o'qituvchilik tajribangiz?",
           "📅 Ваш опыт преподавания / работы с детьми?",
           "📅 Ihre Unterrichtserfahrung / Erfahrung mit Kindern?"),
         kind="choice",
         options=[("0", L("Tajribam yo'q", "Нет опыта", "Keine Erfahrung")),
                  ("1-3", L("1–3 yil", "1–3 года", "1–3 Jahre")),
                  ("3-5", L("3–5 yil", "3–5 лет", "3–5 Jahre")),
                  ("5+", L("5 yildan ko'p", "Более 5 лет", "Mehr als 5 Jahre"))]),
    Step("languages", "Tillar",
         L("🗣 Qaysi tillarni bilasiz? (masalan: o'zbek, rus, nemis B1)",
           "🗣 Какими языками владеете? (например: узбекский, русский, немецкий B1)",
           "🗣 Welche Sprachen sprechen Sie? (z. B. Usbekisch, Russisch, Deutsch B1)")),
    Step("format", "Format",
         L("🏫 Qaysi formatda dars bera olasiz?", "🏫 В каком формате можете преподавать?", "🏫 In welchem Format können Sie unterrichten?"),
         kind="choice", options=FORMAT_OPTIONS),
    Step("availability", "Bo'sh vaqti",
         L("🕐 Qaysi kun va vaqtlarda dars bera olasiz?",
           "🕐 В какие дни и время вы можете преподавать?",
           "🕐 An welchen Tagen und Zeiten können Sie unterrichten?")),
    Step("about", "O'zi haqida",
         L("💡 O'zingiz haqingizda qisqacha va nima uchun biz bilan ishlashni xohlaysiz?",
           "💡 Коротко о себе и почему хотите работать с нами?",
           "💡 Kurz über sich und warum Sie bei uns arbeiten möchten?")),
    Step("cv", "CV",
         L("📎 CV/rezyume faylingizni yuboring (PDF yoki Word). Bo'lmasa — o'tkazib yuboring.",
           "📎 Отправьте резюме (PDF или Word). Если нет — пропустите.",
           "📎 Senden Sie Ihren Lebenslauf (PDF oder Word). Falls nicht vorhanden — überspringen."),
         kind="file", optional=True),
]

FORMS = {"parent": PARENT_FORM, "teacher": TEACHER_FORM}
SHEET_NAMES = {"parent": "Ota-onalar", "teacher": "Pedagoglar"}


def option_label(step: Step, opt_key: str, lang: str) -> str:
    for key, labels in step.options:
        if key == opt_key:
            return labels.get(lang) or labels["uz"]
    return opt_key
