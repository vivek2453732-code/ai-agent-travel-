# services/chat-service/tools/hotel_tool.py

from langchain_core.tools import tool
from utils.logger import setup_logger
from utils.auth import create_access_token
import httpx
import json
import os

logger = setup_logger(__name__)

PLACES_SERVICE_URL = os.getenv("PLACES_SERVICE_URL", "http://localhost:8002")


@tool
def hotel_tool(latitude: float, longitude: float, radius: int = 2000, city: str = "") -> str:
    """
    Use this tool to find nearby hotels or accommodations.
    Input: latitude and longitude of the location to search around, radius in meters (default 2000).
    Returns: JSON list of hotels with name, address, rating, and coordinates.
    Use this when the user asks for hotels, stays, accommodations, or places to sleep.
    """
    try:
        params = {"latitude": latitude, "longitude": longitude, "radius": radius, "city": city}

        token = create_access_token("chat-service")
        with httpx.Client(timeout=10.0) as client:
            response = client.get(
                f"{PLACES_SERVICE_URL}/hotels", 
                params=params,
                headers={"Authorization": f"Bearer {token}"}
            )
            response.raise_for_status()
            hotels = response.json()

        return json.dumps({"hotels": hotels, "count": len(hotels)})

    except httpx.HTTPStatusError as e:
        logger.error(f"hotel_tool HTTP error: {e.response.status_code}")
        return json.dumps({"error": f"Places Service error: {e.response.status_code}", "tool": "hotel_tool"})
    except Exception as e:
        logger.error(f"hotel_tool error: {e}")
        return json.dumps({"error": str(e), "tool": "hotel_tool"})
