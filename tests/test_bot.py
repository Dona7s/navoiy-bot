"""Botni Telegram'ga ulanmasdan, soxta (fake) sessiya bilan sinash:  python -m pytest tests"""
import asyncio
import itertools
import tempfile
from datetime import datetime
from pathlib import Path

from aiogram import Bot
from aiogram.client.session.base import BaseSession
from aiogram.methods import CopyMessage, SendDocument, SendMessage, SendPhoto
from aiogram.types import CallbackQuery, Chat, Contact, Document, Message, MessageId, Update, User

from bot.config import Config
from bot.content import Content
from bot.faq_match import match_faq
from bot.forms import FORMS
from bot.handlers import chat, form, menu, quiz, tales, trial, webapp_in
from bot.main import build_dispatcher
from bot.storage import Storage, UserPrefs
from bot.texts import LANGS, T

ROOT = Path(__file__).resolve().parent.parent
ADMIN_CHAT = -100555
TOKEN = "42:TEST"
_ids = itertools.count(1000)


class FakeSession(BaseSession):
    def __init__(self):
        super().__init__()
        self.sent: list = []

    async def make_request(self, bot, method, timeout=None):
        self.sent.append(method)
        body = getattr(method, "text", None) or getattr(method, "caption", None) or ""
        if isinstance(body, str) and ("<b>" in body or "<i>" in body):  # HTML matn parse_mode'siz ketmasin
            assert getattr(method, "parse_mode", None) == "HTML", body[:80]
        rt = method.__returning__
        if rt is Message:
            chat_id = getattr(method, "chat_id", 0)
            return Message(message_id=next(_ids), date=datetime.now(),
                           chat=Chat(id=chat_id, type="private" if chat_id > 0 else "supergroup"),
                           from_user=User(id=42, is_bot=True, first_name="Bot"),
                           text=getattr(method, "text", None))
        if rt is User:
            return User(id=42, is_bot=True, first_name="Bot", username="NavoiTestBot")
        if type(method).__name__ == "GetChatMember":
            from aiogram.types import ChatMemberLeft, ChatMemberMember
            u = User(id=method.user_id, is_bot=False, first_name="U")
            return ChatMemberMember(user=u) if method.user_id == 5 else ChatMemberLeft(user=u)
        if rt is MessageId:
            return MessageId(message_id=next(_ids))
        return True

    async def close(self):
        pass

    async def stream_content(self, *a, **k):  # pragma: no cover
        yield b""

    def texts(self, chat_id=None):
        return [m.text for m in self.sent if isinstance(m, SendMessage)
                and (chat_id is None or m.chat_id == chat_id)]


class Harness:
    def __init__(self, ai=None):
        self.tmp = Path(tempfile.mkdtemp())
        self.config = Config(bot_token=TOKEN, admin_chat_id=ADMIN_CHAT, admin_ids=frozenset(),
                             google_sheet_id="", google_credentials="", anthropic_api_key="",
                             ai_model="", ai_daily_limit=30, content_path=ROOT / "content.yaml",
                             data_dir=self.tmp)
        self.content = Content(self.config.content_path)
        self.db = Storage(self.tmp)
        self.prefs = UserPrefs(self.tmp)
        self.session = FakeSession()
        self.bot = Bot(TOKEN, session=self.session)
        for r in (webapp_in.router, form.router, trial.router, quiz.router, tales.router, menu.router, chat.router):
            r._parent_router = None  # har bir test uchun yangi dispatcher
        self.dp = build_dispatcher(self.config, self.content, self.db, self.prefs, ai)
        self.user = User(id=777, is_bot=False, first_name="Dilnoza", username="dilnoza", language_code="de")
        self.uid = 0

    async def send(self, text=None, chat_id=None, reply_to=None, **extra):
        self.uid += 1
        chat = Chat(id=chat_id or self.user.id, type="private" if not chat_id else "supergroup")
        msg = Message(message_id=next(_ids), date=datetime.now(), chat=chat, from_user=extra.pop("from_user", self.user),
                      text=text, reply_to_message=reply_to, **extra)
        await self.dp.feed_update(self.bot, Update(update_id=self.uid, message=msg))

    async def click(self, data):
        self.uid += 1
        msg = Message(message_id=next(_ids), date=datetime.now(), chat=Chat(id=self.user.id, type="private"),
                      from_user=User(id=42, is_bot=True, first_name="Bot"), text="x")
        cb = CallbackQuery(id=str(self.uid), from_user=self.user, chat_instance="1", message=msg, data=data)
        await self.dp.feed_update(self.bot, Update(update_id=self.uid, callback_query=cb))

    def last(self):
        return self.session.texts(self.user.id)[-1]


def run(coro):
    return asyncio.run(coro)


def test_texts_have_all_languages():
    for key, entry in T.items():
        assert set(entry) == set(LANGS), key
    for steps in FORMS.values():
        for step in steps:
            assert set(step.q) == set(LANGS), step.key
            for _, labels in step.options:
                assert set(labels) == set(LANGS)


def test_content_has_all_languages():
    c = Content(ROOT / "content.yaml")
    for section in ("about", "courses", "prices"):
        for lang in LANGS:
            assert c.text(section, lang)
    for item in c.faq:
        assert set(item["question"]) == set(LANGS) and set(item["answer"]) == set(LANGS)


def test_faq_match():
    c = Content(ROOT / "content.yaml")
    assert match_faq(c, "Сколько стоит?") == 4
    assert match_faq(c, "Gibt es eine Probestunde?") == 5
    assert match_faq(c, "Sinov darsi bormi") == 5
    assert match_faq(c, "Qayerda o'tadi darslar, onlayn bormi?") == 2
    assert match_faq(c, "Hello there") is None


def test_start_language_and_menu():
    async def go():
        h = Harness()
        await h.send("/start")  # avval faqat til tanlash
        assert "Tilni tanlang" in h.last() and not any(isinstance(m, SendPhoto) for m in h.session.sent)
        await h.click("lang:ru")   # keyin tanlangan tilda salomlashish
        photos = [m for m in h.session.sent if isinstance(m, SendPhoto)]
        assert photos and "Добро пожаловать" in photos[-1].caption and "Odamiy ersang" in photos[-1].caption
        await h.send("/start")     # qaytgan foydalanuvchiga ham avval til; hozirgisi ✅ bilan
        kb_ = [m for m in h.session.sent if isinstance(m, SendMessage)][-1].reply_markup.inline_keyboard[0]
        assert "Tilni tanlang" in h.last() and kb_[1].text.startswith("✅")
        await h.send("💶 Цены")
        assert "60 €" in h.last()
        await h.click("faq:1")
        assert "6 до 15" in h.last()
    run(go())


def test_parent_form_full_flow_and_admin_relay():
    async def go():
        h = Harness()
        h.prefs.set_lang(h.user.id, "uz")
        await h.send("📝 Farzandimni yozdirish")
        await h.send("Aziza Karimova")
        await h.send("abc")                       # noto'g'ri telefon
        assert "noto'g'ri" in h.last()
        await h.send(None, contact=Contact(phone_number="+4915112345678", first_name="A"))
        await h.send("Berlin")
        await h.send("Sardor")
        await h.send("8")
        await h.send("Aralash oila")
        await h.send("Banan")                     # variantda yo'q
        assert "tanlang" in h.last()
        await h.send("O'rta (gapiradi)")
        await h.send("🏫 Oflayn (Berlin)")
        await h.send("Shanba")
        await h.send("⏭ O'tkazib yuborish")
        await h.send("Allergiyasi yo'q")
        assert "Rozimisiz" in h.last()
        await h.send("✅ Ha")
        assert "tekshiring" in h.last() and "Sardor" in h.last()
        await h.send("✅ Yuborish")
        assert any("Rahmat" in x for x in h.session.texts(h.user.id))
        csv = (h.tmp / "Ota-onalar.csv").read_text(encoding="utf-8-sig")
        assert "Sardor" in csv and "+4915112345678" in csv and "O'rta (gapiradi)" in csv
        cards = h.session.texts(ADMIN_CHAT)
        assert cards and "#ID777" in cards[-1] and "Sardor" in cards[-1]

        # Ikkinchi farzand: ota-ona ma'lumotlari qayta so'ralmaydi
        await h.click("addchild")
        assert "ismi" in h.last()
        for answer in ["Malika", "11", "O'zbek", "Umuman bilmaydi", "🔄 Farqi yo'q", "Farqi yo'q", "⏭ O'tkazib yuborish"]:
            await h.send(answer)
        assert "tekshiring" in h.last() and "Aziza" in h.last()
        await h.send("✅ Yuborish")
        csv = (h.tmp / "Ota-onalar.csv").read_text(encoding="utf-8-sig")
        assert csv.count("Aziza Karimova") == 2

        # Admin guruhda kartochkaga reply qiladi -> foydalanuvchiga boradi
        card = Message(message_id=5, date=datetime.now(), chat=Chat(id=ADMIN_CHAT, type="supergroup"),
                       from_user=User(id=42, is_bot=True, first_name="Bot"), text=cards[-1])
        admin = User(id=1, is_bot=False, first_name="Durdona")
        await h.send("Assalomu alaykum, shanba kuni kutamiz!", chat_id=ADMIN_CHAT, reply_to=card, from_user=admin)
        assert any(isinstance(m, CopyMessage) and m.chat_id == 777 for m in h.session.sent)
        assert "Administrator javobi" in h.session.texts(777)[-1]
    run(go())


def test_teacher_form_with_cv_and_cancel():
    async def go():
        h = Harness()
        h.prefs.set_lang(h.user.id, "de")
        await h.send("👩‍🏫 Lehrkraft werden")
        await h.send("❌ Abbrechen")
        assert "abgebrochen" in h.last()
        await h.send("/teacher")
        for answer in ["Gulnora Aliyeva", "+49 30 1234567", "gulnora@mail.de", "Hamburg",
                       "TDPU, Usbekisch", "3–5 Jahre", "Usbekisch, Russisch, Deutsch B2",
                       "💻 Online", "Sa/So", "Ich liebe Kinder"]:
            await h.send(answer)
        await h.send(None, document=Document(file_id="FILE1", file_unique_id="u1", file_name="cv.pdf"))
        await h.send("✅ Ja")
        await h.send("✅ Absenden")
        assert "Bewerbung" in h.last()
        csv = (h.tmp / "Pedagoglar.csv").read_text(encoding="utf-8-sig")
        assert "Hamburg" in csv and "cv.pdf" in csv and "3–5 yil" in csv
        assert any(isinstance(m, SendDocument) and m.chat_id == ADMIN_CHAT for m in h.session.sent)
    run(go())


def test_free_text_faq_and_handoff_without_ai():
    async def go():
        h = Harness()
        h.prefs.set_lang(h.user.id, "ru")
        await h.send("Есть пробное занятие?")
        assert "бесплатное" in h.last()
        await h.send("Можно оплатить наличными в рассрочку?")
        assert "администратор" in h.last()
        assert "#ID777" in h.session.texts(ADMIN_CHAT)[-1]
        csv = (h.tmp / "Savollar.csv").read_text(encoding="utf-8-sig")
        assert "FAQ" in csv and "Administratorga yuborildi" in csv
    run(go())


class FakeAI:
    def __init__(self, reply):
        self.reply = reply

    def over_limit(self, user_id):
        return False

    async def answer(self, user_id, question, lang):
        return self.reply


def test_ai_answer_and_ai_handoff():
    async def go():
        h = Harness(ai=FakeAI("Ja, natürlich! 😊"))
        h.prefs.set_lang(h.user.id, "de")
        await h.send("Darf mein Kind mit 5 kommen?")
        assert h.last() == "Ja, natürlich! 😊"
        h2 = Harness(ai=FakeAI(None))
        h2.prefs.set_lang(h2.user.id, "uz")
        await h2.send("Shartnoma bormi?")
        assert "administrator" in h2.last()
    run(go())


def test_profile_texts_fit_telegram_limits():
    for lang in LANGS:
        assert len(T["bot_description"][lang]) <= 512
        assert len(T["bot_short"][lang]) <= 120


def test_quiz_flow_recommends_level_and_prefills_form():
    from bot.quiz import QUESTIONS

    async def go():
        h = Harness()
        h.prefs.set_lang(h.user.id, "de")
        await h.send("🧩 Niveau-Test")
        assert "Urkunde" in h.last()
        await h.send("Timur")                      # bola ismi
        assert "Timur, los geht's" in h.last()
        score = 0
        for qi, q in enumerate(QUESTIONS):
            photo = [m for m in h.session.sent if isinstance(m, SendPhoto)][-1]
            assert photo.caption.startswith(f"{qi + 1}/{len(QUESTIONS)}") and "Timur" in photo.caption
            # 6 ta to'g'ri, 2 ta "bilmaydi"
            choice = str(q.correct) if qi < 6 else "x"
            await h.click(f"qz:{qi}:{score}:{choice}")
            score += qi < 6
        diploma = [m for m in h.session.sent if isinstance(m, SendPhoto)][-1]
        assert "6/8" in diploma.caption and "Mittelstufe" in diploma.caption and "Timur" in diploma.caption
        csv = (h.tmp / "Testlar.csv").read_text(encoding="utf-8-sig")
        assert "6/8" in csv and "O'rta guruh" in csv and "Timur" in csv
        await h.click("qz:enroll:intermediate")
        for answer in ["Aziza", "+49 151 1234567", "Berlin", "Timur", "9", "Usbekisch",
                       "🏫 Vor Ort (Berlin)", "Samstag", "⏭ Überspringen", "⏭ Überspringen"]:
            await h.send(answer)
        assert "einverstanden" in h.last()   # daraja savoli so'ralmadi — testdan olindi
        await h.send("✅ Ja")
        await h.send("✅ Absenden")
        csv = (h.tmp / "Ota-onalar.csv").read_text(encoding="utf-8-sig")
        assert "Timur" in csv and "O'rta (gapiradi)" in csv
    run(go())


def test_trial_schedule_rules():
    from datetime import timedelta
    from bot.trial import BERLIN, Schedule
    s = Schedule({"slots": [{"day": "sha", "time": "10:00", "seats": 3}, {"day": "ya", "time": 660}],
                  "closed": ["2027-01-09"], "weeks_ahead": 2, "min_hours_before": 12})
    at = datetime(2027, 1, 8, 23, 0, tzinfo=BERLIN)  # juma kechasi
    slots = [dt for dt, _ in s.upcoming(at)]
    assert all(dt - at >= timedelta(hours=12) for dt in slots)
    assert not any(dt.date().isoformat() == "2027-01-09" for dt in slots)  # yopiq kun
    assert slots[0] == datetime(2027, 1, 10, 11, 0, tzinfo=BERLIN)       # yakshanba 11:00
    assert s.remind_at(slots[0]) == datetime(2027, 1, 9, 18, 0, tzinfo=BERLIN)


def test_trial_booking_reminder_and_cancel():
    from datetime import timedelta
    from aiogram.methods import AnswerCallbackQuery
    from bot.trial import parse_key

    async def go():
        h = Harness()
        h.prefs.set_lang(h.user.id, "uz")
        form._last_parent.clear()
        bookings = h.dp.workflow_data["bookings"]
        await h.send("🗓 Bepul sinov darsi")
        menu_msg = [m for m in h.session.sent if isinstance(m, SendMessage)][-1]
        assert "Bepul sinov darsi" in menu_msg.text
        pick = menu_msg.reply_markup.inline_keyboard[0][0].callback_data
        assert pick.startswith("tr:pick:")
        await h.click(pick)
        await h.send("Ali")
        await h.send("8")
        await h.send("+49 170 1234567")
        assert "Ali, 8 yosh" in h.last()
        await h.send("✅ Yozilish")
        assert len(bookings.items) == 1
        b = bookings.items[0]
        assert b.slot == pick.split(":")[2] and b.child_name == "Ali" and b.phone == "+49 170 1234567"
        assert any("Yangi sinov darsi" in x for x in h.session.texts(ADMIN_CHAT))
        assert (h.tmp / "Sinov darslari.csv").exists()

        # Eslatma: bir kun oldin, faqat bir marta
        from bot.handlers.trial import send_due_reminders
        at = h.content.trial.remind_at(b.dt)
        assert await send_due_reminders(h.bot, bookings, h.content, at=at - timedelta(hours=1)) == 0
        if not b.reminded:  # yozilish eslatma vaqtidan oldin bo'lgan
            assert await send_due_reminders(h.bot, bookings, h.content, at=at) == 1
            assert "Eslatma" in h.last()
            assert await send_due_reminders(h.bot, bookings, h.content, at=at) == 0

        await h.click(f"tr:yes:{b.id}")
        assert b.confirmed and any("tasdiqladi" in x for x in h.session.texts(ADMIN_CHAT))

        await h.send("/sinovlar", chat_id=ADMIN_CHAT)
        assert "Ali, 8 yosh" in h.session.texts(ADMIN_CHAT)[-1]

        await h.click(f"tr:cancel:{b.id}")
        assert b.status == "cancelled" and bookings.taken(b.slot) == 0
        assert any("bekor qilindi" in x for x in h.session.texts(ADMIN_CHAT))

        # To'lgan vaqtni tanlab bo'lmaydi
        seats = h.content.trial.seats_for(parse_key(b.slot))
        for _ in range(seats):
            bookings.add(user_id=1, lang="uz", slot=b.slot, child_name="X", child_age="7", phone="1",
                         parent="p", created="")
        await h.click(pick)
        alerts = [m for m in h.session.sent if isinstance(m, AnswerCallbackQuery)]
        assert alerts[-1].show_alert and "joy qolmadi" in alerts[-1].text
        # Fayldan qayta o'qiladi
        from bot.trial import Bookings
        assert len(Bookings(h.tmp).items) == seats + 1

    run(go())


WEBAPP_PAYLOAD = ('{"v":1,"form":"parent","lang":"uz","consent":true,"answers":{"parent_name":{"text":"Durdona K"},'
                  '"phone":{"text":"+49 170 1234567"},"city":{"opt":"Berlin"},"child_name":{"text":"Ali"},'
                  '"child_age":{"text":"8"},"nationality":{"opt":"other","text":"Qozoq"},"uz_level":{"opt":"intermediate"},'
                  '"format":{"opt":"offline"},"time":{"text":"Juma"},"comment":{"text":"Salom"}}}')

TEACHER_PAYLOAD = ('{"v":1,"form":"teacher","lang":"ru","consent":true,"answers":{"full_name":{"text":"Malika R"},'
                   '"phone":{"text":"+49 160 7654321"},"city":{"opt":"Berlin"},"education":{"text":"TDPU"},'
                   '"experience":{"opt":"3-5"},"languages":{"text":"uz, ru, de B2"},"format":{"opt":"online"},'
                   '"availability":{"text":"Sa"},"about":{"text":"Люблю детей"}}}')


def test_webapp_form_json_is_up_to_date():
    import importlib.util
    spec = importlib.util.spec_from_file_location("build_webapp", ROOT / "tools" / "build_webapp.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert (ROOT / "docs" / "form.json").read_text(encoding="utf-8") == mod.render("parent"), \
        "docs/form.json eskirgan: python tools/build_webapp.py"
    assert (ROOT / "docs" / "teacher.json").read_text(encoding="utf-8") == mod.render("teacher"), \
        "docs/teacher.json eskirgan: python tools/build_webapp.py"
    assert 'name="navoiy-webapp"' in (ROOT / "docs" / "index.html").read_text(encoding="utf-8")


def test_webapp_parse():
    import json
    from bot import webapp
    answers, lang, form = webapp.parse(WEBAPP_PAYLOAD)
    assert lang == "uz" and form == "parent"
    assert answers["city"] == {"text": "Berlin", "opt": "Berlin"}
    assert answers["nationality"] == {"text": "Qozoq", "opt": "other"}
    assert answers["uz_level"]["opt"] == "intermediate" and answers["time"] == {"text": "Juma"}
    assert "source" not in answers
    bad = json.loads(WEBAPP_PAYLOAD)
    bad["consent"] = False
    assert webapp.parse(json.dumps(bad))[0] is None
    bad = json.loads(WEBAPP_PAYLOAD)
    bad["answers"]["phone"]["text"] = "abc"
    assert webapp.parse(json.dumps(bad))[0] is None
    bad = json.loads(WEBAPP_PAYLOAD)
    del bad["answers"]["child_name"]
    assert webapp.parse(json.dumps(bad))[0] is None
    assert webapp.parse("not json")[0] is None
    teacher, lang, form = webapp.parse(TEACHER_PAYLOAD)
    assert form == "teacher" and lang == "ru" and teacher["experience"]["opt"] == "3-5" and "email" not in teacher
    bad = json.loads(TEACHER_PAYLOAD)
    bad["answers"]["email"] = {"text": "yo'q"}
    assert webapp.parse(json.dumps(bad))[0] is None


def test_webapp_enroll_flow():
    from aiogram.types import WebAppData
    from bot import webapp

    async def go():
        h = Harness()
        h.prefs.set_lang(h.user.id, "uz")
        webapp.state.update(url="https://example.github.io/navoiy-bot/", ok=True)
        try:
            await h.send("/menu")  # «Farzandimni yozdirish» mini ilovani ochadi, chat-anketa oxirgi qatorda
            kbd = [m for m in h.session.sent if isinstance(m, SendMessage)][-1].reply_markup.keyboard
            app = kbd[0][0]
            assert app.text == "📝 Farzandimni yozdirish" and app.web_app.url == "https://example.github.io/navoiy-bot/?lang=uz"
            assert kbd[-1][-1].text == "💬 Chatda yozdirish" and not kbd[-1][-1].web_app
            await h.send("💬 Chatda yozdirish")  # chat-anketa boshlanadi
            assert "Ismingiz" in h.last()
            await h.send("/menu")
            await h.click("qz:enroll:beginner")
            kbd = [m for m in h.session.sent if isinstance(m, SendMessage)][-2].reply_markup
            assert kbd.keyboard[0][0].web_app.url.endswith("?lang=uz&level=beginner")
            webapp.state["mode"] = "form"  # faqat anketa rejimi
            assert webapp.url_for("ru") == "https://example.github.io/navoiy-bot/?lang=ru&view=form"
            webapp.state["mode"] = "full"

            # ilovadagi «Sinov darsi» va «Daraja testi» tugmalari chatda davom etadi
            await h.send(web_app_data=WebAppData(data='{"v":1,"action":"trial","lang":"uz"}', button_text="x"))
            assert "Bepul sinov darsi" in h.last()
            await h.send(web_app_data=WebAppData(data='{"v":1,"action":"quiz","lang":"uz"}', button_text="x"))
            assert "sayohati" in h.last()

            await h.send(web_app_data=WebAppData(data=WEBAPP_PAYLOAD, button_text="x"))
            admin = h.session.texts(ADMIN_CHAT)[-1]
            assert "Yangi ota-ona anketasi" in admin and "Qozoq" in admin and "+49 170 1234567" in admin
            assert "Rahmat" in h.session.texts(h.user.id)[-2]
            csv_text = (h.tmp / "Ota-onalar.csv").read_text(encoding="utf-8-sig")
            assert "Durdona K" in csv_text and "Juma" in csv_text

            await h.send(web_app_data=WebAppData(data='{"form":"parent"}', button_text="x"))
            assert "to'liq kelmadi" in h.last()
            await h.click("form:chat:")  # zaxira: chat-anketa
            assert "Ismingiz" in h.last()
        finally:
            webapp.state.update(url="", ok=False, mode="full")

    run(go())


def test_quiz_name_step_lets_menu_and_questions_through():
    async def go():
        h = Harness()
        h.prefs.set_lang(h.user.id, "ru")
        await h.send(T["btn_quiz"]["ru"])
        await h.send(T["btn_prices"]["ru"])          # menyu tugmasi ism emas
        assert "60 €" in h.last()
        await h.send("/start test")                 # kanal havolasi testni ochadi
        assert "Путешествие" in h.last()
        await h.send("Сколько стоит занятие у вас?")  # savol ism emas
        assert "начинаем" not in h.last()
    run(go())


def test_tales_admin_upload_and_listen():
    from aiogram.methods import SendVoice
    from aiogram.types import Voice

    async def go():
        h = Harness()
        h.prefs.set_lang(h.user.id, "uz")
        await h.send("🎧 Ertaklar")
        kb_ = [m for m in h.session.sent if isinstance(m, SendMessage)][-1].reply_markup
        assert "🔜" in kb_.inline_keyboard[0][0].text and "Zumrad" in kb_.inline_keyboard[0][0].text
        await h.click("tl:zumrad")
        assert "tez orada" in h.last() and "sovg'a" in h.last()

        admin = User(id=5, is_bot=False, first_name="Durdona")
        voice = Voice(file_id="VOICE1", file_unique_id="u1", duration=180)
        await h.send(chat_id=ADMIN_CHAT, from_user=admin, voice=voice, caption="#ertak zumrad va qimmat")
        assert "Zumrad va Qimmat" in h.session.texts(ADMIN_CHAT)[-1]
        await h.send(chat_id=ADMIN_CHAT, from_user=admin, voice=Voice(file_id="V2", file_unique_id="u2", duration=60),
                     caption="#ertak Oy bilan quyosh")
        assert "yangi ertak" in h.session.texts(ADMIN_CHAT)[-1]

        await h.click("tl:zumrad")
        sent = [m for m in h.session.sent if isinstance(m, SendVoice)]
        assert sent and sent[-1].voice == "VOICE1" and "Zumrad" in sent[-1].caption
        await h.click("tl:list")
        rows = [m for m in h.session.sent if isinstance(m, SendMessage)][-1].reply_markup.inline_keyboard
        assert rows[0][0].text.startswith("🎧") and "Oy bilan quyosh" in rows[-1][0].text

        await h.send("/ertaklar", chat_id=ADMIN_CHAT, from_user=admin)
        assert "1 marta tinglandi" in h.session.texts(ADMIN_CHAT)[-1]
        await h.send("/ertak_ochir Oy bilan quyosh", chat_id=ADMIN_CHAT, from_user=admin)
        assert "o'chirildi" in h.session.texts(ADMIN_CHAT)[-1]
        # admin guruhi a'zosi botga shaxsiy chatda izohsiz ovoz yuboradi
        h.user, saved = admin, h.user
        await h.send(voice=Voice(file_id="V3", file_unique_id="u3", duration=90))
        assert "qaysi ertak" in [m for m in h.session.sent if isinstance(m, SendMessage)][-1].text
        await h.click("tla:sholgom")
        assert "Katta sholg'om" in h.session.texts(admin.id)[-1]
        await h.send(voice=Voice(file_id="V4", file_unique_id="u4", duration=30))
        await h.send("Alla")
        assert "Alla" in h.session.texts(admin.id)[-1] and "yangi ertak" in h.session.texts(admin.id)[-1]
        h.user = saved
        stranger = User(id=6, is_bot=False, first_name="X")
        await h.send(voice=voice, caption="#ertak Begona", from_user=stranger)
        assert "Begona" not in (h.tmp / "tales.json").read_text(encoding="utf-8")
    run(go())


def test_leftover_menu_and_cancel_buttons_return_to_menu():
    async def go():
        h = Harness()
        h.prefs.set_lang(h.user.id, "uz")
        for text in ("⬅️ Menyu", "❌ Bekor qilish"):
            await h.send(text)
            last = [m for m in h.session.sent if isinstance(m, SendMessage)][-1]
            assert "administratorimiz" not in last.text and last.reply_markup.keyboard
        assert not (h.tmp / "Savollar.csv").exists()
        await h.send("🧩 Darajani aniqlash testi")
        await h.send("❌ Bekor qilish")            # ism o'rniga bekor qilish
        assert "boshladik" not in h.last()
    run(go())


def test_teacher_webapp_flow_asks_cv_then_sends():
    from aiogram.types import WebAppData
    from bot import webapp

    async def go():
        h = Harness()
        h.prefs.set_lang(h.user.id, "ru")
        webapp.state.update(url="https://example.github.io/navoiy-bot/", ok=True)
        try:
            await h.send("/menu")
            kbd = [m for m in h.session.sent if isinstance(m, SendMessage)][-1].reply_markup.keyboard
            btn = next(b for row in kbd for b in row if b.text == "👩‍🏫 Стать педагогом")
            assert btn.web_app.url.endswith("?lang=ru&view=form&form=teacher")
            await h.send(web_app_data=WebAppData(data=TEACHER_PAYLOAD, button_text="x"))
            texts = h.session.texts(h.user.id)
            assert "Анкета получена" in texts[-2] and "резюме" in texts[-1]   # email so'ralmadi, faqat CV
            await h.send("⏭ Пропустить")
            assert "Malika R" in h.last()                                      # tekshirish uchun xulosa
            await h.send("✅ Отправить")
            admin = h.session.texts(ADMIN_CHAT)[-1]
            assert "Yangi pedagog arizasi" in admin and "Malika R" in admin and "TDPU" in admin
            assert "Malika R" in (h.tmp / "Pedagoglar.csv").read_text(encoding="utf-8-sig")
        finally:
            webapp.state.update(url="", ok=False)
    run(go())
