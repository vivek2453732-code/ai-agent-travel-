# services/chat-service/tools/restaurant_tool.py

from langchain_core.tools import tool
from utils.logger import setup_logger
from utils.auth import create_access_token
import httpx
import json
import os
from typing import Optional

logger = setup_logger(__name__)

PLACES_SERVICE_URL = os.getenv("PLACES_SERVICE_URL", "http://localhost:8002")


@tool
def restaurant_tool(
    latitude: float,
    longitude: float,
    radius: int = 2000,
    city: str = "",
    cuisine: Optional[str] = None,
) -> str:
    """
    Use this tool to find nearby restaurants or food places.
    Input: latitude, longitude, optional radius (meters), optional cuisine keyword (e.g. 'indian', 'pizza', 'chinese').
    Returns: JSON list of restaurants with name, address, cuisine types.
    Use this when the user asks for restaurants, food, dining, eating places, or specific cuisines.
    """
    try:
        params = {"latitude": latitude, "longitude": longitude, "radius": radius, "city": city}
        if cuisine:
            params["keyword"] = cuisine

        token = create_access_token("chat-service")
        with httpx.Client(timeout=10.0) as client:
            response = client.get(
                f"{PLACES_SERVICE_URL}/restaurants", 
                params=params,
                headers={"Authorization": f"Bearer {token}"}
            )
            response.raise_for_status()
            restaurants = response.json()

        return json.dumps({"restaurants": restaurants, "count": len(restaurants)})

    except httpx.HTTPStatusError as e:
        logger.error(f"restaurant_tool HTTP error: {e.response.status_code}")
        return json.dumps({"error": f"Places Service error: {e.response.status_code}", "tool": "restaurant_tool"})
    except Exception as e:
        logger.error(f"restaurant_tool error: {e}")
        return json.dumps({"error": str(e), "tool": "restaurant_tool"})
