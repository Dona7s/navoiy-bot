"""🎧 Ertaklar bo'limi: ota-onalar uchun ro'yxat va admin guruhidan ovoz qo'shish."""
import html
import logging
from functools import partial

from aiogram import Bot, F, Router
from aiogram.dispatcher.event.bases import SkipHandler
from aiogram.filters import Command, CommandObject
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from .. import keyboards as kb
from ..common import user_lang
from ..config import Config
from ..storage import UserPrefs
from ..tales import Tale, Tales
from ..texts import all_variants, t
from .quiz import menu_texts

log = logging.getLogger(__name__)
router = Router(name="tales")
esc = partial(html.escape, quote=False)


class TaleSG(StatesGroup):
    naming = State()  # admin ovoz yubordi, endi ertak nomini tanlaydi


def _icon(x: Tale) -> str:
    return "🎧" if x.audio else "📖" if x.text() else "🔜"


def list_kb(tales: Tales, lang: str) -> InlineKeyboardMarkup:
    rows = [[InlineKeyboardButton(text=f"{_icon(x)} {x.emoji} {x.title(lang)}", callback_data=f"tl:{x.id}")]
            for x in tales.all()]
    return InlineKeyboardMarkup(inline_keyboard=rows)


async def show_tales(message: Message, lang: str, tales: Tales) -> None:
    if not tales.all():
        await message.answer(t("tales_empty", lang))
        return
    await message.answer(t("tales_intro", lang), parse_mode="HTML", reply_markup=list_kb(tales, lang))


@router.message(F.chat.type == "private", F.text.in_(all_variants("btn_tales")))
@router.message(F.chat.type == "private", Command("ertak"))
async def tales_menu(message: Message, prefs: UserPrefs, tales: Tales) -> None:
    await show_tales(message, user_lang(message.from_user, prefs), tales)


@router.callback_query(F.data == "tl:list")
async def tales_list(cb: CallbackQuery, prefs: UserPrefs, tales: Tales) -> None:
    await cb.answer()
    await show_tales(cb.message, user_lang(cb.from_user, prefs), tales)


@router.callback_query(F.data.startswith("tl:"))
async def tale_open(cb: CallbackQuery, prefs: UserPrefs, tales: Tales) -> None:
    lang = user_lang(cb.from_user, prefs)
    x = tales.get(cb.data[3:])
    if x is None:
        await cb.answer("🤷")
        return
    await cb.answer()
    parts = [f"{x.emoji} <b>{esc(x.title(lang))}</b>"]
    if x.about(lang):
        parts.append(f"<i>{esc(x.about(lang))}</i>")
    if x.text():
        parts.append(esc(x.text()))
    if x.question(lang):
        parts.append(t("tale_question", lang, q=esc(x.question(lang))))
    if not x.audio:
        parts.append(t("tale_soon", lang))
    caption = "\n\n".join(parts)
    kb = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=t("btn_tales_more", lang), callback_data="tl:list")]])
    if x.audio and len(caption) <= 1024:
        send = cb.message.answer_voice if x.audio.get("media") == "voice" else cb.message.answer_audio
        try:
            await send(x.audio["file_id"], caption=caption, parse_mode="HTML", reply_markup=kb)
            tales.played(x.id)
            return
        except Exception:
            log.exception("Ertak ovozini yuborib bo'lmadi: %s", x.id)
    await cb.message.answer(caption, parse_mode="HTML", reply_markup=kb)


# ---------- Admin guruhi: ovoz qo'shish, ro'yxat, o'chirish ----------

async def _is_admin(message: Message, config: Config, bot: Bot) -> bool:
    """Admin guruhining o'zi, ADMIN_IDS dagilar yoki admin guruhi a'zosi (botga shaxsiy yozganda)."""
    if config.admin_chat_id and message.chat.id == config.admin_chat_id:
        return True
    user = message.from_user
    if user is None:
        return False
    if user.id in config.admin_ids:
        return True
    if message.chat.type != "private" or not config.admin_chat_id:
        return False
    try:
        member = await bot.get_chat_member(config.admin_chat_id, user.id)
    except Exception:
        return False
    return getattr(member, "status", None) in ("creator", "administrator", "member")


def _media(message: Message) -> dict:
    m = message.voice or message.audio
    return {"file_id": m.file_id, "media": "voice" if message.voice else "audio", "duration": m.duration or 0}


async def _attach(message: Message, tales: Tales, name: str, media: dict, who: str, lang: str = "uz") -> None:
    tale, new = tales.attach(name, media["file_id"], media["media"], media["duration"], who)
    note = "yangi ertak sifatida qo'shildi" if new else "ovozi qo'shildi"
    # shaxsiy chatda asosiy menyuni qaytaramiz (eski tugmalar ekranda qolib ketmasin)
    markup = kb.main_menu(lang) if message.chat.type == "private" else None
    await message.answer(f"✅ «{esc(tale.title('uz'))}» {note}. Ota-onalar botdagi «🎧 Ertaklar» "
                         f"bo'limida tinglaydi.\nRo'yxat: /ertaklar", reply_markup=markup)


@router.message(F.audio | F.voice, F.caption.regexp(r"(?i)^\s*#ertak\b"))
async def admin_add(message: Message, bot: Bot, config: Config, tales: Tales) -> None:
    """Izohida "#ertak Nomi" bo'lgan audio (admin guruhida yoki botga shaxsiy)."""
    if not await _is_admin(message, config, bot):
        raise SkipHandler()
    name = message.caption.strip()[len("#ertak"):].strip(" :-—")
    if not name:
        await message.reply("✍️ Izohga ertak nomini ham yozing, masalan:\n<code>#ertak Zumrad va Qimmat</code>",
                            parse_mode="HTML")
        return
    await _attach(message, tales, name, _media(message), message.from_user.full_name if message.from_user else "")


@router.message(F.chat.type == "private", F.audio | F.voice)
async def admin_media(message: Message, state: FSMContext, bot: Bot, config: Config, tales: Tales) -> None:
    """Admin botga izohsiz ovozli xabar yubordi — qaysi ertak ekanini so'raymiz."""
    if not await _is_admin(message, config, bot):
        raise SkipHandler()
    await state.set_state(TaleSG.naming)
    await state.update_data(tale_media=_media(message))
    items = tales.all()
    rows = [[InlineKeyboardButton(text=f"{_icon(x)} {x.title('uz')}", callback_data=f"tla:{x.id}")
             for x in items[i:i + 2]] for i in range(0, len(items), 2)]
    await message.reply("🎧 Ovoz qabul qilindi! Bu qaysi ertak yoki she'r?\n"
                        "Ro'yxatdan tanlang yoki yangi nomini yozib yuboring.",
                        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))


@router.callback_query(F.data.startswith("tla:"))
async def admin_pick(cb: CallbackQuery, state: FSMContext, prefs: UserPrefs, tales: Tales) -> None:
    media = (await state.get_data()).get("tale_media")
    tale = tales.get(cb.data[4:])
    if not media or tale is None:
        await cb.answer("Ovozni qaytadan yuboring", show_alert=True)
        return
    await cb.answer()
    await state.clear()
    try:
        await cb.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    await _attach(cb.message, tales, tale.id, media, cb.from_user.full_name, user_lang(cb.from_user, prefs))


@router.message(TaleSG.naming, F.chat.type == "private", F.text, ~F.text.startswith("/"))
async def admin_name(message: Message, state: FSMContext, prefs: UserPrefs, tales: Tales) -> None:
    media = (await state.get_data()).get("tale_media")
    await state.clear()
    if not media or message.text in menu_texts():
        raise SkipHandler()
    await _attach(message, tales, message.text.strip()[:60], media, message.from_user.full_name,
                  user_lang(message.from_user, prefs))


@router.message(Command("ertaklar"))
async def admin_list(message: Message, bot: Bot, config: Config, tales: Tales) -> None:
    if not await _is_admin(message, config, bot):
        return
    lines = ["🎧 <b>Ertaklar</b> (🎧 ovozi bor · 🔜 ovoz kutilmoqda)"]
    for x in tales.all():
        plays = f" · {x.audio.get('plays', 0)} marta tinglandi" if x.audio else ""
        lines.append(f"{_icon(x)} {esc(x.title('uz'))}{plays}")
    lines.append("\nOvoz qo'shish: ovozli xabarni botning o'ziga (shaxsiy chatda) yuboring — bot qaysi ertak "
                 "ekanini so'raydi. Yoki audio faylni izohida <code>#ertak Nomi</code> bilan shu guruhga yuboring."
                 "\nO'chirish: <code>/ertak_ochir Nomi</code>")
    await message.reply("\n".join(lines), parse_mode="HTML")


@router.message(Command("ertak_ochir"))
async def admin_remove(message: Message, command: CommandObject, bot: Bot, config: Config,
                       tales: Tales) -> None:
    if not await _is_admin(message, config, bot):
        return
    removed = tales.remove(command.args or "")
    if removed is None:
        await message.reply("🤷 Bunday ovozli ertak topilmadi. Ro'yxat: /ertaklar")
        return
    await message.reply(f"🗑 «{esc(removed.title('uz'))}» ovozi o'chirildi.", parse_mode="HTML")
