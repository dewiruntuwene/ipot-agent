# ipot_relay.py
import os
import anthropic
from dotenv import load_dotenv
from session_map import get_session_id, set_session_id, touch

load_dotenv()

# Initialize Anthropic client
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
AGENT_ID = os.getenv("IPOT_AGENT_ID")
ENVIRONMENT_ID = os.getenv("IPOT_ENVIRONMENT_ID")

# Validate configuration
if not os.getenv("ANTHROPIC_API_KEY"):
    print("[relay] WARNING: ANTHROPIC_API_KEY not set")
if not AGENT_ID:
    print("[relay] WARNING: IPOT_AGENT_ID not set - run setup_agent.py first")
if not ENVIRONMENT_ID:
    print("[relay] WARNING: IPOT_ENVIRONMENT_ID not set - run setup_agent.py first")


def get_or_create_session(platform: str, channel_id: str) -> str:
    """Get existing session or create new one for platform:channel"""
    session_id = get_session_id(platform, channel_id)
    if session_id:
        touch(platform, channel_id)
        print(f"[session] reusing: {session_id} for {platform}:{channel_id}")
        return session_id

    try:
        session = client.beta.sessions.create(
            agent=AGENT_ID,
            environment_id=ENVIRONMENT_ID,
            title=f"IPOT {platform} {channel_id}",
        )
        set_session_id(platform, channel_id, session.id)
        print(f"[session] created: {session.id} for {platform}:{channel_id}")
        return session.id
    except Exception as e:
        print(f"[session] error creating session: {e}")
        raise


def handle_message(platform: str, channel_id: str, user_text: str) -> str:
    """
    Handle incoming message and get response from Claude Agent

    Args:
        platform: 'slack' or 'telegram'
        channel_id: Channel/chat identifier
        user_text: User's message text

    Returns:
        Agent's response text
    """
    if not user_text or not user_text.strip():
        return "Silakan kirim pesan dengan text."

    print(f"[relay] {platform}:{channel_id} -> {user_text[:50]}...")

    try:
        session_id = get_or_create_session(platform, channel_id)
        reply_parts = []

        with client.beta.sessions.events.stream(session_id) as stream:
            # Send user message to agent
            client.beta.sessions.events.send(
                session_id,
                events=[
                    {
                        "type": "user.message",
                        "content": [{"type": "text", "text": user_text}],
                    }
                ],
            )

            # Process agent response events
            for event in stream:
                if event.type == "agent.message":
                    for block in event.content:
                        if hasattr(block, "text"):
                            reply_parts.append(block.text)

                elif event.type == "agent.tool_use":
                    print(f"[tool] agent using: {event.name}")

                elif event.type == "session.status_idle":
                    break

        response = "".join(reply_parts).strip() or "Done."
        print(f"[relay] response: {response[:50]}...")
        return response

    except anthropic.APIError as e:
        print(f"[relay] API error: {e}")
        return "Maaf, terjadi error dengan API. Coba lagi sebentar."
    except Exception as e:
        print(f"[relay] unexpected error: {e}")
        return "Maaf, terjadi error. Coba lagi."
