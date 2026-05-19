# session_map.py
import json
import time
import os

SESSION_FILE = "sessions.json"
TTL = 30 * 60


def _load():
    if os.path.exists(SESSION_FILE):
        with open(SESSION_FILE) as f:
            return json.load(f)
    return {}


def _save(data):
    with open(SESSION_FILE, "w") as f:
        json.dump(data, f)


def get_session_id(platform: str, channel_id: str):
    key = f"{platform}:{channel_id}"
    data = _load()
    entry = data.get(key)
    if not entry:
        return None
    if time.time() - entry["last_seen"] > TTL:
        return None
    return entry["session_id"]


def set_session_id(platform: str, channel_id: str, session_id: str):
    key = f"{platform}:{channel_id}"
    data = _load()
    data[key] = {"session_id": session_id, "last_seen": time.time()}
    _save(data)


def touch(platform: str, channel_id: str):
    key = f"{platform}:{channel_id}"
    data = _load()
    if key in data:
        data[key]["last_seen"] = time.time()
        _save(data)
