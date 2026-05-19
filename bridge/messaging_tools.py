# bridge/messaging_tools.py
import os
from typing import Dict, Any
from slack_bolt import App


# Initialize Slack app lazily to avoid errors when token is not set
_slack_app = None

def get_slack_app():
    """Get or create Slack app instance"""
    global _slack_app
    if _slack_app is None:
        token = os.getenv("SLACK_BOT_TOKEN")
        if not token:
            raise ValueError("SLACK_BOT_TOKEN not set in environment")
        _slack_app = App(token=token)
    return _slack_app


async def send_update_handler(platform: str, channel: str, message: str) -> Dict[str, Any]:
    """
    Send an update message to the specified platform and channel.

    Args:
        platform: The messaging platform ('slack' or 'telegram')
        channel: The channel/chat ID to send the message to
        message: The message content to send

    Returns:
        Dict containing status and result information
    """
    try:
        if platform.lower() == "slack":
            # Send message to Slack
            slack_app = get_slack_app()
            result = slack_app.client.chat_postMessage(
                channel=channel,
                text=message
            )

            return {
                "status": "success",
                "platform": "slack",
                "channel": channel,
                "message_ts": result.get("ts"),
                "message": "Update sent successfully to Slack"
            }

        elif platform.lower() == "telegram":
            # Telegram support - requires telegram bot setup
            try:
                from telegram import Bot
                bot = Bot(token=os.getenv("TELEGRAM_BOT_TOKEN"))

                # Send message to Telegram
                result = await bot.send_message(
                    chat_id=channel,
                    text=message
                )

                return {
                    "status": "success",
                    "platform": "telegram",
                    "channel": channel,
                    "message_id": result.message_id,
                    "message": "Update sent successfully to Telegram"
                }
            except Exception as e:
                return {
                    "status": "error",
                    "platform": "telegram",
                    "message": f"Telegram error: {str(e)}"
                }

        else:
            return {
                "status": "error",
                "message": f"Unsupported platform: {platform}. Supported platforms are 'slack' and 'telegram'"
            }

    except Exception as e:
        return {
            "status": "error",
            "platform": platform,
            "message": f"Error sending update: {str(e)}"
        }
