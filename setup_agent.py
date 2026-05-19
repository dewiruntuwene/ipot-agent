import os
import anthropic
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
BRIDGE_URL = os.getenv("BRIDGE_PUBLIC_URL")

BRIDGE_TOOLS = [
    {
        "name": "create_lead",
        "description": "Create a new lead in HubSpot CRM. Use when user mentions a new contact or prospect.",
        "input_schema": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Full name"},
                "email": {"type": "string", "description": "Email address"},
                "notes": {"type": "string", "description": "Context or notes"},
            },
            "required": ["name"],
        },
    },
    {
        "name": "tasks_today",
        "description": "Get today's tasks and agenda from Notion.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "daily_report",
        "description": "Generate and send the daily HubSpot + Notion report.",
        "input_schema": {
            "type": "object",
            "properties": {
                "send_to": {"type": "string", "enum": ["slack", "telegram", "both"]}
            },
            "required": ["send_to"],
        },
    },
    {
        "name": "send_update",
        "description": "Send a message to Slack or Telegram.",
        "input_schema": {
            "type": "object",
            "properties": {
                "platform": {"type": "string", "enum": ["slack", "telegram"]},
                "channel": {"type": "string"},
                "message": {"type": "string"},
            },
            "required": ["platform", "channel", "message"],
        },
    },
]


def setup():
    print("Creating agent...")
    agent = client.beta.agents.create(
        name="IPOT Assistant",
        model={"id": "claude-opus-4-5"},
        system=f"""You are IPOT, an intelligent assistant for sales and operations.
You have access to a local bridge via HTTP. Use the bash tool to call it.

Bridge URL: {BRIDGE_URL}

Available endpoints:
- Create lead:     curl -X POST {BRIDGE_URL}/tools/ipot/create_lead -H 'Content-Type: application/json' -d '{{"name":"...", "email":"...", "notes":"..."}}'
- Tasks today:     curl -X POST {BRIDGE_URL}/tools/ipot/tasks_today -H 'Content-Type: application/json' -d '{{}}'
- Daily report:    curl -X POST {BRIDGE_URL}/tools/ipot/daily_report -H 'Content-Type: application/json' -d '{{"send_to":"slack"}}'
- Send update:     curl -X POST {BRIDGE_URL}/tools/ipot/send_update -H 'Content-Type: application/json' -d '{{"platform":"slack","channel":"...","message":"..."}}'

Always respond in the same language the user writes in.
Take action directly without asking for confirmation unless critical data is missing.""",
        tools=[
            {"type": "agent_toolset_20260401"}  # ← hanya ini, tidak ada custom tools
        ],
    )
    print(f"Agent created: {agent.id}")

    print("Creating environment...")
    environment = client.beta.environments.create(
        name="ipot-local-env",
        config={"type": "cloud", "networking": {"type": "unrestricted"}},
    )
    print(f"Environment created: {environment.id}")

    print("\n--- COPY THESE TO YOUR .env ---")
    print(f"IPOT_AGENT_ID={agent.id}")
    print(f"IPOT_ENVIRONMENT_ID={environment.id}")


if __name__ == "__main__":
    setup()
