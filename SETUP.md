# IPOT Quick Setup Guide

Follow these steps to get IPOT up and running quickly.

## 1. Prerequisites Checklist

- [ ] Python 3.10+ installed
- [ ] Anthropic API key ([Get one here](https://console.anthropic.com/))
- [ ] Slack Bot Token (optional, for Slack integration)
- [ ] Telegram Bot Token (optional, for Telegram integration)

## 2. Installation Steps

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Configure Environment

```bash
# Copy example file
cp .env.example .env

# Edit the file and add your credentials
nano .env  # or use your preferred editor
```

**Minimum required in `.env`:**
```env
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

### Step 3: Create Claude Agent

```bash
python setup_agent.py
```

This will output something like:
```
Creating agent...
Agent created: agent-abc123xyz...
Creating environment...
Environment created: env-def456uvw...

--- COPY THESE TO YOUR .env ---
IPOT_AGENT_ID=agent-abc123xyz...
IPOT_ENVIRONMENT_ID=env-def456uvw...
```

**Copy these values to your `.env` file!**

### Step 4: Configure Messaging Platform

#### For Slack:

1. Go to https://api.slack.com/apps
2. Create a new app (from scratch)
3. Enable Socket Mode
4. Generate tokens:
   - Bot Token (starts with `xoxb-`)
   - App-Level Token (starts with `xapp-`) with `connections:write` scope
5. Add to your `.env`:
   ```env
   SLACK_BOT_TOKEN=xoxb-your-token
   SLACK_APP_TOKEN=xapp-your-token
   ```

#### For Telegram:

1. Message [@BotFather](https://t.me/BotFather) on Telegram
2. Send `/newbot` and follow instructions
3. Copy the token
4. Add to your `.env`:
   ```env
   TELEGRAM_BOT_TOKEN=your-telegram-token
   ```

### Step 5: Start IPOT

Use the convenient startup script:

```bash
./start.sh
```

Or start components manually:

**Terminal 1 - Bridge Server:**
```bash
cd bridge
uvicorn main:app --reload --port 8000
```

**Terminal 2 - Message Pollers:**
```bash
python main.py
```

## 3. Verify Installation

### Test Bridge Server

```bash
curl http://localhost:8000/health
```

Expected response: `{"status":"ok"}`

### Test Messaging

1. **Slack**: Invite bot to channel and send "Hello"
2. **Telegram**: Start chat with bot and send "Hello"

Bot should respond with Claude's reply!

## 4. Optional: Business Tool Integration

### HubSpot CRM

1. Get access token from HubSpot
2. Add to `.env`:
   ```env
   HUBSPOT_ACCESS_TOKEN=your-token
   ```

### Notion

1. Create integration at https://www.notion.so/my-integrations
2. Get API key
3. Create a database for tasks
4. Share database with integration
5. Add to `.env`:
   ```env
   NOTION_API_KEY=your-key
   NOTION_TASKS_DATABASE_ID=your-database-id
   ```

## 5. Testing Commands

Try these with your bot:

- "Hello, who are you?"
- "Create a lead for John Doe at john@example.com"
- "What are my tasks today?"
- "Send a message to #general saying 'Test message'"

## Common Issues

### Issue: "IPOT_AGENT_ID not set"
**Solution**: Run `python setup_agent.py` and copy output to `.env`

### Issue: Telegram bot not responding
**Solution**: Check `TELEGRAM_BOT_TOKEN` is correct, test with:
```bash
curl https://api.telegram.org/bot<TOKEN>/getMe
```

### Issue: Slack bot not responding
**Solution**:
1. Check Socket Mode is enabled
2. Both tokens are set correctly
3. Bot is invited to the channel

### Issue: Bridge endpoints fail
**Solution**: Make sure bridge server is running on port 8000

## Architecture Reminder

```
User (Slack/Telegram)
  → Poller (slack_poller.py / telegram_poller.py)
  → Relay (ipot_relay.py)
  → Claude Agent (Anthropic Cloud)
  → Bridge (FastAPI on localhost:8000)
  → Business Tools (HubSpot/Notion/etc)
```

## Next Steps

1. Read [README.md](README.md) for detailed documentation
2. Customize `setup_agent.py` system prompt for your needs
3. Add new tools in `bridge/` directory
4. Set up ngrok if you need public bridge access

## Support

- Check logs for error messages
- All pollers log with `[platform]` prefix
- Bridge logs available in uvicorn output

Good luck! 🚀
