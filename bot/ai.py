"""Ixtiyoriy AI yordamchi (Claude). ANTHROPIC_API_KEY bo'lmasa — o'chiq turadi.

AI faqat content.yaml'dagi ma'lumotlar asosida javob beradi. Javobni bilmasa,
savolni administratorga yuboradi ("[HANDOFF]").
"""
import logging
from collections import defaultdict, deque
from datetime import date

import anthropic

from .content import Content

log = logging.getLogger(__name__)
HANDOFF = "[HANDOFF]"

SYSTEM_PROMPT = """You are the friendly Telegram assistant of an Uzbek language and culture school for children in Berlin, Germany. Parents (and sometimes teachers looking for a job) write to you.

Answer ONLY using the school information below. Rules:
- Reply in the language the user wrote in (Uzbek Latin script, Russian or German). If unclear, use {lang_name}.
- Be warm, polite and short: 1–4 sentences, plain text for Telegram (no Markdown, no tables). Emojis are fine, sparingly.
- Prices and schedules marked [TAXMINIY]/[ПРИМЕРНО]/[VORLÄUFIG] are preliminary: say they are approximate and the administrator will confirm.
- Never invent facts (addresses, dates, teachers' names, discounts) that are not in the information.
- When it fits, invite the parent to tap the "📝 Farzandimni yozdirish" / "📝 Записать ребёнка" / "📝 Kind anmelden" button to register, or the "👩‍🏫" button to apply as a teacher.
- If the information does not answer the question, if the person wants to speak to a human, has a complaint, a payment/personal matter, or anything sensitive, reply with exactly {handoff} and nothing else.

School information (YAML):
<school_info>
{kb}
</school_info>"""

LANG_NAMES = {"uz": "Uzbek", "ru": "Russian", "de": "German"}


class AIHelper:
    def __init__(self, api_key: str, model: str, content: Content, daily_limit: int = 30):
        self.client = anthropic.AsyncAnthropic(api_key=api_key, max_retries=2, timeout=60)
        self.model = model
        self.content = content
        self.daily_limit = daily_limit
        self._history: dict[int, deque] = defaultdict(lambda: deque(maxlen=6))
        self._usage: dict[int, tuple[date, int]] = {}

    def over_limit(self, user_id: int) -> bool:
        today = date.today()
        day, n = self._usage.get(user_id, (today, 0))
        if day != today:
            n = 0
        if n >= self.daily_limit:
            return True
        self._usage[user_id] = (today, n + 1)
        return False

    async def answer(self, user_id: int, question: str, lang: str) -> str | None:
        """Javob matnini qaytaradi; odam javob berishi kerak bo'lsa None."""
        history = self._history[user_id]
        prompt = question
        if history:
            past = "\n".join(f"{who}: {text}" for who, text in history)
            prompt = f"Earlier in this chat:\n{past}\n\nNew message from the user:\n{question}"
        system = SYSTEM_PROMPT.format(
            lang_name=LANG_NAMES.get(lang, "Uzbek"), handoff=HANDOFF, kb=self.content.knowledge_base()
        )
        try:
            response = await self.client.beta.messages.create(
                model=self.model,
                max_tokens=4000,
                system=[{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}],
                messages=[{"role": "user", "content": prompt}],
                output_config={"effort": "low"},
                betas=["server-side-fallback-2026-07-01"],
                fallbacks="default",
            )
        except anthropic.APIError:
            log.exception("AI javob bera olmadi")
            return None
        if response.stop_reason == "refusal":
            return None
        text = "".join(b.text for b in response.content if b.type == "text").strip()
        if not text or HANDOFF in text:
            return None
        history.append(("User", question))
        history.append(("Assistant", text))
        return text
