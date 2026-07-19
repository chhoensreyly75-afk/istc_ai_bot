"""
Command handlers – /start, /help, /clear, /about
"""
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from config import Config

logger = logging.getLogger(__name__)
config = Config()


# ── /start ────────────────────────────────────────────────────────────────────
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    keyboard = [
        [
            InlineKeyboardButton("📖 Help", callback_data="help"),
            InlineKeyboardButton("🗑️ Clear Chat", callback_data="clear"),
        ],
        [InlineKeyboardButton("ℹ️ About", callback_data="about")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    welcome_text = (
        f"👋 Hello, *{user.first_name}*!\n\n"
        f"I'm *{config.BOT_NAME}* — your intelligent AI assistant.\n\n"
        "💬 Just send me any message and I'll reply!\n\n"
        "✨ *What I can help with:*\n"
        "• Answer questions & explain concepts\n"
        "• Help with coding & debugging\n"
        "• Write & proofread text\n"
        "• Analyze data & solve problems\n"
        "• Translate languages\n\n"
        "Type `/help` to see all commands."
    )

    await update.message.reply_text(
        welcome_text,
        parse_mode="Markdown",
        reply_markup=reply_markup,
    )
    logger.info(f"User {user.id} ({user.username}) started the bot")


# ── /help ─────────────────────────────────────────────────────────────────────
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    help_text = (
        "🤖 *ISTC AI Bot Commands*\n\n"
        "💬 *Chat*\n"
        "Just type any message to chat with the AI!\n\n"
        "📋 *Commands:*\n"
        "• `/start` — Welcome message\n"
        "• `/help` — Show this help menu\n"
        "• `/clear` — Clear conversation history\n"
        "• `/about` — About this bot\n\n"
        "💡 *Tips:*\n"
        "• The bot remembers your conversation context\n"
        "• Use `/clear` to start a fresh conversation\n"
        "• You can ask follow-up questions naturally"
    )
    await update.message.reply_text(help_text, parse_mode="Markdown")


# ── /clear ────────────────────────────────────────────────────────────────────
async def clear_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id

    # Clear AI session memory
    if "ai_service" in context.bot_data:
        context.bot_data["ai_service"].clear_history(user_id)

    await update.message.reply_text(
        "🗑️ *Conversation cleared!*\n\nFresh start — what would you like to talk about?",
        parse_mode="Markdown",
    )


# ── /about ────────────────────────────────────────────────────────────────────
async def about_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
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
    await update.message.reply_text(about_text, parse_mode="Markdown")
