# services/weather-service/api/routes/weather.py

from fastapi import APIRouter, HTTPException, Query, Depends
from services.weather_service import WeatherService
from models.response_models import WeatherData
from utils.auth import verify_token
from typing import Optional

router = APIRouter()


@router.get("/weather", response_model=WeatherData)
async def get_weather(
    city: str = Query(...),
    latitude: Optional[float] = Query(None),
    longitude: Optional[float] = Query(None),
    token: str = Depends(verify_token),
):
    """Returns current weather for the given city or coordinates."""
    try:
        service = WeatherService()
        return await service.get_weather(city=city, lat=latitude, lon=longitude)
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))
