"""
Message handler – processes user text and queries the AI.
"""
import logging
from telegram import Update
from telegram.ext import ContextTypes
from telegram.constants import ChatAction
from services import AIService

logger = logging.getLogger(__name__)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle incoming text messages."""
    user = update.effective_user
    user_message = update.message.text

    logger.info(f"Message from {user.id} ({user.username}): {user_message[:80]}")

    # Show typing indicator
    await update.message.chat.send_action(ChatAction.TYPING)

    # Get or create AI service instance (stored in bot_data)
    ai_service: AIService = context.bot_data.get("ai_service")
    if ai_service is None:
        await update.message.reply_text(
            "⚠️ AI service is not initialized. Please contact the administrator."
        )
        return

    # Get AI response
    reply = await ai_service.chat(user_id=user.id, message=user_message)

    # Split long messages (Telegram limit: 4096 chars)
    if len(reply) <= 4096:
        await update.message.reply_text(reply, parse_mode="Markdown")
    else:
        for i in range(0, len(reply), 4096):
            chunk = reply[i : i + 4096]
            await update.message.reply_text(chunk, parse_mode="Markdown")
