"""Daraja testi: 6 ta rasmli savol -> tavsiya -> anketaga o'tish."""
import logging
from pathlib import Path

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, FSInputFile, InlineKeyboardButton, InlineKeyboardMarkup, Message

from ..common import user_lang
from ..forms import PARENT_FORM, option_label
from ..quiz import DONT_KNOW, GROUP, PRAISE, QUESTIONS, level_for
from ..storage import Storage, UserPrefs, now_berlin
from ..texts import all_variants, t
from .form import start_form

log = logging.getLogger(__name__)
router = Router(name="quiz")
ASSETS = Path(__file__).resolve().parent.parent.parent / "assets"
_photo_ids: dict[int, str] = {}  # rasmni bir marta yuklab, keyin Telegram file_id bilan yuborish
UZ_LEVEL_STEP = next(s for s in PARENT_FORM if s.key == "uz_level")


def _kb(qi: int, score: int, lang: str) -> InlineKeyboardMarkup:
    q = QUESTIONS[qi]
    row = [InlineKeyboardButton(text=opt, callback_data=f"qz:{qi}:{score}:{i}") for i, opt in enumerate(q.options)]
    return InlineKeyboardMarkup(inline_keyboard=[
        row, [InlineKeyboardButton(text=DONT_KNOW[lang], callback_data=f"qz:{qi}:{score}:x")]])


async def send_question(message: Message, qi: int, score: int, lang: str) -> None:
    q = QUESTIONS[qi]
    caption = f"{qi + 1}/{len(QUESTIONS)} · {q.prompt[lang]}"
    photo = _photo_ids.get(qi)
    path = ASSETS / f"quiz{qi + 1}.jpg"
    if photo is None and path.exists():
        photo = FSInputFile(path)
    if photo is None:  # rasm yo'q bo'lsa — matn
        await message.answer(f"{caption}\n\n{q.card_text or q.card_emoji or ''}\n<b>{q.card_title}</b>",
                             parse_mode="HTML", reply_markup=_kb(qi, score, lang))
        return
    sent = await message.answer_photo(photo, caption=caption, reply_markup=_kb(qi, score, lang))
    if sent.photo:
        _photo_ids[qi] = sent.photo[-1].file_id


@router.message(F.chat.type == "private", F.text.in_(all_variants("btn_quiz")))
@router.message(F.chat.type == "private", Command("test"))
async def quiz_intro(message: Message, state: FSMContext, prefs: UserPrefs) -> None:
    await state.clear()
    lang = user_lang(message.from_user, prefs)
    await message.answer(t("quiz_intro", lang), reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=t("btn_quiz_start", lang), callback_data="qz:start")]]))


@router.callback_query(F.data.in_({"qz:start", "qz:again"}))
async def quiz_start(cb: CallbackQuery, prefs: UserPrefs) -> None:
    await cb.answer()
    await cb.message.edit_reply_markup(reply_markup=None)
    await send_question(cb.message, 0, 0, user_lang(cb.from_user, prefs))


@router.callback_query(F.data.regexp(r"^qz:\d+:\d+:(\d+|x)$"))
async def quiz_answer(cb: CallbackQuery, prefs: UserPrefs, db: Storage) -> None:
    lang = user_lang(cb.from_user, prefs)
    _, qi, score, choice = cb.data.split(":")
    qi, score = int(qi), int(score)
    if qi >= len(QUESTIONS):
        await cb.answer()
        return
    right = choice != "x" and int(choice) == QUESTIONS[qi].correct
    score += int(right)
    await cb.answer(t("quiz_right" if right else "quiz_wrong", lang))
    try:  # eski savol tugmalarini olib tashlash (ikki marta bosilmasin)
        await cb.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    if qi + 1 < len(QUESTIONS):
        await send_question(cb.message, qi + 1, score, lang)
        return

    level = level_for(score)
    total = len(QUESTIONS)
    await cb.message.answer(
        t("quiz_result", lang, stars="⭐" * score + "☆" * (total - score), score=score, total=total,
          praise=PRAISE[level][lang], group=GROUP[level][lang]),
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=t("btn_quiz_enroll", lang), callback_data=f"qz:enroll:{level}")],
            [InlineKeyboardButton(text=t("btn_trial", lang), callback_data="tr:open")],
            [InlineKeyboardButton(text=t("btn_quiz_again", lang), callback_data="qz:again")],
        ]))
    user = cb.from_user
    await db.append("Testlar", ["Sana", "Til", "Telegram ID", "Telegram", "Ball", "Tavsiya"], [
        now_berlin(), lang, str(user.id), f"@{user.username}" if user.username else user.full_name,
        f"{score}/{total}", GROUP[level]["uz"],
    ])


@router.callback_query(F.data.startswith("qz:enroll:"))
async def quiz_enroll(cb: CallbackQuery, state: FSMContext, prefs: UserPrefs) -> None:
    lang = user_lang(cb.from_user, prefs)
    level = cb.data.split(":")[2]
    await cb.answer()
    prefilled = {"uz_level": {"text": option_label(UZ_LEVEL_STEP, level, "uz"), "opt": level}}
    await start_form(cb.message, state, "parent", lang, answers=prefilled)
