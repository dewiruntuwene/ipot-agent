#!/usr/bin/env python
"""
Test script for IPOT Bridge endpoints
Tests message sending without requiring the full agent setup
"""

import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

# Use port 8001 as port 8000 is often occupied
# Always use localhost for testing (public URL is for agent use only)
BRIDGE_URL = "http://localhost:8001"

def test_health():
    """Test if bridge is running"""
    print("Testing bridge health...")
    try:
        response = requests.get(f"{BRIDGE_URL}/health", timeout=3)
        if response.status_code == 200:
            # Handle both JSON and plain text responses
            try:
                result = response.json()
                print(f"✓ Bridge is healthy: {result}")
            except:
                result = response.text
                if "ok" in result.lower() or result.strip() == "OK":
                    print(f"✓ Bridge is healthy (non-JSON response: {result})")
                else:
                    print(f"✗ Unexpected response: {result}")
                    print("  This might not be the IPOT bridge.")
                    print("  Make sure to start: cd bridge && uvicorn main:app --reload")
                    return False
            return True
        else:
            print(f"✗ Bridge returned error: {response.status_code}")
            print(f"  Response: {response.text[:100]}")
            return False
    except requests.exceptions.ConnectionError:
        print(f"✗ Cannot connect to bridge at {BRIDGE_URL}")
        print(f"  Make sure bridge is running: cd bridge && uvicorn main:app --reload")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        print(f"  Make sure bridge is running: cd bridge && uvicorn main:app --reload")
        return False


def test_send_slack_message(channel="#general", message="Test message from Python script"):
    """Test sending a Slack message"""
    print(f"\nTesting Slack message to {channel}...")

    if not os.getenv("SLACK_BOT_TOKEN"):
        print("✗ SLACK_BOT_TOKEN not set in .env")
        return False

    try:
        response = requests.post(
            f"{BRIDGE_URL}/tools/ipot/send_update",
            json={
                "platform": "slack",
                "channel": channel,
                "message": message
            }
        )

        result = response.json()
        if result.get("status") == "success":
            print(f"✓ Slack message sent successfully")
            print(f"  Channel: {result.get('channel')}")
            print(f"  Message TS: {result.get('message_ts')}")
            return True
        else:
            print(f"✗ Failed to send Slack message: {result.get('message')}")
            return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


def test_send_telegram_message(chat_id=None, message="Test message from Python script"):
    """Test sending a Telegram message"""

    if not chat_id:
        chat_id = input("Enter your Telegram chat ID (or leave empty to skip): ").strip()
        if not chat_id:
            print("Skipping Telegram test (no chat ID provided)")
            return None

    print(f"\nTesting Telegram message to {chat_id}...")

    if not os.getenv("TELEGRAM_BOT_TOKEN"):
        print("✗ TELEGRAM_BOT_TOKEN not set in .env")
        return False

    try:
        response = requests.post(
            f"{BRIDGE_URL}/tools/ipot/send_update",
            json={
                "platform": "telegram",
                "channel": chat_id,
                "message": message
            }
        )

        result = response.json()
        if result.get("status") == "success":
            print(f"✓ Telegram message sent successfully")
            print(f"  Chat ID: {result.get('channel')}")
            print(f"  Message ID: {result.get('message_id')}")
            return True
        else:
            print(f"✗ Failed to send Telegram message: {result.get('message')}")
            return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


def get_telegram_chat_id():
    """Helper to get your Telegram chat ID"""
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        print("TELEGRAM_BOT_TOKEN not set")
        return None

    print("\nGetting recent Telegram updates to find your chat ID...")
    print("Send a message to your bot first, then run this.")

    try:
        response = requests.get(f"https://api.telegram.org/bot{token}/getUpdates")
        updates = response.json()

        if updates.get("ok") and updates.get("result"):
            print("\nRecent chats:")
            seen_chats = set()
            for update in updates["result"]:
                if "message" in update:
                    chat = update["message"]["chat"]
                    chat_id = chat["id"]
                    if chat_id not in seen_chats:
                        chat_name = chat.get("first_name", "") + " " + chat.get("last_name", "")
                        chat_username = chat.get("username", "")
                        print(f"  Chat ID: {chat_id}")
                        print(f"    Name: {chat_name.strip()}")
                        if chat_username:
                            print(f"    Username: @{chat_username}")
                        print()
                        seen_chats.add(chat_id)
            return list(seen_chats)[0] if seen_chats else None
        else:
            print("No recent messages found. Send a message to your bot first!")
            return None
    except Exception as e:
        print(f"Error: {e}")
        return None


def main():
    print("=" * 60)
    print("IPOT Bridge Testing Tool")
    print("=" * 60)
    print()
    print(f"Bridge URL: {BRIDGE_URL}")
    print()

    # Test health
    if not test_health():
        return

    print("\n" + "=" * 60)
    print("Testing Message Sending")
    print("=" * 60)

    # Interactive menu
    while True:
        print("\nWhat would you like to test?")
        print("1. Send Slack message")
        print("2. Send Telegram message")
        print("3. Get my Telegram chat ID")
        print("4. Test all endpoints")
        print("5. Exit")

        choice = input("\nEnter choice (1-5): ").strip()

        if choice == "1":
            channel = input("Enter Slack channel (default: #general): ").strip() or "#general"
            message = input("Enter message (default: Test message): ").strip() or "Test message"
            test_send_slack_message(channel, message)

        elif choice == "2":
            chat_id = input("Enter Telegram chat ID: ").strip()
            if chat_id:
                message = input("Enter message (default: Test message): ").strip() or "Test message"
                test_send_telegram_message(chat_id, message)

        elif choice == "3":
            get_telegram_chat_id()

        elif choice == "4":
            test_send_slack_message()
            chat_id = get_telegram_chat_id()
            if chat_id:
                test_send_telegram_message(str(chat_id))

        elif choice == "5":
            print("\nGoodbye!")
            break

        else:
            print("Invalid choice, please try again")


if __name__ == "__main__":
    main()
