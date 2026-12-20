"""Handlerlar uchun umumiy yordamchi funksiyalar."""
import html
import logging

from aiogram import Bot
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, User

from .storage import UserPrefs
from .texts import DEFAULT_LANG, LANGS

log = logging.getLogger(__name__)


class FormSG(StatesGroup):
    filling = State()
    consent = State()
    confirm = State()


class SupportSG(StatesGroup):
    waiting = State()


def user_lang(user: User | None, prefs: UserPrefs) -> str:
    if user is None:
        return DEFAULT_LANG
    saved = prefs.get_lang(user.id)
    if saved:
        return saved
    code = (user.language_code or "")[:2]
    return code if code in LANGS else DEFAULT_LANG


def user_tag(user: User) -> str:
    """Admin kartochkasi uchun foydalanuvchi havolasi (HTML)."""
    name = html.escape(user.full_name or "—")
    link = f'<a href="tg://user?id={user.id}">{name}</a>'
    if user.username:
        link += f" (@{html.escape(user.username)})"
    return link


def id_tag(user_id: int) -> str:
    return f"#ID{user_id}"


async def notify_admins(bot: Bot, admin_chat_id: int, text: str, **kwargs) -> Message | None:
    if not admin_chat_id:
        log.warning("ADMIN_CHAT_ID sozlanmagan — admin xabari yuborilmadi:\n%s", text)
        return None
    try:
        return await bot.send_message(admin_chat_id, text, parse_mode="HTML",
                                      disable_web_page_preview=True, **kwargs)
    except Exception:
        log.exception("Admin guruhiga xabar yuborib bo'lmadi")
        return None
