"""Daraja testi: bola ismi -> 8 ta rasmli savol (3 bosqich) -> shaxsiy diplom -> anketa / sinov darsi."""
import asyncio
import html
import logging
from pathlib import Path
from urllib.parse import quote

from aiogram import Bot, F, Router
from aiogram.dispatcher.event.bases import SkipHandler
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (BufferedInputFile, CallbackQuery, FSInputFile, InlineKeyboardButton,
                           InlineKeyboardMarkup, Message)

from ..common import user_lang
from ..quiz import DONT_KNOW, GROUP, PRAISE, QUESTIONS, REVEAL, level_for
from ..storage import Storage, UserPrefs, now_berlin
from ..texts import all_variants, t
from .form import offer_enroll

log = logging.getLogger(__name__)
router = Router(name="quiz")
ASSETS = Path(__file__).resolve().parent.parent.parent / "assets"
_photo_ids: dict[int, str] = {}  # rasmni bir marta yuklab, keyin Telegram file_id bilan yuborish


class QuizSG(StatesGroup):
    name = State()


def _kb(qi: int, score: int, lang: str) -> InlineKeyboardMarkup:
    q = QUESTIONS[qi]
    row = [InlineKeyboardButton(text=opt, callback_data=f"qz:{qi}:{score}:{i}") for i, opt in enumerate(q.options)]
    return InlineKeyboardMarkup(inline_keyboard=[
        row, [InlineKeyboardButton(text=DONT_KNOW[lang], callback_data=f"qz:{qi}:{score}:x")]])


def _stars(score: int, done: int) -> str:
    return "⭐" * score + "▫️" * (done - score)


async def send_question(message: Message, qi: int, score: int, lang: str, name: str = "") -> None:
    q = QUESTIONS[qi]
    head = f"{qi + 1}/{len(QUESTIONS)}"
    if qi:
        head += f" · {_stars(score, qi)}"
    who = f"🧒 {name}\n" if name else ""
    caption = f"{head}\n{who}{q.prompt[lang]}"
    photo = _photo_ids.get(qi)
    path = ASSETS / f"quiz{qi + 1}.jpg"
    if photo is None and path.exists():
        photo = FSInputFile(path)
    if photo is None:  # rasm yo'q bo'lsa — matn
        await message.answer(f"{caption}\n\n{q.card_text or q.card_emoji or ''}\n{q.card_title}",
                             reply_markup=_kb(qi, score, lang))
        return
    sent = await message.answer_photo(photo, caption=caption, reply_markup=_kb(qi, score, lang))
    if sent.photo:
        _photo_ids[qi] = sent.photo[-1].file_id


@router.message(F.chat.type == "private", F.text.in_(all_variants("btn_quiz")))
@router.message(F.chat.type == "private", Command("test"))
async def quiz_intro(message: Message, state: FSMContext, prefs: UserPrefs, lang: str | None = None) -> None:
    await state.clear()
    await state.set_state(QuizSG.name)
    lang = lang or user_lang(message.from_user, prefs)
    await message.answer(t("quiz_intro", lang), parse_mode="HTML", reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=t("btn_quiz_noname", lang), callback_data="qz:start")]]))


_MENU_KEYS = ("btn_enroll", "btn_trial", "btn_quiz", "btn_courses", "btn_prices", "btn_faq", "btn_about",
              "btn_teacher", "btn_contact", "btn_channel", "btn_human", "btn_lang", "btn_app", "btn_tales", "btn_enroll_chat",
              "btn_cancel", "btn_back_menu", "btn_skip")


def menu_texts() -> set[str]:
    out: set[str] = set()
    for key in _MENU_KEYS:
        try:
            out |= set(all_variants(key))
        except Exception:
            pass
    return out


def _looks_like_name(text: str) -> bool:
    return len(text) <= 30 and len(text.split()) <= 3 and "?" not in text and text not in menu_texts()


@router.message(QuizSG.name, F.chat.type == "private", F.text, ~F.text.startswith("/"))
async def quiz_name(message: Message, state: FSMContext, prefs: UserPrefs) -> None:
    text = " ".join(message.text.split())
    await state.set_state(None)
    if not _looks_like_name(text):
        # Menyu tugmasi yoki savol — testni to'xtatib, xabarni boshqa bo'limlarga beramiz
        raise SkipHandler()
    lang = user_lang(message.from_user, prefs)
    name = text
    await state.update_data(qname=name)
    await message.answer(t("quiz_go", lang, name=name))
    await send_question(message, 0, 0, lang, name)


@router.callback_query(F.data.in_({"qz:start", "qz:again"}))
async def quiz_start(cb: CallbackQuery, state: FSMContext, prefs: UserPrefs) -> None:
    await cb.answer()
    if cb.data == "qz:start":
        await state.set_state(None)
        await state.update_data(qname="")
    try:
        await cb.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    name = (await state.get_data()).get("qname", "")
    await send_question(cb.message, 0, 0, user_lang(cb.from_user, prefs), name)


@router.callback_query(F.data.regexp(r"^qz:\d+:\d+:(\d+|x)$"))
async def quiz_answer(cb: CallbackQuery, state: FSMContext, bot: Bot, prefs: UserPrefs, db: Storage) -> None:
    lang = user_lang(cb.from_user, prefs)
    _, qi, score, choice = cb.data.split(":")
    qi, score = int(qi), int(score)
    if qi >= len(QUESTIONS):
        await cb.answer()
        return
    right = choice != "x" and int(choice) == QUESTIONS[qi].correct
    score += int(right)
    # Har javobdan keyin to'g'ri so'zni ko'rsatamiz — bola o'rganadi
    await cb.answer(t("quiz_right" if right else "quiz_wrong", lang, answer=REVEAL[qi]))
    try:  # eski savol tugmalarini olib tashlash (ikki marta bosilmasin)
        await cb.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    name = (await state.get_data()).get("qname", "")
    if qi + 1 < len(QUESTIONS):
        await send_question(cb.message, qi + 1, score, lang, name)
        return
    await send_result(cb, bot, db, lang, name, score)


async def _share_url(bot: Bot, lang: str) -> str | None:
    try:
        me = await bot.me()
    except Exception:
        return None
    username = getattr(me, "username", None)
    if not username:
        return None
    link = f"https://t.me/{username}?start=test"
    return f"https://t.me/share/url?url={quote(link)}&text={quote(t('quiz_share_text', lang))}"


async def send_result(cb: CallbackQuery, bot: Bot, db: Storage, lang: str, name: str, score: int) -> None:
    level = level_for(score)
    total = len(QUESTIONS)
    rows = [
        [InlineKeyboardButton(text=t("btn_quiz_enroll", lang), callback_data=f"qz:enroll:{level}")],
        [InlineKeyboardButton(text=t("btn_trial", lang), callback_data="tr:open")],
    ]
    share = await _share_url(bot, lang)
    if share:
        rows.append([InlineKeyboardButton(text=t("btn_quiz_share", lang), url=share)])
    rows.append([InlineKeyboardButton(text=t("btn_quiz_again", lang), callback_data="qz:again")])
    text = t("quiz_result", lang, stars="⭐" * score + "☆" * (total - score), score=score, total=total,
             praise=PRAISE[level][lang], group=GROUP[level][lang])
    if name:
        text = t("quiz_result_name", lang, name=html.escape(name)) + "\n\n" + text
    markup = InlineKeyboardMarkup(inline_keyboard=rows)
    try:  # shaxsiy diplom rasmi (Pillow kerak; bo'lmasa — oddiy matn)
        from .. import diploma
        jpg = await asyncio.to_thread(diploma.render, name, score, total, GROUP[level][lang], lang)
        await cb.message.answer_photo(BufferedInputFile(jpg, "diplom.jpg"), caption=text, parse_mode="HTML",
                                      reply_markup=markup)
    except Exception:
        log.exception("Diplom rasmini yaratib bo'lmadi")
        await cb.message.answer(text, parse_mode="HTML", reply_markup=markup)
    user = cb.from_user
    await db.append("Testlar", ["Sana", "Til", "Telegram ID", "Telegram", "Ball", "Tavsiya", "Bola ismi"], [
        now_berlin(), lang, str(user.id), f"@{user.username}" if user.username else user.full_name,
        f"{score}/{total}", GROUP[level]["uz"], name,
    ])


@router.callback_query(F.data.startswith("qz:enroll:"))
async def quiz_enroll(cb: CallbackQuery, state: FSMContext, prefs: UserPrefs) -> None:
    lang = user_lang(cb.from_user, prefs)
    level = cb.data.split(":")[2]
    await cb.answer()
    await offer_enroll(cb.message, state, lang, level=level)
