"""Erkin savollar (AI / FAQ), administrator bilan aloqa va admin guruhidagi buyruqlar."""
import html
import logging
import re

from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from .. import keyboards as kb
from ..ai import AIHelper
from ..common import SupportSG, id_tag, notify_admins, user_lang, user_tag
from ..config import Config
from ..content import Content
from ..faq_match import match_faq
from ..forms import SHEET_NAMES
from ..storage import Storage, UserPrefs, now_berlin
from ..texts import all_variants, t

log = logging.getLogger(__name__)
router = Router(name="chat")
ID_RE = re.compile(r"#ID(\d+)")
QUESTIONS_SHEET = "Savollar"
QUESTIONS_HEADERS = ["Sana", "Til", "Telegram ID", "Telegram", "Savol", "Javob", "Kim javob berdi"]


async def log_question(db: Storage, message: Message, lang: str, question: str,
                       answer: str, who: str) -> None:
    user = message.from_user
    await db.append(QUESTIONS_SHEET, QUESTIONS_HEADERS, [
        now_berlin(), lang, str(user.id), f"@{user.username}" if user.username else user.full_name,
        question, answer, who,
    ])


async def forward_to_admins(bot: Bot, config: Config, message: Message, lang: str, title: str) -> bool:
    user = message.from_user
    body = message.text or message.caption or "(fayl / rasm)"
    card = await notify_admins(bot, config.admin_chat_id, "\n".join([
        f"<b>{title}</b>", "", html.escape(body[:3000]), "",
        f"Telegram: {user_tag(user)}", f"Til: {lang}", id_tag(user.id),
        "↩️ <i>Javob yozish uchun shu xabarga reply qiling.</i>",
    ]))
    if card and not message.text:
        try:
            await message.copy_to(config.admin_chat_id, reply_to_message_id=card.message_id)
        except Exception:
            log.exception("Faylni admin guruhiga nusxalab bo'lmadi")
    return card is not None


# ---------------------- Shaxsiy chat ----------------------

@router.message(F.chat.type == "private", Command("privacy"))
async def privacy(message: Message, prefs: UserPrefs) -> None:
    lang = user_lang(message.from_user, prefs)
    await message.answer(t("privacy", lang), reply_markup=kb.privacy_inline(lang))


@router.callback_query(F.data == "privacy:delete")
async def privacy_delete(cb: CallbackQuery, bot: Bot, config: Config, prefs: UserPrefs) -> None:
    lang = user_lang(cb.from_user, prefs)
    await cb.answer()
    await notify_admins(bot, config.admin_chat_id,
                        f"🗑 <b>Ma'lumotlarni o'chirish so'rovi (GDPR)</b>\n\n{user_tag(cb.from_user)}\n"
                        f"{id_tag(cb.from_user.id)}\n<i>Google Sheets'dan shu Telegram ID qatorlarini "
                        f"30 kun ichida o'chiring.</i>")
    await cb.message.answer(t("delete_requested", lang))


@router.message(F.chat.type == "private", F.text.in_(all_variants("btn_human")))
async def human_start(message: Message, state: FSMContext, prefs: UserPrefs) -> None:
    lang = user_lang(message.from_user, prefs)
    await state.set_state(SupportSG.waiting)
    await message.answer(t("human_prompt", lang), reply_markup=kb.two_buttons(lang, "btn_back_menu", "btn_cancel"))


@router.message(F.chat.type == "private", SupportSG.waiting)
async def human_message(message: Message, state: FSMContext, bot: Bot, config: Config,
                        db: Storage, prefs: UserPrefs) -> None:
    lang = user_lang(message.from_user, prefs)
    await state.clear()
    text = (message.text or "").strip()
    if text in all_variants("btn_cancel") | all_variants("btn_back_menu") or text.startswith("/"):
        await message.answer(t("menu_hint", lang), reply_markup=kb.main_menu(lang))
        return
    await forward_to_admins(bot, config, message, lang, "💬 Administratorga xabar")
    await log_question(db, message, lang, text or "(fayl)", "", "Administratorga yuborildi")
    await message.answer(t("human_sent", lang), reply_markup=kb.main_menu(lang))


@router.message(F.chat.type == "private", F.text, ~F.text.startswith("/"))
async def free_text(message: Message, bot: Bot, config: Config, db: Storage,
                    prefs: UserPrefs, content: Content, ai: AIHelper | None) -> None:
    """Menyudan tashqari har qanday savol: avval AI (yoqilgan bo'lsa), keyin FAQ, keyin odam."""
    lang = user_lang(message.from_user, prefs)
    question = message.text.strip()

    if ai is not None:
        if ai.over_limit(message.from_user.id):
            await forward_to_admins(bot, config, message, lang, "❓ Savol (limit tugadi)")
            await log_question(db, message, lang, question, "", "Administratorga yuborildi")
            await message.answer(t("rate_limited", lang))
            return
        await bot.send_chat_action(message.chat.id, "typing")
        answer = await ai.answer(message.from_user.id, question, lang)
        if answer:
            await message.answer(answer)
            await log_question(db, message, lang, question, answer, "AI")
            return
    else:
        i = match_faq(content, question)
        if i is not None:
            answer = content.faq_answer(i, lang)
            await message.answer(f"{answer}\n\n{t('faq_more', lang)}")
            await log_question(db, message, lang, question, answer, "FAQ")
            return

    await forward_to_admins(bot, config, message, lang, "❓ Bot javob bera olmagan savol")
    await log_question(db, message, lang, question, "", "Administratorga yuborildi")
    await message.answer(t("handoff", lang))


@router.message(F.chat.type == "private")
async def other_private(message: Message, bot: Bot, config: Config, prefs: UserPrefs) -> None:
    """Rasm, ovozli xabar va h.k. — administratorga yuboriladi."""
    if message.text and message.text.startswith("/"):
        await message.answer(t("menu_hint", user_lang(message.from_user, prefs)))
        return
    lang = user_lang(message.from_user, prefs)
    await forward_to_admins(bot, config, message, lang, "📎 Foydalanuvchidan xabar")
    await message.answer(t("human_sent", lang))


# ---------------------- Admin guruhi ----------------------

@router.message(Command("id"))
async def cmd_id(message: Message) -> None:
    """Sozlash uchun: guruh yoki foydalanuvchi ID raqamini ko'rsatadi."""
    await message.reply(f"Chat ID: <code>{message.chat.id}</code>\nSizning ID: <code>{message.from_user.id}</code>",
                        parse_mode="HTML")


def _is_admin_chat(message: Message, config: Config) -> bool:
    return bool(config.admin_chat_id) and message.chat.id == config.admin_chat_id


@router.message(Command("stats"))
async def cmd_stats(message: Message, config: Config, db: Storage, prefs: UserPrefs) -> None:
    if not (_is_admin_chat(message, config) or message.from_user.id in config.admin_ids):
        return
    await message.reply(
        "📊 Statistika (bot oxirgi marta ishga tushgandan beri)\n"
        f"👥 Foydalanuvchilar: {len(prefs)}\n"
        f"📝 Ota-ona anketalari: {db.count_rows(SHEET_NAMES['parent'])}\n"
        f"👩‍🏫 Pedagog arizalari: {db.count_rows(SHEET_NAMES['teacher'])}\n"
        f"❓ Savollar: {db.count_rows(QUESTIONS_SHEET)}\n"
        f"Google Sheets: {'✅ ulangan' if db.sheets_ok else '❌ ulanmagan'}"
    )


@router.message(F.reply_to_message, F.chat.type.in_({"group", "supergroup"}))
async def admin_reply(message: Message, bot: Bot, config: Config, db: Storage, prefs: UserPrefs) -> None:
    """Admin guruhida bot kartochkasiga reply qilinsa — javob foydalanuvchiga boradi."""
    if not _is_admin_chat(message, config):
        return
    replied = message.reply_to_message
    if not replied.from_user or replied.from_user.id != bot.id:
        return
    found = ID_RE.search(replied.text or replied.caption or "")
    if not found:
        return
    user_id = int(found.group(1))
    lang = prefs.get_lang(user_id) or "uz"
    try:
        await bot.send_message(user_id, t("admin_reply_prefix", lang))
        await message.copy_to(user_id)
    except Exception as e:
        await message.reply(f"⚠️ Yuborib bo'lmadi: {e}")
        return
    await message.reply("✅ Yuborildi")
    await db.append(QUESTIONS_SHEET, QUESTIONS_HEADERS, [
        now_berlin(), lang, str(user_id), "", "", message.text or message.caption or "(fayl)",
        f"Admin: {message.from_user.full_name}",
    ])
