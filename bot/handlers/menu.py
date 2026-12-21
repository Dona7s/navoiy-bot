"""Start, til tanlash, menyu va ma'lumot bo'limlari."""
import html
import logging

from aiogram import F, Router
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, FSInputFile, Message

from .. import keyboards as kb
from ..common import user_lang
from ..content import Content
from ..storage import UserPrefs
from ..texts import LANGS, all_variants, t
from .form import offer_enroll, start_form
from .quiz import quiz_intro
from .tales import show_tales
from .trial import show_slots

log = logging.getLogger(__name__)
router = Router(name="menu")
router.message.filter(F.chat.type == "private")


async def show_menu(message: Message, lang: str, content: Content, greet: bool = True) -> None:
    if not greet:
        await message.answer(t("menu_hint", lang), reply_markup=kb.main_menu(lang))
        return
    # Salomlashish posti: matn + Navoiy hikmati + til tanlash tugmalari (inline). Menyu — keyingi xabarda.
    welcome = t("welcome", lang)  # matnda HTML (<b>) bor
    quote = content.quote(lang)
    caption = f"{welcome}\n\n<i>{html.escape(quote)}</i>" if quote else welcome
    caption += f"\n\n🌐 {t('choose_lang', lang)}"
    image = content.welcome_image()
    sent = False
    if image and len(caption) <= 1024:
        try:
            await message.answer_photo(FSInputFile(image), caption=caption, parse_mode="HTML",
                                       reply_markup=kb.lang_kb(lang))
            sent = True
        except Exception:
            log.exception("Kutib olish rasmini yuborib bo'lmadi")
    if not sent:
        await message.answer(caption, parse_mode="HTML", reply_markup=kb.lang_kb(lang))
    await message.answer(t("menu_hint", lang), reply_markup=kb.main_menu(lang))


@router.message(CommandStart())
async def cmd_start(message: Message, command: CommandObject, state: FSMContext,
                    prefs: UserPrefs, content: Content, **data) -> None:
    await state.clear()
    payload = (command.args or "").strip()
    lang = user_lang(message.from_user, prefs)
    # Kanal postlaridagi havola: t.me/<bot>?start=enroll, ?start=teacher, ?start=trial, ?start=test yoki ?start=ertak
    if payload == "ertak" and prefs.get_lang(message.from_user.id):
        await show_tales(message, lang, data["tales"])
        return
    if payload == "ertak":
        await state.update_data(pending="ertak")
    if payload == "test" and prefs.get_lang(message.from_user.id):
        await quiz_intro(message, state, prefs)
        return
    if payload == "test":
        await state.update_data(pending="test")
    if payload == "trial" and prefs.get_lang(message.from_user.id):
        await show_slots(message, state, message.from_user, lang, content, data["bookings"])
        return
    if payload == "trial":
        await state.update_data(pending="trial")
    if payload == "enroll" and prefs.get_lang(message.from_user.id):
        await offer_enroll(message, state, lang)
        return
    if payload == "teacher" and prefs.get_lang(message.from_user.id):
        await start_form(message, state, "teacher", lang)
        return
    if payload in ("enroll", "teacher"):
        await state.update_data(pending=payload)
    if payload and not prefs.get_lang(message.from_user.id):
        # kanal havolasi orqali kelgan yangi foydalanuvchi: avval til, keyin o'sha bo'lim
        await message.answer(t("choose_lang", lang), reply_markup=kb.lang_kb())
        return
    await show_menu(message, lang, content)  # salomlashish postida til tugmalari bor


@router.message(Command("menu"))
async def cmd_menu(message: Message, state: FSMContext, prefs: UserPrefs, content: Content) -> None:
    await state.clear()
    await show_menu(message, user_lang(message.from_user, prefs), content, greet=False)


@router.message(F.text.in_(all_variants("btn_back_menu") | all_variants("btn_cancel")))
async def back_to_menu(message: Message, state: FSMContext, prefs: UserPrefs, content: Content) -> None:
    """Eski "⬅️ Menyu" / "❌ Bekor qilish" tugmalari ekranda qolib ketgan bo'lsa ham — menyuga qaytaramiz."""
    await state.clear()
    await show_menu(message, user_lang(message.from_user, prefs), content, greet=False)


@router.message(Command("lang"))
@router.message(F.text.in_(all_variants("btn_lang")))
async def ask_lang(message: Message, prefs: UserPrefs) -> None:
    lang = user_lang(message.from_user, prefs)
    await message.answer(t("choose_lang", lang), reply_markup=kb.lang_kb(lang))


@router.callback_query(F.data.startswith("lang:"))
async def set_lang(cb: CallbackQuery, state: FSMContext, prefs: UserPrefs, content: Content, **data) -> None:
    lang = cb.data.split(":", 1)[1]
    if lang not in LANGS:
        await cb.answer()
        return
    prefs.set_lang(cb.from_user.id, lang)
    await cb.answer("✅")
    await cb.message.delete()
    pending = (await state.get_data()).get("pending")
    await show_menu(cb.message, lang, content)
    if pending == "trial":
        await show_slots(cb.message, state, cb.from_user, lang, content, data["bookings"])
    elif pending == "enroll":
        await offer_enroll(cb.message, state, lang)
    elif pending == "ertak":
        await show_tales(cb.message, lang, data["tales"])
    elif pending == "test":
        await quiz_intro(cb.message, state, prefs, lang)
    elif pending:
        await start_form(cb.message, state, "teacher", lang)


@router.message(F.text.in_(all_variants("btn_about")))
async def about(message: Message, prefs: UserPrefs, content: Content) -> None:
    lang = user_lang(message.from_user, prefs)
    await message.answer(content.text("about", lang), reply_markup=kb.enroll_inline(lang))


@router.message(F.text.in_(all_variants("btn_courses")))
async def courses(message: Message, prefs: UserPrefs, content: Content) -> None:
    lang = user_lang(message.from_user, prefs)
    await message.answer(content.text("courses", lang), reply_markup=kb.enroll_inline(lang))


@router.message(F.text.in_(all_variants("btn_prices")))
async def prices(message: Message, prefs: UserPrefs, content: Content) -> None:
    lang = user_lang(message.from_user, prefs)
    await message.answer(content.text("prices", lang), reply_markup=kb.enroll_inline(lang))


@router.message(F.text.in_(all_variants("btn_contact")))
async def contact(message: Message, prefs: UserPrefs, content: Content) -> None:
    lang = user_lang(message.from_user, prefs)
    await message.answer(t("contact_info", lang, address=content.address(lang), phone=content.phone,
                           email=content.email, channel=content.channel_url))


@router.message(F.text.in_(all_variants("btn_channel")))
async def channel(message: Message, prefs: UserPrefs, content: Content) -> None:
    lang = user_lang(message.from_user, prefs)
    await message.answer(t("channel_text", lang, url=content.channel_url),
                         reply_markup=kb.channel_inline(lang, content.channel_url))


@router.message(F.text.in_(all_variants("btn_faq")))
async def faq_list(message: Message, prefs: UserPrefs, content: Content) -> None:
    lang = user_lang(message.from_user, prefs)
    await message.answer(t("faq_title", lang), reply_markup=kb.faq_kb(content, lang))


@router.callback_query(F.data.startswith("faq:"))
async def faq_answer(cb: CallbackQuery, prefs: UserPrefs, content: Content) -> None:
    lang = user_lang(cb.from_user, prefs)
    i = int(cb.data.split(":", 1)[1])
    await cb.answer()
    if 0 <= i < len(content.faq):
        await cb.message.answer(f"❓ {content.faq_question(i, lang)}\n\n{content.faq_answer(i, lang)}")


@router.message(F.text.in_(all_variants("btn_enroll") | all_variants("btn_enroll_chat")))
@router.message(Command("enroll"))
async def enroll(message: Message, state: FSMContext, prefs: UserPrefs) -> None:
    await start_form(message, state, "parent", user_lang(message.from_user, prefs))  # chat-anketa


@router.message(F.text.in_(all_variants("btn_teacher")))
@router.message(Command("teacher"))
async def teacher(message: Message, state: FSMContext, prefs: UserPrefs) -> None:
    await start_form(message, state, "teacher", user_lang(message.from_user, prefs))


@router.callback_query(F.data == "start:parent")
async def enroll_cb(cb: CallbackQuery, state: FSMContext, prefs: UserPrefs) -> None:
    await cb.answer()
    await offer_enroll(cb.message, state, user_lang(cb.from_user, prefs))
