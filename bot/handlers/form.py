"""Anketa mexanizmi: ota-ona va pedagog anketalari (savollar bot/forms.py da)."""
import html
import logging
import re

from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message, ReplyKeyboardRemove

from .. import keyboards as kb
from .. import webapp
from ..common import FormSG, id_tag, notify_admins, user_lang, user_tag
from ..config import Config
from ..content import Content
from ..forms import FORMS, SHEET_NAMES, Step, option_label
from ..storage import Storage, UserPrefs, now_berlin
from ..texts import all_variants, t

log = logging.getLogger(__name__)
router = Router(name="form")
router.message.filter(F.chat.type == "private")

PHONE_RE = re.compile(r"^\+?[\d\s\-()/]{7,20}$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[a-zA-Z]{2,}$")
PARENT_KEYS = ("parent_name", "phone", "city", "source")  # "Yana farzand qo'shish"da qayta so'ralmaydi

# Oxirgi ota-ona ma'lumotlari: "yana bir farzand" uchun (xotirada)
_last_parent: dict[int, dict] = {}


async def start_form(message: Message, state: FSMContext, form: str, lang: str,
                     answers: dict | None = None, start_idx: int = 0, consent: bool = False) -> None:
    await state.clear()
    await state.set_state(FormSG.filling)
    await state.update_data(form=form, idx=start_idx, answers=answers or {}, lang=lang, consent=consent)
    if start_idx == 0:
        await message.answer(t("form_parent_intro" if form == "parent" else "form_teacher_intro", lang))
    await ask_step(message, state)


async def offer_enroll(message: Message, state: FSMContext, lang: str, level: str | None = None) -> None:
    """Mini ilova ishlasa — uni ochadigan tugmani ko'rsatadi, aks holda chat-anketani boshlaydi."""
    if not webapp.enabled():
        answers = None
        if level:
            step = next(s for s in FORMS["parent"] if s.key == "uz_level")
            answers = {"uz_level": {"text": option_label(step, level, "uz"), "opt": level}}
        await start_form(message, state, "parent", lang, answers=answers)
        return
    await state.clear()
    await message.answer("👇", reply_markup=kb.main_menu(lang, level))
    await message.answer(t("webapp_hint", lang), reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=t("btn_chat_form", lang), callback_data=f"form:chat:{level or ''}")]]))


@router.callback_query(F.data.startswith("form:chat:"))
async def chat_form(cb: CallbackQuery, state: FSMContext, prefs: UserPrefs) -> None:
    await cb.answer()
    level = cb.data.split(":")[2]
    answers = None
    if level:
        step = next(s for s in FORMS["parent"] if s.key == "uz_level")
        answers = {"uz_level": {"text": option_label(step, level, "uz"), "opt": level}}
    await start_form(cb.message, state, "parent", user_lang(cb.from_user, prefs), answers=answers)


@router.message(F.web_app_data)
async def on_webapp(message: Message, state: FSMContext, bot: Bot, config: Config,
                    db: Storage, content: Content, prefs: UserPrefs) -> None:
    """Mini ilovadagi anketa yuborildi."""
    answers, lang = webapp.parse(message.web_app_data.data)
    if prefs.get_lang(message.from_user.id):
        lang = user_lang(message.from_user, prefs)
    if answers is None:
        log.warning("Mini ilovadan noto'g'ri ma'lumot: %.300s", message.web_app_data.data)
        await message.answer(t("webapp_bad", lang), reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text=t("btn_chat_form", lang), callback_data="form:chat:")]]))
        return
    await state.clear()
    saved = await save_form(bot, config, db, message, "parent", lang, answers)
    _last_parent[message.from_user.id] = {k: answers[k] for k in PARENT_KEYS if k in answers}
    done = t("parent_done", lang, channel=content.channel_url)
    if not saved and not db.sheets_ok and not config.admin_chat_id:
        done = t("save_error", lang, phone=content.phone)
    await message.answer(f"{done}\n\n{summary('parent', answers, lang)}", reply_markup=kb.main_menu(lang))
    await message.answer("👇", reply_markup=kb.add_child_inline(lang))


async def ask_step(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    steps = FORMS[data["form"]]
    lang = data["lang"]
    idx = data["idx"]
    while idx < len(steps) and steps[idx].key in data["answers"]:  # oldindan to'ldirilganlarni o'tkazish
        idx += 1
    await state.update_data(idx=idx)
    if idx >= len(steps):
        await finish_questions(message, state)
        return
    step = steps[idx]
    await message.answer(step.q.get(lang) or step.q["uz"], reply_markup=kb.step_kb(step, lang))


async def finish_questions(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    lang = data["lang"]
    if data.get("consent"):
        await show_confirm(message, state)
        return
    await state.set_state(FormSG.consent)
    await message.answer(t("consent_text", lang), reply_markup=kb.two_buttons(lang, "yes", "no"))


def summary(form: str, answers: dict, lang: str) -> str:
    lines = []
    for step in FORMS[form]:
        ans = answers.get(step.key)
        if not ans or not ans.get("text"):
            continue
        shown = option_label(step, ans["opt"], lang) if ans.get("opt") else ans["text"]
        label = re.split(r"[?(.]", step.q.get(lang) or step.q["uz"])[0].strip()
        lines.append(f"• {label}: {shown}")
    return "\n".join(lines)


async def show_confirm(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    lang = data["lang"]
    await state.set_state(FormSG.confirm)
    text = f"{t('confirm_title', lang)}\n\n{summary(data['form'], data['answers'], lang)}"
    await message.answer(text, reply_markup=kb.two_buttons(lang, "btn_confirm", "btn_restart"))


def parse_answer(step: Step, message: Message, lang: str) -> tuple[dict | None, str | None]:
    """(javob, xato_matni_kaliti) qaytaradi."""
    text = (message.text or "").strip()
    if step.optional and text in all_variants("btn_skip"):
        return {"text": ""}, None
    if step.kind == "phone":
        if message.contact:
            return {"text": message.contact.phone_number}, None
        if PHONE_RE.match(text) and sum(c.isdigit() for c in text) >= 7:
            return {"text": text}, None
        return None, "form_bad_phone"
    if step.kind == "email":
        return ({"text": text}, None) if EMAIL_RE.match(text) else (None, "form_bad_email")
    if step.kind == "file":
        if message.document:
            return {"text": message.document.file_name or "CV", "file_id": message.document.file_id}, None
        return None, "form_bad_file"
    if step.kind == "age":
        digits = re.sub(r"\D", "", text)
        if digits and 2 <= int(digits) <= 20:
            return {"text": digits}, None
        return None, "form_bad_age"
    if not text:
        return None, "form_bad_text"
    if step.kind == "choice":
        for key, labels in step.options:
            if text in labels.values():
                return {"text": labels["uz"], "opt": key}, None
        if not step.other:
            return None, "form_bad_input"
    return {"text": text[:1000]}, None


def _is_cancel(message: Message) -> bool:
    return (message.text or "").strip() in all_variants("btn_cancel") or message.text == "/cancel"


async def cancel(message: Message, state: FSMContext, lang: str) -> None:
    await state.clear()
    await message.answer(t("form_cancelled", lang), reply_markup=kb.main_menu(lang))


@router.message(FormSG.filling, ~F.text.startswith("/") | (F.text == "/cancel"))
async def on_answer(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    lang = data["lang"]
    if _is_cancel(message):
        await cancel(message, state, lang)
        return
    step = FORMS[data["form"]][data["idx"]]
    answer, error = parse_answer(step, message, lang)
    if error:
        await message.answer(t(error, lang), reply_markup=kb.step_kb(step, lang))
        return
    if step.kind == "age" and not 6 <= int(answer["text"]) <= 15:
        await message.answer(t("form_age_outside", lang))
    answers = dict(data["answers"])
    answers[step.key] = answer
    await state.update_data(answers=answers, idx=data["idx"] + 1)
    await ask_step(message, state)


@router.message(FormSG.consent, ~F.text.startswith("/") | (F.text == "/cancel"))
async def on_consent(message: Message, state: FSMContext, content: Content) -> None:
    data = await state.get_data()
    lang = data["lang"]
    text = (message.text or "").strip()
    if _is_cancel(message):
        await cancel(message, state, lang)
    elif text in all_variants("yes"):
        await state.update_data(consent=True)
        await show_confirm(message, state)
    elif text in all_variants("no"):
        await state.clear()
        await message.answer(t("consent_declined", lang, phone=content.phone), reply_markup=kb.main_menu(lang))
    else:
        await message.answer(t("form_bad_input", lang), reply_markup=kb.two_buttons(lang, "yes", "no"))


@router.message(FormSG.confirm, ~F.text.startswith("/") | (F.text == "/cancel"))
async def on_confirm(message: Message, state: FSMContext, bot: Bot, config: Config,
                     db: Storage, content: Content) -> None:
    data = await state.get_data()
    lang, form = data["lang"], data["form"]
    text = (message.text or "").strip()
    if _is_cancel(message):
        await cancel(message, state, lang)
        return
    if text in all_variants("btn_restart"):
        await start_form(message, state, form, lang, consent=True)
        return
    if text not in all_variants("btn_confirm"):
        await message.answer(t("form_bad_input", lang),
                             reply_markup=kb.two_buttons(lang, "btn_confirm", "btn_restart"))
        return

    answers = data["answers"]
    await state.clear()
    saved = await save_form(bot, config, db, message, form, lang, answers)
    if form == "parent":
        _last_parent[message.from_user.id] = {k: answers[k] for k in PARENT_KEYS if k in answers}
        done = t("parent_done", lang, channel=content.channel_url)
    else:
        done = t("teacher_done", lang)
    if not saved and not db.sheets_ok and not config.admin_chat_id:
        done = t("save_error", lang, phone=content.phone)
    await message.answer(done, reply_markup=kb.main_menu(lang))
    if form == "parent":
        await message.answer("👇", reply_markup=kb.add_child_inline(lang))


async def save_form(bot: Bot, config: Config, db: Storage, message: Message,
                    form: str, lang: str, answers: dict) -> bool:
    user = message.from_user
    steps = FORMS[form]
    headers = ["Sana", "Til", "Telegram ID", "Telegram", *[s.header for s in steps], "Rozilik", "Holat"]
    row = [now_berlin(), lang, str(user.id), f"@{user.username}" if user.username else user.full_name,
           *[answers.get(s.key, {}).get("text", "") for s in steps], "ha", "Yangi"]
    saved = await db.append(SHEET_NAMES[form], headers, row)

    title = "🆕 Yangi ota-ona anketasi" if form == "parent" else "👩‍🏫 Yangi pedagog arizasi"
    lines = [f"<b>{title}</b>", ""]
    for s in steps:
        value = answers.get(s.key, {}).get("text", "")
        if value:
            lines.append(f"<b>{html.escape(s.header)}:</b> {html.escape(value)}")
    lines += ["", f"Telegram: {user_tag(user)}", f"Til: {lang}", id_tag(user.id),
              "↩️ <i>Javob yozish uchun shu xabarga reply qiling.</i>"]
    if not saved:
        lines.append("⚠️ <i>Google Sheets'ga yozilmadi (faqat CSV zaxirada).</i>")
    card = await notify_admins(bot, config.admin_chat_id, "\n".join(lines))
    cv = answers.get("cv", {})
    if card and cv.get("file_id"):
        try:
            await bot.send_document(config.admin_chat_id, cv["file_id"], reply_to_message_id=card.message_id,
                                    caption=f"CV — {id_tag(user.id)}")
        except Exception:
            log.exception("CV faylini yuborib bo'lmadi")
    return saved or card is not None


@router.callback_query(F.data == "addchild")
async def add_child(cb: CallbackQuery, state: FSMContext, prefs: UserPrefs) -> None:
    lang = user_lang(cb.from_user, prefs)
    await cb.answer()
    parent = _last_parent.get(cb.from_user.id)
    if not parent:
        await start_form(cb.message, state, "parent", lang)
        return
    await cb.message.answer(t("form_parent_intro", lang), reply_markup=ReplyKeyboardRemove())
    await start_form(cb.message, state, "parent", lang, answers=dict(parent), start_idx=1, consent=True)
