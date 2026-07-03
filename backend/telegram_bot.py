"""
Telegram Bot for Super Vedic Astrology
Routes messages through the multi-agent system
"""

import os
import logging
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)
from backend.agents.llm_client import call_agent

logger = logging.getLogger(__name__)

# Store user sessions for conversation continuity
user_sessions = {}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command"""
    welcome = (
        "🌟 *Welcome to Super Vedic Astrology!*\n\n"
        "I'm your AI-powered Vedic astrology guide with 6 specialized agents:\n\n"
        "• *Chart Analyst* — Reads planetary positions\n"
        "• *Dasha Expert* — Analyzes timing periods\n"
        "• *Yoga Interpreter* — Identifies planetary patterns\n"
        "• *Life Synthesizer* — Weaves your life story\n"
        "• *Devil's Advocate* — Challenges readings\n"
        "• *Final Arbiter* — Delivers your reading\n\n"
        "To get started, tell me your birth details:\n"
        "📅 Date of birth (DD/MM/YYYY)\n"
        "🕐 Time of birth (HH:MM)\n"
        "📍 Place of birth (City, Country)\n\n"
        "Or just ask me anything about Vedic astrology!"
    )
    await update.message.reply_text(welcome, parse_mode="Markdown")


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /help command"""
    help_text = (
        "🔮 *How to use Super Vedic Astro:*\n\n"
        "*Get a reading:*\n"
        "Share your birth details and I'll generate a personalized reading.\n\n"
        "*Ask questions:*\n"
        "• What is my moon sign?\n"
        "• When is my next dasha period?\n"
        "• What yogas are in my chart?\n"
        "• How compatible am I with [sign]?\n\n"
        "*Commands:*\n"
        "/start — Welcome message\n"
        "/help — This help\n"
        "/chart — Generate chart from saved details\n"
        "/clear — Clear conversation history"
    )
    await update.message.reply_text(help_text, parse_mode="Markdown")


async def clear(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Clear user session"""
    user_id = update.effective_user.id
    user_sessions.pop(user_id, None)
    await update.message.reply_text("✨ Conversation cleared. Start fresh!")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle all text messages through multi-agent system"""
    user_id = update.effective_user.id
    user_message = update.message.text

    # Show typing indicator
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")

    # Get or create session
    if user_id not in user_sessions:
        user_sessions[user_id] = {
            "messages": [],
            "birth_data": None,
        }

    session = user_sessions[user_id]
    session["messages"].append({"role": "user", "content": user_message})

    try:
        # Call the multi-agent system
        response = await call_agent(
            messages=session["messages"],
            agent_type="final_arbiter",
            user_context={
                "birth_data": session.get("birth_data"),
                "platform": "telegram",
            },
        )

        # Store assistant response
        session["messages"].append({"role": "assistant", "content": response})

        # Telegram has a 4096 character limit
        if len(response) > 4000:
            # Split into chunks
            chunks = [response[i:i+4000] for i in range(0, len(response), 4000)]
            for chunk in chunks:
                await update.message.reply_text(chunk, parse_mode="Markdown")
        else:
            await update.message.reply_text(response, parse_mode="Markdown")

    except Exception as e:
        logger.error(f"Error processing message: {e}")
        await update.message.reply_text(
            "⚠️ Sorry, I encountered an error. Please try again."
        )


def run_bot():
    """Start the Telegram bot"""
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        logger.error("TELEGRAM_BOT_TOKEN not set!")
        return

    # Create application
    app = Application.builder().token(token).build()

    # Add handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("clear", clear))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Start polling
    logger.info("🤖 Telegram bot starting...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    run_bot()
