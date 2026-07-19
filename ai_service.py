"""
AI Service – wraps Gemini and OpenAI with conversation memory.
"""
import logging
from typing import Optional
import google.generativeai as genai
from openai import AsyncOpenAI
from config import Config

logger = logging.getLogger(__name__)


class AIService:
    """Unified AI service supporting Gemini and OpenAI."""

    def __init__(self, config: Config):
        self.config = config
        self._sessions: dict[int, list[dict]] = {}  # user_id → history

        if config.AI_PROVIDER == "gemini":
            genai.configure(api_key=config.GEMINI_API_KEY)
            self._gemini_model = genai.GenerativeModel(
                model_name=config.GEMINI_MODEL,
                system_instruction=config.SYSTEM_PROMPT,
            )
            logger.info(f"✅ Gemini AI ready  ({config.GEMINI_MODEL})")

        elif config.AI_PROVIDER == "openai":
            self._openai_client = AsyncOpenAI(api_key=config.OPENAI_API_KEY)
            logger.info(f"✅ OpenAI ready ({config.OPENAI_MODEL})")

    # ── Public API ─────────────────────────────────────────────────────────────

    async def chat(self, user_id: int, message: str) -> str:
        """Send a message and return the AI reply."""
        try:
            if self.config.AI_PROVIDER == "gemini":
                return await self._gemini_chat(user_id, message)
            else:
                return await self._openai_chat(user_id, message)
        except Exception as e:
            logger.error(f"AI error for user {user_id}: {e}", exc_info=True)
            return (
                "⚠️ Sorry, I encountered an error processing your request.\n"
                "Please try again in a moment."
            )

    def clear_history(self, user_id: int) -> None:
        """Clear conversation history for a user."""
        self._sessions.pop(user_id, None)

    def get_history_length(self, user_id: int) -> int:
        return len(self._sessions.get(user_id, []))

    # ── Gemini ─────────────────────────────────────────────────────────────────

    async def _gemini_chat(self, user_id: int, message: str) -> str:
        history = self._sessions.get(user_id, [])

        # Convert to Gemini format
        gemini_history = [
            {"role": turn["role"], "parts": [turn["content"]]}
            for turn in history
        ]

        chat = self._gemini_model.start_chat(history=gemini_history)
        response = await chat.send_message_async(message)
        reply = response.text

        # Update history
        self._update_history(user_id, message, reply)
        return reply

    # ── OpenAI ─────────────────────────────────────────────────────────────────

    async def _openai_chat(self, user_id: int, message: str) -> str:
        history = self._sessions.get(user_id, [])

        messages = [{"role": "system", "content": self.config.SYSTEM_PROMPT}]
        for turn in history:
            messages.append({"role": turn["role"], "content": turn["content"]})
        messages.append({"role": "user", "content": message})

        response = await self._openai_client.chat.completions.create(
            model=self.config.OPENAI_MODEL,
            messages=messages,
            temperature=0.7,
        )
        reply = response.choices[0].message.content

        self._update_history(user_id, message, reply)
        return reply

    # ── Helpers ────────────────────────────────────────────────────────────────

    def _update_history(self, user_id: int, user_msg: str, assistant_msg: str):
        if user_id not in self._sessions:
            self._sessions[user_id] = []

        self._sessions[user_id].append({"role": "user", "content": user_msg})
        self._sessions[user_id].append({"role": "model", "content": assistant_msg})

        # Trim to max history (pairs)
        max_turns = self.config.MAX_HISTORY * 2
        if len(self._sessions[user_id]) > max_turns:
            self._sessions[user_id] = self._sessions[user_id][-max_turns:]
