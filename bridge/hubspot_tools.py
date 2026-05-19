# bridge/hubspot_tools.py
import os
from typing import Dict, Any
from hubspot import HubSpot
from hubspot.crm.contacts import SimplePublicObjectInputForCreate


# Initialize HubSpot client
def get_hubspot_client():
    """Get HubSpot client instance"""
    access_token = os.getenv("HUBSPOT_ACCESS_TOKEN")
    if not access_token:
        raise ValueError("HUBSPOT_ACCESS_TOKEN not set in environment")
    return HubSpot(access_token=access_token)


async def create_lead_handler(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Create a new lead/contact in HubSpot CRM

    Args:
        data: Dictionary with 'name', 'email' (optional), 'notes' (optional)

    Returns:
        Dict containing status and contact information
    """
    try:
        client = get_hubspot_client()

        # Prepare contact properties
        properties = {
            "firstname": data.get("name", "").split()[0] if data.get("name") else "",
            "lastname": " ".join(data.get("name", "").split()[1:]) if data.get("name") and len(data.get("name", "").split()) > 1 else "",
        }

        # Add email if provided
        if data.get("email"):
            properties["email"] = data["email"]

        # Add notes if provided
        if data.get("notes"):
            properties["notes"] = data["notes"]

        # Create the contact
        contact_input = SimplePublicObjectInputForCreate(properties=properties)
        contact = client.crm.contacts.basic_api.create(
            simple_public_object_input_for_create=contact_input
        )

        return {
            "status": "success",
            "contact_id": contact.id,
            "name": data.get("name"),
            "email": data.get("email", "N/A"),
            "message": f"Lead created successfully in HubSpot with ID: {contact.id}"
        }

    except Exception as e:
        return {
            "status": "error",
            "message": f"Error creating lead in HubSpot: {str(e)}"
        }
