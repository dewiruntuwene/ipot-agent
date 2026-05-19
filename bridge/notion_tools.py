# bridge/notion_tools.py
import os
from typing import Dict, Any
from datetime import datetime, timezone
from notion_client import Client


# Initialize Notion client
def get_notion_client():
    """Get Notion client instance"""
    api_key = os.getenv("NOTION_API_KEY")
    if not api_key:
        raise ValueError("NOTION_API_KEY not set in environment")
    return Client(auth=api_key)


async def tasks_today_handler() -> Dict[str, Any]:
    """
    Get today's tasks from Notion

    Returns:
        Dict containing status and list of today's tasks
    """
    try:
        client = get_notion_client()

        # You'll need to configure your Notion database ID
        database_id = os.getenv("NOTION_TASKS_DATABASE_ID")
        if not database_id:
            return {
                "status": "error",
                "message": "NOTION_TASKS_DATABASE_ID not configured. Please set it in your .env file."
            }

        # Get today's date
        today = datetime.now(timezone.utc).date().isoformat()

        # Query the database for today's tasks
        response = client.databases.query(
            database_id=database_id,
            filter={
                "property": "Date",
                "date": {
                    "equals": today
                }
            }
        )

        # Extract task information
        tasks = []
        for page in response.get("results", []):
            properties = page.get("properties", {})

            # Extract task name (usually the title property)
            title_prop = properties.get("Name") or properties.get("Task") or properties.get("Title")
            if title_prop and title_prop.get("title"):
                task_name = "".join([t.get("plain_text", "") for t in title_prop["title"]])
            else:
                task_name = "Untitled"

            # Extract status if available
            status_prop = properties.get("Status")
            status = "Unknown"
            if status_prop:
                if status_prop.get("status"):
                    status = status_prop["status"].get("name", "Unknown")
                elif status_prop.get("select"):
                    status = status_prop["select"].get("name", "Unknown")

            tasks.append({
                "name": task_name,
                "status": status,
                "url": page.get("url")
            })

        return {
            "status": "success",
            "date": today,
            "count": len(tasks),
            "tasks": tasks,
            "message": f"Found {len(tasks)} task(s) for today"
        }

    except Exception as e:
        return {
            "status": "error",
            "message": f"Error fetching tasks from Notion: {str(e)}"
        }


async def daily_report_handler(send_to: str = "slack") -> Dict[str, Any]:
    """
    Generate daily report combining HubSpot and Notion data

    Args:
        send_to: Where to send the report ('slack', 'telegram', or 'both')

    Returns:
        Dict containing status and report information
    """
    try:
        # Get today's tasks
        tasks_result = await tasks_today_handler()

        # Create report summary
        report_lines = [
            "📊 Daily Report",
            f"Date: {datetime.now().strftime('%Y-%m-%d')}",
            "",
            "📋 Today's Tasks:",
        ]

        if tasks_result.get("status") == "success":
            tasks = tasks_result.get("tasks", [])
            if tasks:
                for task in tasks:
                    report_lines.append(f"  • {task['name']} - {task['status']}")
            else:
                report_lines.append("  No tasks scheduled for today")
        else:
            report_lines.append(f"  Error: {tasks_result.get('message')}")

        report_text = "\n".join(report_lines)

        return {
            "status": "success",
            "report": report_text,
            "send_to": send_to,
            "message": "Daily report generated successfully"
        }

    except Exception as e:
        return {
            "status": "error",
            "message": f"Error generating daily report: {str(e)}"
        }
