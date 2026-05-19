# Claude Managed Agent - Role and Architecture

## What is a Claude Managed Agent?

A **Claude Managed Agent** is a stateful, cloud-hosted AI agent on Anthropic's infrastructure that:
- Has persistent identity and configuration
- Maintains conversation sessions with context
- Has access to tools (like bash) to take actions
- Runs autonomously on Anthropic's servers

Think of it as **"Claude in the cloud with superpowers"** - it's not just a stateless API call, it's a persistent agent that can reason, plan, and execute tasks.

## The Agent's Role in IPOT

```
┌─────────────────────────────────────────────────────────────────┐
│                    CLAUDE MANAGED AGENT                         │
│                    (Anthropic Cloud)                            │
│                                                                 │
│  ┌────────────────────────────────────────────────────────┐   │
│  │  Agent Configuration (setup_agent.py:58-77)             │   │
│  │  ─────────────────────────────────────────────────────  │   │
│  │  • Name: "IPOT Assistant"                              │   │
│  │  • Model: claude-opus-4-5                              │   │
│  │  • System Prompt: Instructions & bridge endpoints       │   │
│  │  • Tools: agent_toolset_20260401 (bash, editor, etc)   │   │
│  └────────────────────────────────────────────────────────┘   │
│                                                                 │
│  ┌────────────────────────────────────────────────────────┐   │
│  │  Agent Capabilities                                     │   │
│  │  ─────────────────────────────────────────────────────  │   │
│  │  ✓ Natural language understanding                       │   │
│  │  ✓ Reasoning & decision making                         │   │
│  │  ✓ Bash tool to execute curl commands                  │   │
│  │  ✓ Session memory (per channel)                        │   │
│  │  ✓ Multi-step task orchestration                       │   │
│  └────────────────────────────────────────────────────────┘   │
│                                                                 │
│  ┌────────────────────────────────────────────────────────┐   │
│  │  Environment (setup_agent.py:81-84)                    │   │
│  │  ─────────────────────────────────────────────────────  │   │
│  │  • Type: cloud                                          │   │
│  │  • Networking: unrestricted                            │   │
│  │  • Allows agent to make HTTP calls to your bridge      │   │
│  └────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

## How the Agent Works: Step-by-Step

### 1. **Agent Creation (setup_agent.py)**

When you run `python setup_agent.py`:

```python
agent = client.beta.agents.create(
    name="IPOT Assistant",
    model={"id": "claude-opus-4-5"},
    system="""You are IPOT, an intelligent assistant...
    Bridge URL: https://your-ngrok-url.app
    Available endpoints: ...
    """,
    tools=[{"type": "agent_toolset_20260401"}]
)
```

This creates:
- **Agent ID**: Permanent identifier (e.g., `agent-abc123xyz`)
- **Configuration**: Stored in Anthropic's cloud
- **Capabilities**: Has bash tool to call your bridge

### 2. **Session Management (ipot_relay.py:32-36)**

Each Slack/Telegram channel gets its own **session**:

```python
session = client.beta.sessions.create(
    agent=AGENT_ID,
    environment_id=ENVIRONMENT_ID,
    title=f"IPOT {platform} {channel_id}"
)
```

**Sessions provide:**
- ✓ Conversation context (30-min TTL)
- ✓ Isolated memory per channel
- ✓ Continuity in conversations

### 3. **Message Flow (ipot_relay.py:66-85)**

When a user sends a message:

```python
# 1. Send user message to agent's session
client.beta.sessions.events.send(
    session_id,
    events=[{
        "type": "user.message",
        "content": [{"type": "text", "text": user_text}]
    }]
)

# 2. Agent processes message (in Anthropic Cloud)
# - Understands intent
# - Decides what action to take
# - May use bash tool to call bridge

# 3. Stream agent's response back
for event in stream:
    if event.type == "agent.message":
        # Agent's text response
    elif event.type == "agent.tool_use":
        # Agent is using bash tool to call bridge
```

## Agent's Decision-Making Process

### Example: User says "Create a lead for John Doe at john@example.com"

```
┌─────────────────────────────────────────────────────────────┐
│ Step 1: User Message Arrives                                │
│ ───────────────────────────────────────────────────────     │
│ User → Telegram → telegram_poller.py → ipot_relay.py       │
│                                                             │
│ "Create a lead for John Doe at john@example.com"           │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ Step 2: Agent Receives & Reasons (Anthropic Cloud)          │
│ ───────────────────────────────────────────────────────     │
│ Agent thinks:                                               │
│ - User wants to create a lead                               │
│ - Name: "John Doe"                                          │
│ - Email: "john@example.com"                                 │
│ - I need to call the create_lead endpoint                   │
│ - I have bash tool, I can use curl                          │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ Step 3: Agent Uses Bash Tool                                │
│ ───────────────────────────────────────────────────────     │
│ Agent executes:                                             │
│                                                             │
│ curl -X POST https://your-bridge.ngrok.app/tools/ipot/create_lead \
│   -H 'Content-Type: application/json' \                    │
│   -d '{"name":"John Doe","email":"john@example.com"}'      │
│                                                             │
│ [Event: agent.tool_use, name: bash]                        │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ Step 4: Bridge Executes (Your Local Server)                │
│ ───────────────────────────────────────────────────────     │
│ bridge/main.py → hubspot_tools.py → HubSpot API            │
│                                                             │
│ Response: {"status": "success", "contact_id": "12345"}     │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ Step 5: Agent Responds to User                              │
│ ───────────────────────────────────────────────────────     │
│ Agent thinks:                                               │
│ - API call successful                                       │
│ - Contact created with ID 12345                             │
│ - Format friendly response                                  │
│                                                             │
│ Agent says: "✓ Created lead for John Doe with ID 12345"    │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ Step 6: User Receives Response                              │
│ ───────────────────────────────────────────────────────     │
│ ipot_relay.py → telegram_poller.py → Telegram → User       │
└─────────────────────────────────────────────────────────────┘
```

## Key Components

### 1. Agent ID & Environment ID

```python
# Created once by setup_agent.py
IPOT_AGENT_ID=agent-abc123xyz        # The agent's identity
IPOT_ENVIRONMENT_ID=env-def456uvw    # Where agent runs
```

**Agent ID**: Permanent configuration of the assistant
**Environment ID**: Runtime sandbox with network access

### 2. System Prompt (setup_agent.py:61-73)

The agent's "personality" and instructions:

```python
system=f"""You are IPOT, an intelligent assistant for sales and operations.
You have access to a local bridge via HTTP. Use the bash tool to call it.

Bridge URL: {BRIDGE_URL}

Available endpoints:
- Create lead: curl -X POST {BRIDGE_URL}/tools/ipot/create_lead ...
- Tasks today: curl -X POST {BRIDGE_URL}/tools/ipot/tasks_today ...
- Daily report: curl -X POST {BRIDGE_URL}/tools/ipot/daily_report ...
- Send update: curl -X POST {BRIDGE_URL}/tools/ipot/send_update ...

Always respond in the same language the user writes in.
Take action directly without asking for confirmation unless critical data is missing."""
```

This tells the agent:
- **Who it is**: IPOT assistant
- **What it can do**: Call bridge endpoints via bash
- **How to do it**: Exact curl commands
- **Behavior**: Proactive, multilingual

### 3. Agent Toolset (setup_agent.py:74-76)

```python
tools=[{"type": "agent_toolset_20260401"}]
```

Gives agent access to:
- **bash**: Execute shell commands (used for curl)
- **editor**: Edit files (if needed)
- **file operations**: Read/write files

In IPOT, the agent primarily uses **bash** to make HTTP calls.

### 4. Session Context (ipot_relay.py + session_map.py)

```python
# Each Slack/Telegram channel = 1 session
session_key = f"{platform}:{channel_id}"  # e.g., "telegram:123456789"

# Session stores:
{
  "session_id": "session-xyz...",
  "last_seen": 1234567890,
  "platform": "telegram",
  "channel": "123456789"
}

# TTL: 30 minutes of inactivity
```

This allows the agent to:
- Remember previous messages in the conversation
- Maintain context across multiple interactions
- Separate conversations by channel

## Why This Architecture?

### Security 🔒
- API credentials stay on your local bridge
- Agent only makes HTTP calls, never sees secrets
- Bridge validates all requests

### Intelligence 🧠
- Claude Opus 4.5 provides reasoning
- Agent understands natural language
- Can orchestrate multi-step workflows

### Scalability 📈
- Agent runs on Anthropic's infrastructure
- No compute costs on your side
- Handles multiple channels simultaneously

### Flexibility 🔧
- Easy to add new endpoints
- Update system prompt without code changes
- Agent learns from prompt, not hardcoded logic

## Agent vs Traditional Bot

| Feature | Traditional Bot | Claude Managed Agent |
|---------|----------------|---------------------|
| **Intelligence** | Keyword matching | Natural language understanding |
| **Reasoning** | If-then rules | Multi-step reasoning |
| **Memory** | Stateless | Session-based context |
| **Adaptability** | Hardcoded responses | Learns from system prompt |
| **Actions** | Direct API calls | Orchestrates via bash tool |
| **Maintenance** | Code changes | Prompt updates |

## Example: Complex Multi-Step Task

User: "Send me today's tasks, create a lead for any new contacts mentioned, and post a summary to #team"

**Traditional Bot**: Would need explicit code for this workflow

**Claude Managed Agent**:
1. Understands multi-step request
2. Calls `/tools/ipot/tasks_today`
3. Analyzes response for contact names
4. For each contact, calls `/tools/ipot/create_lead`
5. Generates summary
6. Calls `/tools/ipot/send_update` to post to #team
7. Responds to user with confirmation

All without hardcoded workflow logic!

## Code References

| Component | File | Lines |
|-----------|------|-------|
| Agent creation | `setup_agent.py` | 58-77 |
| Environment setup | `setup_agent.py` | 81-84 |
| Session creation | `ipot_relay.py` | 32-36 |
| Message handling | `ipot_relay.py` | 66-85 |
| Session storage | `session_map.py` | 10-45 |

## Summary

The **Claude Managed Agent** is the "brain" of IPOT:

```
User Input → Thin Relay → CLAUDE AGENT (Reasoning) → Bridge → Actions
                              ↑
                        "The Intelligence"
                        - Understands intent
                        - Makes decisions
                        - Orchestrates actions
                        - Maintains context
```

It's **not just an API endpoint** - it's a persistent, intelligent assistant that lives in Anthropic's cloud, understands natural language, reasons about tasks, and executes actions through your local bridge.

**Your local code** (pollers, relay, bridge) is just the "hands and feet" - the **agent is the intelligence** that decides what to do! 🧠
