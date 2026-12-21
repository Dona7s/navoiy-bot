"""Botni ishga tushirish:  python -m bot.main"""
import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand

from .ai import AIHelper
from .config import load_config
from .content import Content
from . import webapp
from .handlers import chat, form, menu, quiz, tales, trial, webapp_in
from .storage import Storage, UserPrefs
from .texts import t
from .tales import Tales
from .trial import Bookings

COMMANDS = {
    "uz": [("start", "Boshlash"), ("menu", "Menyu"), ("enroll", "Farzandni yozdirish"), ("test", "Daraja testi"), ("trial", "Bepul sinov darsi"), ("ertak", "Ertaklar"),
           ("teacher", "Pedagog bo'lish"), ("lang", "Tilni o'zgartirish"), ("privacy", "Maxfiylik")],
    "ru": [("start", "Начать"), ("menu", "Меню"), ("enroll", "Записать ребёнка"), ("test", "Тест на уровень"), ("trial", "Пробный урок"), ("ertak", "Сказки"),
           ("teacher", "Стать педагогом"), ("lang", "Сменить язык"), ("privacy", "Конфиденциальность")],
    "de": [("start", "Start"), ("menu", "Menü"), ("enroll", "Kind anmelden"), ("test", "Niveau-Test"), ("trial", "Probestunde"), ("ertak", "Märchen"),
           ("teacher", "Lehrkraft werden"), ("lang", "Sprache ändern"), ("privacy", "Datenschutz")],
}

_background: set = set()  # fon vazifalari (eslatmalar)


def build_dispatcher(config, content, storage, prefs, ai, bookings: Bookings | None = None) -> Dispatcher:
    # Bu obyektlar handler funksiyalariga nomi bo'yicha uzatiladi (config, content, db, prefs, ai, bookings)
    bookings = bookings or Bookings(config.data_dir)
    dp = Dispatcher(storage=MemoryStorage(), config=config, content=content, db=storage, prefs=prefs, ai=ai,
                    bookings=bookings, tales=Tales(config.data_dir, content.raw.get("ertaklar")))
    dp.include_router(webapp_in.router)  # mini ilova ma'lumoti — har qanday holatda birinchi
    dp.include_router(form.router)   # anketa birinchi: anketa paytidagi javoblar menyuga ketmasin
    dp.include_router(trial.router)
    dp.include_router(quiz.router)
    dp.include_router(tales.router)
    dp.include_router(menu.router)
    dp.include_router(chat.router)
    return dp


async def set_profile(bot: Bot) -> None:
    """Bot tavsifini 3 tilda o'rnatadi ("Start"dan oldin ko'rinadigan matn)."""
    for lang in ("uz", "ru", "de"):
        code = None if lang == "uz" else lang
        try:  # bot nomi (faqat o'zgargan bo'lsa — Telegram buni tez-tez o'zgartirishni cheklaydi)
            if (await bot.get_my_name(language_code=code)).name != t("bot_name", lang):
                await bot.set_my_name(t("bot_name", lang), language_code=code)
        except Exception:
            logging.exception("Bot nomini o'rnatib bo'lmadi (%s)", lang)
        try:
            await bot.set_my_description(t("bot_description", lang), language_code=code)
            await bot.set_my_short_description(t("bot_short", lang), language_code=code)
        except Exception:
            logging.exception("Bot tavsifini o'rnatib bo'lmadi (%s)", lang)


async def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    config = load_config()
    content = Content(config.content_path)
    storage = Storage(config.data_dir, config.google_sheet_id, config.google_credentials)
    prefs = UserPrefs(config.data_dir)
    ai = AIHelper(config.anthropic_api_key, config.ai_model, content, config.ai_daily_limit) if config.ai_enabled else None
    logging.info("AI: %s | Google Sheets: %s | Admin guruh: %s",
                 "yoqilgan" if ai else "o'chiq", "ha" if storage.sheets_ok else "yo'q",
                 config.admin_chat_id or "sozlanmagan")

    bot = Bot(config.bot_token)
    for lang, cmds in COMMANDS.items():
        await bot.set_my_commands([BotCommand(command=c, description=d) for c, d in cmds],
                                  language_code=None if lang == "uz" else lang)
    await set_profile(bot)
    bookings = Bookings(config.data_dir)
    dp = build_dispatcher(config, content, storage, prefs, ai, bookings)
    _background.add(asyncio.create_task(trial.reminder_loop(bot, bookings, content)))  # sinov darsi eslatmalari
    if content.raw.get("webapp_url"):
        # GitHub Pages yoqilgan: tugma darrov ko'rinadi; tekshiruv faqat jurnalga yozadi
        webapp.state.update(url=content.raw["webapp_url"], ok=True, mode=content.raw.get("webapp_mode", "form"))
        _background.add(asyncio.create_task(webapp.watch(content.raw["webapp_url"])))  # mini ilova
    await bot.delete_webhook(drop_pending_updates=False)
    await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())


if __name__ == "__main__":
    asyncio.run(main())
