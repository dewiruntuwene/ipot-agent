# slack_poller.py
import os
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from ipot_relay import handle_message

app = App(token=os.getenv("SLACK_BOT_TOKEN"))


@app.event("message")
def on_message(event, say):
    if event.get("subtype") or event.get("bot_id"):
        return
    reply = handle_message("slack", event["channel"], event.get("text", ""))
    say(reply)


def start():
    SocketModeHandler(app, os.getenv("SLACK_APP_TOKEN")).start()
