# frontend/api/travel_api.py

import httpx
import os
from typing import Optional

CHAT_SERVICE_URL = os.getenv("CHAT_SERVICE_URL", "http://localhost:8000")


def send_chat(
    query: str,
    city: str,
    latitude: Optional[float] = None,
    longitude: Optional[float] = None,
    session_id: Optional[str] = None,
) -> dict:
    """
    Calls the Chat Service POST /api/chat endpoint.
    Returns the AgentResponse as a dict.
    Raises on HTTP or connection errors.
    """
    payload = {
        "query": query,
        "city": city,
        "latitude": latitude,
        "longitude": longitude,
        "session_id": session_id,
    }
    with httpx.Client(timeout=30.0) as client:
        response = client.post(f"{CHAT_SERVICE_URL}/api/chat", json=payload)
        response.raise_for_status()
        return response.json()
