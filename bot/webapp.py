"""Mini ilova (Telegram Web App) — chiroyli anketa sahifasi (docs/index.html, GitHub Pages'da).

Bot sahifa ochiq-ochiqligini o'zi tekshiradi: sahifa ishlasa, menyudagi «Farzandimni yozdirish» tugmasi
mini ilovani ochadi; ishlamasa — oddiy chat-anketa (zaxira).
"""
import asyncio
import json
import logging
import re

from .forms import FORMS

log = logging.getLogger(__name__)
MARKER = 'name="navoiy-webapp"'
PHONE_RE = re.compile(r"^\+?[\d\s\-()/]{7,20}$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[a-zA-Z]{2,}$")

state = {"url": "", "ok": False, "mode": "full"}  # mode: full (bosh sahifa) | form (faqat anketa)


def enabled() -> bool:
    return state["ok"] and bool(state["url"])


def url_for(lang: str, level: str | None = None, form: str = "parent") -> str:
    url = f"{state['url'].rstrip('/')}/?lang={lang}"
    if form == "teacher":
        return url + "&view=form&form=teacher"
    if state.get("mode") == "form":
        url += "&view=form"
    return f"{url}&level={level}" if level else url


async def check(url: str) -> bool:
    if not url.startswith("https://"):
        return False
    import aiohttp

    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=15)) as s:
            async with s.get(url) as r:
                return r.status == 200 and MARKER in await r.text()
    except Exception:
        return False


async def watch(url: str, every: int = 300) -> None:
    """Sahifani har 5 daqiqada tekshirib, natijani jurnalga yozadi."""
    state["url"] = url
    last = None
    while True:
        ok = await check(url)
        if ok != last:  # tugma baribir ko'rinadi; bu faqat ogohlantirish
            log.log(logging.INFO if ok else logging.WARNING, "Mini ilova sahifasi (%s): %s", url,
                    "ishlayapti ✅" if ok else "ochilmadi — GitHub Pages yoqilganini tekshiring")
            last = ok
        await asyncio.sleep(every)


def parse(raw: str) -> tuple[dict | None, str, str]:
    """Mini ilovadan kelgan ma'lumotni tekshiradi. (answers, til, anketa) yoki (None, til, anketa) qaytaradi.
    Fayl savollari (CV) mini ilovada yo'q — ular keyin chatda so'raladi."""
    try:
        data = json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        return None, "uz", "parent"
    if not isinstance(data, dict):
        return None, "uz", "parent"
    lang = data.get("lang") if data.get("lang") in ("uz", "ru", "de") else "uz"
    form = data.get("form") if data.get("form") in FORMS else "parent"
    if data.get("form") not in FORMS or data.get("consent") is not True or not isinstance(data.get("answers"), dict):
        return None, lang, form
    raw_answers = data["answers"]
    answers: dict = {}
    for step in FORMS[form]:
        if step.kind == "file":
            continue
        a = raw_answers.get(step.key)
        if not isinstance(a, dict):
            if step.optional:
                continue
            return None, lang, form
        text = str(a.get("text") or "").strip()[:1000]
        opt = a.get("opt")
        if step.kind == "choice":
            labels = dict(step.options).get(opt) if opt else None
            if labels:
                # "Boshqa" tanlanib o'zi yozgan bo'lsa — o'sha matn
                answers[step.key] = {"text": text if (step.other and text) else labels["uz"], "opt": opt}
            elif step.other and text and not opt:
                answers[step.key] = {"text": text}
            elif not step.optional:
                return None, lang, form
        elif step.kind == "age":
            if not (text.isdigit() and 2 <= int(text) <= 20):
                return None, lang, form
            answers[step.key] = {"text": text}
        elif step.kind == "email":
            if text and EMAIL_RE.match(text):
                answers[step.key] = {"text": text}
            elif text or not step.optional:
                return None, lang, form
        elif step.kind == "phone":
            if not (PHONE_RE.match(text) and sum(c.isdigit() for c in text) >= 7):
                return None, lang, form
            answers[step.key] = {"text": text}
        elif text:
            answers[step.key] = {"text": text}
        elif not step.optional:
            return None, lang, form
    return answers, lang, form
