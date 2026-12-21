"""Mini ilovadan kelgan ma'lumot: anketa yoki «sinov darsi» / «daraja testi» tugmalari."""
import json
import logging

from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message

from .. import keyboards as kb
from .. import webapp
from ..common import user_lang
from ..config import Config
from ..forms import FORMS
from ..content import Content
from ..storage import Storage, UserPrefs
from ..texts import t
from ..trial import Bookings
from .form import PARENT_KEYS, _last_parent, save_form, start_form, summary
from .quiz import quiz_intro
from .trial import show_slots

log = logging.getLogger(__name__)
router = Router(name="webapp")
router.message.filter(F.chat.type == "private")


def _action(raw: str) -> str | None:
    try:
        data = json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        return None
    return data.get("action") if isinstance(data, dict) else None


@router.message(F.web_app_data)
async def on_webapp(message: Message, state: FSMContext, bot: Bot, config: Config, db: Storage,
                    content: Content, prefs: UserPrefs, bookings: Bookings) -> None:
    raw = message.web_app_data.data
    action = _action(raw)
    if action == "trial":
        await show_slots(message, state, message.from_user, user_lang(message.from_user, prefs), content, bookings)
        return
    if action == "quiz":
        await quiz_intro(message, state, prefs)
        return

    answers, lang, form = webapp.parse(raw)
    if prefs.get_lang(message.from_user.id):
        lang = user_lang(message.from_user, prefs)
    if answers is None:
        log.warning("Mini ilovadan noto'g'ri ma'lumot: %.300s", raw)
        fallback = "form:teacher" if form == "teacher" else "form:chat:"
        await message.answer(t("webapp_bad", lang), reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text=t("btn_chat_form", lang), callback_data=fallback)]]))
        return
    if form == "teacher":
        # Mini ilova fayl yubora olmaydi: CV ni chatda so'raymiz, keyin tekshirib yuborish
        for step in FORMS["teacher"]:  # formada bo'sh qoldirilgan ixtiyoriy savollar chatda qayta so'ralmasin
            if step.kind != "file" and step.key not in answers:
                answers[step.key] = {"text": ""}
        await message.answer(t("teacher_webapp_cv", lang))
        await start_form(message, state, "teacher", lang, answers=answers, start_idx=1, consent=True)
        return
    await state.clear()
    saved = await save_form(bot, config, db, message, "parent", lang, answers)
    _last_parent[message.from_user.id] = {k: answers[k] for k in PARENT_KEYS if k in answers}
    done = t("parent_done", lang, channel=content.channel_url)
    if not saved and not db.sheets_ok and not config.admin_chat_id:
        done = t("save_error", lang, phone=content.phone)
    await message.answer(f"{done}\n\n{summary('parent', answers, lang)}", reply_markup=kb.main_menu(lang))
    await message.answer("👇", reply_markup=kb.add_child_inline(lang))
