# services/chat-service/tools/weather_tool.py

from langchain_core.tools import tool
from utils.logger import setup_logger
from utils.auth import create_access_token
import httpx
import json
import os
from typing import Optional

logger = setup_logger(__name__)

WEATHER_SERVICE_URL = os.getenv("WEATHER_SERVICE_URL", "http://localhost:8001")


@tool
def weather_tool(city: str, latitude: Optional[float] = None, longitude: Optional[float] = None) -> str:
    """
    Use this tool to get current weather for a city.
    Input: city name (required), latitude and longitude (optional but preferred).
    Returns: JSON string with temperature, description, humidity, wind speed.
    Use this when the user asks about weather, temperature, climate, or what to wear.
    """
    try:
        params = {"city": city}
        if latitude is not None:
            params["latitude"] = latitude
        if longitude is not None:
            params["longitude"] = longitude

        token = create_access_token("chat-service")
        with httpx.Client(timeout=10.0) as client:
            response = client.get(
                f"{WEATHER_SERVICE_URL}/weather", 
                params=params,
                headers={"Authorization": f"Bearer {token}"}
            )
            response.raise_for_status()
            data = response.json()

        return json.dumps(data)

    except httpx.HTTPStatusError as e:
        logger.error(f"weather_tool HTTP error: {e.response.status_code}")
        return json.dumps({"error": f"Weather Service error: {e.response.status_code}", "tool": "weather_tool"})
    except Exception as e:
        logger.error(f"weather_tool error: {e}")
        return json.dumps({"error": str(e), "tool": "weather_tool"})
