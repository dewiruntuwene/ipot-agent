# IPOT - Intelligent Personal Operations Tool

A layered conversational AI system that enables users to interact with business tools through Slack or Telegram. IPOT uses Claude Managed Agents to provide intelligent assistance for sales, operations, and daily tasks.

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│          Layer 1: Messaging Platforms (Input)           │
│    Slack (slack_poller.py)    Telegram (telegram_poller.py)
└─────────────────────────┬───────────────────────────────┘
                          ▼
┌─────────────────────────────────────────────────────────┐
│         Layer 2: Thin Relay (Message Router)            │
│               ipot_relay.py + session_map.py            │
└─────────────────────────┬───────────────────────────────┘
                          ▼
┌─────────────────────────────────────────────────────────┐
│    Layer 3: Claude Managed Agent (Anthropic Cloud)      │
│         Reasoning, Decision-making, Orchestration       │
└─────────────────────────┬───────────────────────────────┘
                          ▼ (HTTP calls via bash)
┌─────────────────────────────────────────────────────────┐
│       Layer 4: Local FastAPI Bridge (Executor)          │
│                   bridge/main.py                        │
└─────────────────────────┬───────────────────────────────┘
                          ▼
┌─────────────────────────────────────────────────────────┐
│         Layer 5: Business Platforms (Actions)            │
│       HubSpot CRM • Notion • Slack API • Telegram       │
└─────────────────────────────────────────────────────────┘
```

## Features

- 💬 **Multi-platform support**: Slack and Telegram integration
- 🤖 **Claude Managed Agent**: Powered by Claude Opus 4.5
- 🔄 **Session management**: Maintains conversation context
- 🛠️ **Business tool integration**:
  - HubSpot CRM (create leads)
  - Notion (task management)
  - Messaging (send updates)
  - Daily reports

## Prerequisites

- Python 3.10+
- Anthropic API key
- Slack Bot Token & App Token (for Slack integration)
- Telegram Bot Token (for Telegram integration)
- HubSpot Access Token (optional)
- Notion API Key (optional)

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Copy the example environment file:

```bash
cp .env.example .env
```

Edit `.env` and add your credentials:

```env
# Anthropic
ANTHROPIC_API_KEY=sk-ant-your-key-here

# These will be filled after running setup_agent.py
IPOT_AGENT_ID=
IPOT_ENVIRONMENT_ID=

# Slack (get from https://api.slack.com/apps)
SLACK_BOT_TOKEN=xoxb-your-token
SLACK_APP_TOKEN=xapp-your-token

# Telegram (get from @BotFather)
TELEGRAM_BOT_TOKEN=your-telegram-token

# Optional: Bridge public URL (for ngrok/cloudflare)
BRIDGE_PUBLIC_URL=

# Optional: HubSpot
HUBSPOT_ACCESS_TOKEN=your-hubspot-token

# Optional: Notion
NOTION_API_KEY=your-notion-key
NOTION_TASKS_DATABASE_ID=your-database-id
```

### 3. Create Claude Agent

Run the setup script to create your Claude Managed Agent:

```bash
python setup_agent.py
```

This will output:

```
Creating agent...
Agent created: agent-abc123xyz...
Creating environment...
Environment created: env-def456uvw...

--- COPY THESE TO YOUR .env ---
IPOT_AGENT_ID=agent-abc123xyz...
IPOT_ENVIRONMENT_ID=env-def456uvw...
```

Copy these values to your `.env` file.

### 4. Start the Bridge Server

In a separate terminal, start the FastAPI bridge:

```bash
cd bridge
uvicorn main:app --reload --port 8000
```

The bridge will be available at `http://localhost:8000`

### 5. (Optional) Expose Bridge with ngrok

If your Claude agent needs to call the bridge over the internet:

```bash
ngrok http 8000
```

Copy the public URL to `BRIDGE_PUBLIC_URL` in your `.env` file.

### 6. Start the Message Pollers

In your main terminal, start the IPOT system:

```bash
python main.py
```

You should see:

```
[ipot] IPOT Assistant - Intelligent Personal Operations Tool
[ipot] ================================================
[ipot] Starting message pollers...
[slack] starting...
[telegram] starting...
[ipot] ✓ All pollers started
[ipot] Running. Press Ctrl+C to stop.
```

## Usage

### Slack

1. Invite your bot to a channel: `/invite @your-bot-name`
2. Send a message to test: `Hello!`
3. The bot will respond using Claude

### Telegram

1. Start a chat with your bot
2. Send a message: `Hello!`
3. The bot will respond using Claude

### Available Commands

The Claude agent can execute these commands:

- **Create Lead**: "Create a lead for John Doe at john@example.com"
- **Get Tasks**: "What are my tasks today?"
- **Send Update**: "Send a message to #team-channel saying 'Meeting at 3pm'"
- **Daily Report**: "Generate and send the daily report to Slack"

## Available Endpoints

The FastAPI bridge exposes these endpoints:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/tools/ipot/send_update` | POST | Send message to Slack/Telegram |
| `/tools/ipot/create_lead` | POST | Create lead in HubSpot |
| `/tools/ipot/tasks_today` | POST | Get today's tasks from Notion |
| `/tools/ipot/daily_report` | POST | Generate daily report |

### Example API Call

```bash
curl -X POST http://localhost:8000/tools/ipot/send_update \
  -H 'Content-Type: application/json' \
  -d '{
    "platform": "slack",
    "channel": "#general",
    "message": "Hello from IPOT!"
  }'
```

## Project Structure

```
managed_agents/
├── main.py                   # Main entry point, starts pollers
├── setup_agent.py            # Creates Claude agent and environment
├── ipot_relay.py            # Message relay to Anthropic Cloud
├── session_map.py           # Session management (30min TTL)
├── slack_poller.py          # Slack message listener
├── telegram_poller.py       # Telegram message listener
├── bridge/
│   ├── main.py              # FastAPI server
│   ├── messaging_tools.py   # Slack/Telegram handlers
│   ├── hubspot_tools.py     # HubSpot integration
│   └── notion_tools.py      # Notion integration
├── .env                     # Environment variables (gitignored)
├── .env.example             # Example environment file
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## Troubleshooting

### "IPOT_AGENT_ID not set" error

Run `python setup_agent.py` and copy the output to your `.env` file.

### Telegram bot not responding

1. Check that `TELEGRAM_BOT_TOKEN` is set correctly
2. Verify the token with `curl https://api.telegram.org/bot<TOKEN>/getMe`
3. Check logs for connection errors

### Slack bot not responding

1. Enable Socket Mode in your Slack app settings
2. Generate an App-Level Token with `connections:write` scope
3. Ensure both `SLACK_BOT_TOKEN` and `SLACK_APP_TOKEN` are set

### Bridge endpoints not working

1. Make sure the bridge server is running: `uvicorn bridge.main:app --reload`
2. Check the health endpoint: `curl http://localhost:8000/health`
3. If using ngrok, update `BRIDGE_PUBLIC_URL` in `.env`

## Development

### Adding New Tools

1. Create handler in `bridge/<tool_name>_tools.py`
2. Add endpoint in `bridge/main.py`
3. Update `setup_agent.py` system prompt with new endpoint
4. Restart both bridge and main.py

### Testing Individual Components

```bash
# Test bridge server
curl http://localhost:8000/health

# Test Slack connection
python -c "from slack_poller import app; print(app.client.auth_test())"

# Test Telegram connection
python -c "import os; from telegram import Bot; bot = Bot(os.getenv('TELEGRAM_BOT_TOKEN')); print(bot.get_me())"
```

## Security Notes

- Keep your `.env` file secure and never commit it to version control
- All API credentials should be treated as secrets
- The bridge runs locally to keep credentials secure
- Session data is stored locally in `sessions.json`

## License

MIT License

## Support

For issues and questions, please open an issue on GitHub.
