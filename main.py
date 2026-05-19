# main.py
import os
import threading
from dotenv import load_dotenv
from slack_poller import start as start_slack
from telegram_poller import start as start_telegram

load_dotenv()

def check_config():
    """Check if required configuration is present"""
    missing = []

    if not os.getenv("ANTHROPIC_API_KEY"):
        missing.append("ANTHROPIC_API_KEY")
    if not os.getenv("IPOT_AGENT_ID"):
        missing.append("IPOT_AGENT_ID")
    if not os.getenv("IPOT_ENVIRONMENT_ID"):
        missing.append("IPOT_ENVIRONMENT_ID")

    if missing:
        print(f"[ipot] ERROR: Missing required environment variables: {', '.join(missing)}")
        print("[ipot] Please run 'python setup_agent.py' first and update your .env file")
        return False

    return True


if __name__ == "__main__":
    print("[ipot] IPOT Assistant - Intelligent Personal Operations Tool")
    print("[ipot] ================================================")

    # Check configuration
    if not check_config():
        exit(1)

    print("[ipot] Starting message pollers...")

    # Start Slack poller
    slack_thread = threading.Thread(target=start_slack, daemon=True, name="slack-poller")
    slack_thread.start()

    # Start Telegram poller
    telegram_thread = threading.Thread(target=start_telegram, daemon=True, name="telegram-poller")
    telegram_thread.start()

    print("[ipot] ✓ All pollers started")
    print("[ipot] Running. Press Ctrl+C to stop.")
    print("[ipot] ================================================")

    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        print("\n[ipot] Shutting down gracefully...")
        print("[ipot] Goodbye!")
