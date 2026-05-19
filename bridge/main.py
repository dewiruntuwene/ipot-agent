# bridge/main.py
from fastapi import FastAPI
from pydantic import BaseModel

# Use relative imports when running from bridge directory
try:
    from bridge.hubspot_tools import create_lead_handler
    from bridge.notion_tools import tasks_today_handler, daily_report_handler
    from bridge.messaging_tools import send_update_handler
except ModuleNotFoundError:
    # Fallback to relative imports
    from hubspot_tools import create_lead_handler
    from notion_tools import tasks_today_handler, daily_report_handler
    from messaging_tools import send_update_handler

app = FastAPI()


class LeadInput(BaseModel):
    name: str
    email: str = ""
    notes: str = ""


class SendUpdateInput(BaseModel):
    platform: str
    channel: str
    message: str


class ReportInput(BaseModel):
    send_to: str = "slack"


@app.post("/tools/ipot/create_lead")
async def create_lead(data: LeadInput):
    """Create a new lead in HubSpot CRM"""
    return await create_lead_handler(data.dict())


@app.post("/tools/ipot/tasks_today")
async def tasks_today():
    """Get today's tasks from Notion"""
    return await tasks_today_handler()


@app.post("/tools/ipot/daily_report")
async def daily_report(data: ReportInput):
    """Generate and send daily HubSpot + Notion report"""
    return await daily_report_handler(data.send_to)


@app.post("/tools/ipot/send_update")
async def send_update(data: SendUpdateInput):
    return await send_update_handler(data.platform, data.channel, data.message)


@app.get("/health")
async def health():
    return {"status": "ok"}
