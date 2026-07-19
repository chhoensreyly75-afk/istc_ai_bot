"""
Callback query handler – handles inline button presses.
"""
import logging
from telegram import Update
from telegram.ext import ContextTypes
from handlers.commands import help_command, about_command

logger = logging.getLogger(__name__)


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle inline keyboard button callbacks."""
    query = update.callback_query
    await query.answer()

    data = query.data

    if data == "help":
        help_text = (
            "🤖 *ISTC AI Bot Commands*\n\n"
            "💬 Just type any message to chat with the AI!\n\n"
            "📋 *Commands:*\n"
            "• `/start` — Welcome message\n"
            "• `/help` — Show this help\n"
            "• `/clear` — Clear conversation history\n"
            "• `/about` — About this bot\n\n"
            "💡 The bot remembers your conversation context!"
        )
        await query.edit_message_text(help_text, parse_mode="Markdown")

    elif data == "clear":
        user_id = update.effective_user.id
        if "ai_service" in context.bot_data:
            context.bot_data["ai_service"].clear_history(user_id)
        await query.edit_message_text(
            "🗑️ *Conversation cleared!*\n\nFresh start — send me a message!",
            parse_mode="Markdown",
        )

    elif data == "about":
        from config import Config
        config = Config()
        provider = config.AI_PROVIDER.upper()
        model = (
            config.GEMINI_MODEL
            if config.AI_PROVIDER == "gemini"
            else config.OPENAI_MODEL
        )
        about_text = (
            f"ℹ️ *About {config.BOT_NAME}*\n\n"
            f"🧠 *AI Engine:* {provider}\n"
            f"🔧 *Model:* `{model}`\n"
            f"🏗️ *Framework:* python-telegram-bot v20\n"
            f"☁️ *Hosted on:* Railway.app\n\n"
            "Built with ❤️ by ISTC"
        )
        await query.edit_message_text(about_text, parse_mode="Markdown")
