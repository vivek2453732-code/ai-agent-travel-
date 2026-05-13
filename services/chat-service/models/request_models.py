# services/chat-service/models/request_models.py

from pydantic import BaseModel, Field
from typing import Optional


class ChatRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=500)
    city: str = Field(..., min_length=1, max_length=100)
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    session_id: Optional[str] = None

    model_config = {
        "json_schema_extra": {
            "example": {
                "query": "Find good restaurants near my hotel",
                "city": "Jaipur",
                "latitude": 26.9124,
                "longitude": 75.7873,
                "session_id": "user_abc_123"
            }
        }
    }
