# Testing IPOT Without Agent Setup

This guide shows you how to test the bridge and message sending **without needing to set up the Claude Managed Agent**.

## Quick Test: Bridge Only

You can test the bridge API directly, bypassing the agent entirely.

### Prerequisites

- Python virtual environment activated
- Bridge dependencies installed
- Slack/Telegram tokens in `.env`

### Step 1: Start the Bridge

```bash
source venv/bin/activate
cd bridge
uvicorn main:app --reload --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

### Step 2: Test Health Endpoint

In another terminal:
```bash
curl http://localhost:8000/health
```

Expected response:
```json
{"status":"ok"}
```

## Testing Message Sending

### Option 1: Use the Test Script (Recommended)

Run the interactive test tool:

```bash
source venv/bin/activate
python test_bridge.py
```

The script will:
- ✓ Check if bridge is running
- ✓ Let you send test messages to Slack
- ✓ Let you send test messages to Telegram
- ✓ Help you find your Telegram chat ID

### Option 2: Manual curl Commands

#### Test Slack Message

```bash
curl -X POST http://localhost:8000/tools/ipot/send_update \
  -H 'Content-Type: application/json' \
  -d '{
    "platform": "slack",
    "channel": "#general",
    "message": "Hello from the bridge!"
  }'
```

**Expected response:**
```json
{
  "status": "success",
  "platform": "slack",
  "channel": "#general",
  "message_ts": "1234567890.123456",
  "message": "Update sent successfully to Slack"
}
```

#### Test Telegram Message

First, get your chat ID by sending a message to your bot, then:

```bash
curl https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates
```

Look for `"chat":{"id":123456789}` in the response.

Then send a test message:

```bash
curl -X POST http://localhost:8000/tools/ipot/send_update \
  -H 'Content-Type: application/json' \
  -d '{
    "platform": "telegram",
    "channel": "YOUR_CHAT_ID",
    "message": "Hello from the bridge!"
  }'
```

**Expected response:**
```json
{
  "status": "success",
  "platform": "telegram",
  "channel": "123456789",
  "message_id": 42,
  "message": "Update sent successfully to Telegram"
}
```

### Option 3: Python Script

Create a simple test file:

```python
import requests

response = requests.post(
    "http://localhost:8000/tools/ipot/send_update",
    json={
        "platform": "telegram",
        "channel": "YOUR_CHAT_ID",
        "message": "Test from Python!"
    }
)

print(response.json())
```

## Testing Other Endpoints

### Create Lead (HubSpot)

```bash
curl -X POST http://localhost:8000/tools/ipot/create_lead \
  -H 'Content-Type: application/json' \
  -d '{
    "name": "John Doe",
    "email": "john@example.com",
    "notes": "Test lead"
  }'
```

### Get Today's Tasks (Notion)

```bash
curl -X POST http://localhost:8000/tools/ipot/tasks_today \
  -H 'Content-Type: application/json' \
  -d '{}'
```

### Daily Report

```bash
curl -X POST http://localhost:8000/tools/ipot/daily_report \
  -H 'Content-Type: application/json' \
  -d '{
    "send_to": "slack"
  }'
```

## Architecture: Testing Without Agent

```
┌─────────────────────────────────────────────────────┐
│                  NORMAL FLOW                        │
│                                                     │
│  User → Telegram → Poller → Relay → AGENT → Bridge │
│                                        ↑            │
│                                   Requires          │
│                                   Agent Setup       │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│              DIRECT TESTING FLOW                    │
│                                                     │
│  curl/Python → Bridge API directly                  │
│                  ↑                                  │
│              No Agent Needed!                       │
└─────────────────────────────────────────────────────┘
```

When testing directly:
- ✓ No need for `IPOT_AGENT_ID` or `IPOT_ENVIRONMENT_ID`
- ✓ No need for `ANTHROPIC_API_KEY`
- ✓ Only need the specific service tokens (Slack/Telegram/HubSpot/Notion)
- ✓ Bridge runs locally, responds immediately

## Common Issues

### "Connection refused"

Bridge isn't running. Start it:
```bash
cd bridge && uvicorn main:app --reload
```

### "SLACK_BOT_TOKEN not set"

Add your Slack token to `.env`:
```bash
SLACK_BOT_TOKEN=xoxb-your-token-here
```

### "Channel not found" (Slack)

Make sure:
1. Bot is invited to the channel: `/invite @your-bot`
2. Channel name includes `#`: `#general` not `general`

### "Chat not found" (Telegram)

1. Start a chat with your bot first
2. Get your chat ID using the test script or:
   ```bash
   curl https://api.telegram.org/bot<TOKEN>/getUpdates
   ```

## Integration Testing vs Full System Testing

| What | Direct Bridge Testing | Full System with Agent |
|------|----------------------|------------------------|
| **Speed** | Instant | ~2-3 seconds per message |
| **Setup** | Just bridge + tokens | Requires agent setup |
| **Use Case** | API development, debugging | End-user experience |
| **Intelligence** | None (you specify exact params) | Natural language understanding |
| **Cost** | Free | Uses Anthropic API credits |

## Recommended Testing Workflow

1. **Development**: Test bridge directly
   ```bash
   python test_bridge.py
   ```

2. **Integration**: Test with curl scripts
   ```bash
   ./test_integration.sh
   ```

3. **End-to-End**: Set up agent and test via Telegram/Slack
   ```bash
   python main.py
   # Then message your bot naturally
   ```

## Quick Commands Reference

```bash
# Start bridge
cd bridge && uvicorn main:app --reload

# Test health
curl http://localhost:8000/health

# Interactive testing
python test_bridge.py

# Send Slack message
curl -X POST http://localhost:8000/tools/ipot/send_update \
  -H 'Content-Type: application/json' \
  -d '{"platform":"slack","channel":"#general","message":"Test"}'

# Get Telegram chat ID
curl https://api.telegram.org/bot<TOKEN>/getUpdates

# Send Telegram message
curl -X POST http://localhost:8000/tools/ipot/send_update \
  -H 'Content-Type: application/json' \
  -d '{"platform":"telegram","channel":"123456","message":"Test"}'
```

## Next Steps

Once you verify the bridge works:
1. Set up your Anthropic API key
2. Run `python setup_agent.py`
3. Start the full system with `python main.py`
4. Enjoy natural language interactions!

---

**Pro Tip**: Keep the bridge running during development and use `test_bridge.py` for quick iteration on API endpoints without needing the full agent setup.
