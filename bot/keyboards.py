from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
    WebAppInfo,
)

from .content import Content
from .forms import Step
from .texts import t
from . import webapp


LANG_BUTTONS = (("uz", "🇺🇿 O'zbekcha"), ("ru", "🇷🇺 Русский"), ("de", "🇩🇪 Deutsch"))


def lang_kb(current: str | None = None) -> InlineKeyboardMarkup:
    """Til tugmalari; hozirgi til ✅ bilan belgilanadi."""
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=f"✅ {label}" if code == current else label, callback_data=f"lang:{code}")
        for code, label in LANG_BUTTONS]])


def main_menu(lang: str, level: str | None = None) -> ReplyKeyboardMarkup:
    b = lambda key: KeyboardButton(text=t(key, lang))  # noqa: E731
    enroll, teacher = b("btn_enroll"), b("btn_teacher")
    last = [b("btn_lang")]
    if webapp.enabled():
        # «Farzandimni yozdirish» va «Pedagog bo'lish» mini ilovadagi formani ochadi; chat-anketa — oxirgi qatorda
        enroll = KeyboardButton(text=t("btn_enroll", lang), web_app=WebAppInfo(url=webapp.url_for(lang, level)))
        teacher = KeyboardButton(text=t("btn_teacher", lang),
                                 web_app=WebAppInfo(url=webapp.url_for(lang, form="teacher")))
        last.append(b("btn_enroll_chat"))
    return ReplyKeyboardMarkup(
        keyboard=[
            [enroll],
            [b("btn_trial"), b("btn_quiz")],
            [b("btn_tales"), b("btn_channel")],
            [b("btn_courses"), b("btn_prices")],
            [b("btn_faq"), b("btn_about")],
            [teacher, b("btn_contact")],
            [b("btn_human")],
            last,
        ],
        resize_keyboard=True,
        input_field_placeholder="✍️",
    )


def faq_kb(content: Content, lang: str) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text=content.faq_question(i, lang)[:60], callback_data=f"faq:{i}")]
        for i in range(len(content.faq))
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def enroll_inline(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=t("btn_enroll", lang), callback_data="start:parent")
    ]])


def channel_inline(lang: str, url: str) -> InlineKeyboardMarkup | None:
    if not url.startswith("http"):
        return None
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=t("btn_channel", lang), url=url)]])


def step_kb(step: Step, lang: str) -> ReplyKeyboardMarkup:
    rows: list[list[KeyboardButton]] = []
    if step.kind == "phone":
        rows.append([KeyboardButton(text=t("btn_share_phone", lang), request_contact=True)])
    elif step.kind == "age":
        rows.append([KeyboardButton(text=str(a)) for a in range(6, 11)])
        rows.append([KeyboardButton(text=str(a)) for a in range(11, 16)])
    elif step.kind == "choice":
        labels = [labels.get(lang) or labels["uz"] for _, labels in step.options]
        for i in range(0, len(labels), 2):
            rows.append([KeyboardButton(text=x) for x in labels[i:i + 2]])
    bottom = [KeyboardButton(text=t("btn_cancel", lang))]
    if step.optional:
        bottom.insert(0, KeyboardButton(text=t("btn_skip", lang)))
    rows.append(bottom)
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True, one_time_keyboard=False)


def two_buttons(lang: str, first: str, second: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=t(first, lang)), KeyboardButton(text=t(second, lang))]],
        resize_keyboard=True,
    )


def add_child_inline(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=t("btn_add_child", lang), callback_data="addchild")
    ]])


def privacy_inline(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=t("btn_delete_data", lang), callback_data="privacy:delete")
    ]])
