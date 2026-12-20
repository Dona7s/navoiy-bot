"""Bepul sinov darsiga yozilish: vaqt tanlash -> bola ismi, yoshi, telefon -> tasdiq -> eslatma."""
import asyncio
import html
import logging

from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from .. import keyboards as kb
from ..common import id_tag, notify_admins, user_lang, user_tag
from ..config import Config
from ..content import Content
from ..forms import PARENT_FORM
from ..storage import Storage, UserPrefs, now_berlin
from ..texts import all_variants, t
from ..trial import Bookings, Booking, fmt_date, fmt_short, now, parse_key, slot_key
from . import form as form_handlers

log = logging.getLogger(__name__)
router = Router(name="trial")

SHEET = "Sinov darslari"
HEADERS = ["Sana", "Til", "Telegram ID", "Telegram", "Dars vaqti", "Bola ismi", "Bola yoshi", "Telefon", "Holat"]
STEPS = {s.key: s for s in PARENT_FORM if s.key in ("child_name", "child_age", "phone")}
ORDER = ("child_name", "child_age", "phone")


class TrialSG(StatesGroup):
    filling = State()
    confirm = State()


def place(content: Content, lang: str) -> str:
    p = content.trial.place
    return (p.get(lang) or p.get("uz") or "").strip() or content.address(lang)


def _booking_kb(b: Booking, lang: str, with_yes: bool = False) -> InlineKeyboardMarkup:
    row = [InlineKeyboardButton(text=t("btn_trial_cancel", lang), callback_data=f"tr:cancel:{b.id}")]
    if with_yes:
        row.insert(0, InlineKeyboardButton(text=t("btn_trial_yes", lang), callback_data=f"tr:yes:{b.id}"))
    return InlineKeyboardMarkup(inline_keyboard=[row])


async def _log(db: Storage, b: Booking, status: str) -> bool:
    return await db.append(SHEET, HEADERS, [
        now_berlin(), b.lang, str(b.user_id), b.parent, f"{b.dt:%Y-%m-%d %H:%M}",
        b.child_name, b.child_age, b.phone, status])


# ---------- 1. Vaqt tanlash ----------
async def show_slots(message: Message, state: FSMContext, user, lang: str,
                     content: Content, bookings: Bookings) -> None:
    await state.clear()
    sched = content.trial
    if not sched.enabled:  # jadval yo'q -> oddiy anketa
        await form_handlers.start_form(message, state, "parent", lang)
        return
    lines = [t("trial_intro", lang, minutes=sched.duration)]
    rows = []
    for b in bookings.active_for_user(user.id):
        lines.append(t("trial_existing", lang, when=fmt_date(b.dt, lang), child=html.escape(b.child_name)))
        rows.append([InlineKeyboardButton(text=f"{t('btn_trial_cancel', lang)} · {fmt_short(b.dt, lang)}",
                                          callback_data=f"tr:cancel:{b.id}")])
    free = []
    for dt, seats in sched.upcoming():
        left = seats - bookings.taken(slot_key(dt))
        if left > 0:
            free.append(InlineKeyboardButton(text=f"{fmt_short(dt, lang)} · {t('trial_left', lang, n=left)}",
                                             callback_data=f"tr:pick:{slot_key(dt)}"))
    if not free:
        lines.append(t("trial_none", lang))
        rows.append([InlineKeyboardButton(text=t("btn_enroll", lang), callback_data="start:parent")])
    rows = [[b] for b in free[:12]] + rows
    await message.answer("\n\n".join(lines), parse_mode="HTML",
                         reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))


@router.message(F.chat.type == "private", F.text.in_(all_variants("btn_trial")))
@router.message(F.chat.type == "private", Command("trial"))
async def trial_menu(message: Message, state: FSMContext, prefs: UserPrefs,
                     content: Content, bookings: Bookings) -> None:
    await show_slots(message, state, message.from_user, user_lang(message.from_user, prefs), content, bookings)


@router.callback_query(F.data == "tr:open")
async def trial_open(cb: CallbackQuery, state: FSMContext, prefs: UserPrefs,
                     content: Content, bookings: Bookings) -> None:
    await cb.answer()
    await show_slots(cb.message, state, cb.from_user, user_lang(cb.from_user, prefs), content, bookings)


def _free(key: str, content: Content, bookings: Bookings) -> bool:
    seats = content.trial.seats_for(parse_key(key))
    return seats is not None and bookings.taken(key) < seats


@router.callback_query(F.data.regexp(r"^tr:pick:\d{12}$"))
async def trial_pick(cb: CallbackQuery, state: FSMContext, prefs: UserPrefs,
                     content: Content, bookings: Bookings) -> None:
    lang = user_lang(cb.from_user, prefs)
    key = cb.data.split(":")[2]
    if not _free(key, content, bookings):
        await cb.answer(t("trial_full", lang), show_alert=True)
        return
    await cb.answer()
    try:
        await cb.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    answers = {}
    last = form_handlers._last_parent.get(cb.from_user.id, {})
    if last.get("phone"):
        answers["phone"] = last["phone"]["text"]
    await state.clear()
    await state.set_state(TrialSG.filling)
    await state.update_data(slot=key, lang=lang, answers=answers)
    await cb.message.answer(t("trial_picked", lang, when=fmt_date(parse_key(key), lang)), parse_mode="HTML")
    await _ask_next(cb.message, state, content)


# ---------- 2. Savollar ----------
async def _ask_next(message: Message, state: FSMContext, content: Content) -> None:
    data = await state.get_data()
    lang = data["lang"]
    for key in ORDER:
        if key not in data["answers"]:
            step = STEPS[key]
            await message.answer(step.q.get(lang) or step.q["uz"], reply_markup=kb.step_kb(step, lang))
            return
    await state.set_state(TrialSG.confirm)
    await _show_confirm(message, data, content)


async def _show_confirm(message: Message, data: dict, content: Content) -> None:
    lang, a = data["lang"], data["answers"]
    await message.answer(
        t("trial_confirm", lang, when=fmt_date(parse_key(data["slot"]), lang), child=html.escape(a["child_name"]),
          age=a["child_age"], phone=html.escape(a["phone"]), place=html.escape(place(content, lang))),
        parse_mode="HTML", reply_markup=kb.two_buttons(lang, "btn_trial_book", "btn_cancel"))


def _is_cancel(message: Message) -> bool:
    return (message.text or "").strip() in all_variants("btn_cancel") or message.text == "/cancel"


@router.message(TrialSG.filling, F.chat.type == "private", ~F.text.startswith("/") | (F.text == "/cancel"))
async def trial_answer(message: Message, state: FSMContext, content: Content) -> None:
    data = await state.get_data()
    lang = data["lang"]
    if _is_cancel(message):
        await form_handlers.cancel(message, state, lang)
        return
    key = next(k for k in ORDER if k not in data["answers"])
    step = STEPS[key]
    answer, error = form_handlers.parse_answer(step, message, lang)
    if error:
        await message.answer(t(error, lang), reply_markup=kb.step_kb(step, lang))
        return
    answers = {**data["answers"], key: answer["text"]}
    await state.update_data(answers=answers)
    await _ask_next(message, state, content)


# ---------- 3. Tasdiqlash ----------
@router.message(TrialSG.confirm, F.chat.type == "private", ~F.text.startswith("/") | (F.text == "/cancel"))
async def trial_confirm(message: Message, state: FSMContext, bot: Bot, config: Config, db: Storage,
                        content: Content, bookings: Bookings) -> None:
    data = await state.get_data()
    lang, a, key = data["lang"], data["answers"], data["slot"]
    text = (message.text or "").strip()
    if _is_cancel(message):
        await form_handlers.cancel(message, state, lang)
        return
    if text not in all_variants("btn_trial_book"):
        await _show_confirm(message, data, content)
        return
    await state.clear()
    if not _free(key, content, bookings):
        await message.answer(t("trial_full", lang), reply_markup=kb.main_menu(lang))
        await show_slots(message, state, message.from_user, lang, content, bookings)
        return
    user = message.from_user
    dt = parse_key(key)
    b = bookings.add(user_id=user.id, lang=lang, slot=key, child_name=a["child_name"], child_age=a["child_age"],
                     phone=a["phone"], parent=f"@{user.username}" if user.username else user.full_name,
                     created=now_berlin(),
                     reminded=now() >= content.trial.remind_at(dt))  # eslatma vaqti o'tgan bo'lsa — yubormaymiz
    saved = await _log(db, b, "Yozildi")
    seats = content.trial.seats_for(dt) or 0
    lines = ["🗓 <b>Yangi sinov darsi yozilishi</b>", "",
             f"<b>Vaqt:</b> {fmt_date(dt, 'uz')}",
             f"<b>Bola:</b> {html.escape(b.child_name)}, {html.escape(b.child_age)} yosh",
             f"<b>Telefon:</b> {html.escape(b.phone)}",
             f"<b>Band:</b> {bookings.taken(key)}/{seats}", "",
             f"Telegram: {user_tag(user)}", f"Til: {lang}", id_tag(user.id),
             "↩️ <i>Javob yozish uchun shu xabarga reply qiling. Ro'yxat: /sinovlar</i>"]
    if not saved:
        lines.append("⚠️ <i>Google Sheets'ga yozilmadi (faqat CSV zaxirada).</i>")
    await notify_admins(bot, config.admin_chat_id, "\n".join(lines))
    await message.answer(t("trial_done", lang, when=fmt_date(dt, lang), place=html.escape(place(content, lang))),
                         parse_mode="HTML", reply_markup=kb.main_menu(lang))
    await message.answer("👇", reply_markup=_booking_kb(b, lang))


# ---------- Bekor qilish / "Kelamiz" ----------
@router.callback_query(F.data.regexp(r"^tr:(cancel|yes):\w+$"))
async def trial_action(cb: CallbackQuery, bot: Bot, config: Config, db: Storage,
                       prefs: UserPrefs, bookings: Bookings) -> None:
    lang = user_lang(cb.from_user, prefs)
    _, action, bid = cb.data.split(":")
    b = bookings.get(bid)
    if not b or b.user_id != cb.from_user.id or b.status != "active" or b.dt <= now():
        await cb.answer(t("trial_gone", lang), show_alert=True)
        return
    await cb.answer()
    try:
        await cb.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    who = f"{html.escape(b.child_name)} ({html.escape(b.child_age)} yosh), {fmt_date(b.dt, 'uz')}"
    if action == "cancel":
        bookings.update(b, status="cancelled")
        await _log(db, b, "Bekor qilindi")
        await notify_admins(bot, config.admin_chat_id,
                            f"❌ <b>Sinov darsi bekor qilindi</b>\n{who}\n{user_tag(cb.from_user)}\n{id_tag(b.user_id)}")
        await cb.message.answer(t("trial_cancelled", lang))
    else:
        bookings.update(b, confirmed=True)
        await _log(db, b, "Keladi (tasdiqladi)")
        await notify_admins(bot, config.admin_chat_id,
                            f"✅ <b>Ota-ona kelishini tasdiqladi</b>\n{who}\n{id_tag(b.user_id)}")
        await cb.message.answer(t("trial_see_you", lang))


# ---------- Admin: /sinovlar ----------
@router.message(Command("sinovlar"))
async def admin_list(message: Message, config: Config, bookings: Bookings) -> None:
    is_admin = bool(config.admin_chat_id) and message.chat.id == config.admin_chat_id
    if not (is_admin or message.from_user.id in config.admin_ids):
        return
    items = bookings.upcoming()
    if not items:
        await message.reply("🗓 Kelgusi sinov darslariga hozircha hech kim yozilmagan.")
        return
    lines, current = ["🗓 <b>Kelgusi sinov darslari</b>"], None
    for b in items:
        if b.slot != current:
            current = b.slot
            lines.append(f"\n<b>{fmt_date(b.dt, 'uz')}</b>")
        mark = "✅" if b.confirmed else "•"
        lines.append(f"{mark} {html.escape(b.child_name)}, {html.escape(b.child_age)} yosh — "
                     f"{html.escape(b.phone)} ({html.escape(b.parent)})")
    lines.append("\n<i>✅ — eslatmadan keyin kelishini tasdiqlagan</i>")
    await message.reply("\n".join(lines), parse_mode="HTML")


# ---------- Eslatmalar (fon vazifasi) ----------
async def send_due_reminders(bot: Bot, bookings: Bookings, content: Content, at=None) -> int:
    sent = 0
    for b in bookings.due_reminders(content.trial, at):
        try:
            await bot.send_message(
                b.user_id, t("trial_reminder", b.lang, when=fmt_date(b.dt, b.lang),
                             child=html.escape(b.child_name), place=html.escape(place(content, b.lang))),
                parse_mode="HTML", reply_markup=_booking_kb(b, b.lang, with_yes=True))
            sent += 1
        except Exception:
            log.exception("Eslatmani yuborib bo'lmadi (%s)", b.id)
        bookings.update(b, reminded=True)
    return sent


async def reminder_loop(bot: Bot, bookings: Bookings, content: Content, every: int = 300) -> None:
    while True:
        try:
            await send_due_reminders(bot, bookings, content)
        except Exception:
            log.exception("Eslatmalar tekshiruvida xato")
        await asyncio.sleep(every)
