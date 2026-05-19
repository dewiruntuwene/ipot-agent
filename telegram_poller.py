# telegram_poller.py
import os
import asyncio
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes
from ipot_relay import handle_message


async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle incoming Telegram messages"""
    # Ignore messages from bots or messages without text
    if not update.message or update.message.from_user.is_bot:
        return

    # Get the chat ID and message text
    chat_id = str(update.message.chat_id)
    text = update.message.text or ""

    if not text:
        return

    print(f"[telegram] message from {chat_id}: {text[:50]}...")

    try:
        # Handle the message through ipot_relay (synchronous)
        reply = handle_message("telegram", chat_id, text)

        # Send the reply back
        await update.message.reply_text(reply)
        print(f"[telegram] replied to {chat_id}")
    except Exception as e:
        print(f"[telegram] error handling message: {e}")
        await update.message.reply_text("Maaf, terjadi error. Coba lagi.")


def start():
    """Start the Telegram bot poller"""
    token = os.getenv("TELEGRAM_BOT_TOKEN")

    if not token:
        print("[telegram] TELEGRAM_BOT_TOKEN not set, skipping...")
        return

    print("[telegram] starting...")

    try:
        # Create the Application
        application = Application.builder().token(token).build()

        # Add message handler for all text messages
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))

        # Start the bot with polling
        application.run_polling(
            allowed_updates=Update.ALL_TYPES,
            drop_pending_updates=True
        )
    except KeyboardInterrupt:
        print("[telegram] stopped by user")
    except Exception as e:
        print(f"[telegram] error: {e}")
