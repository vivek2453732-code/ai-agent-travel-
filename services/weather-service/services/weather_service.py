# services/weather-service/services/weather_service.py

import httpx
import os
from models.response_models import WeatherData
from utils.logger import setup_logger
from typing import Optional

logger = setup_logger(__name__)

BASE_URL = "https://api.openweathermap.org/data/2.5/weather"


class WeatherService:

    def __init__(self):
        self.api_key = os.getenv("OPENWEATHER_API_KEY")
        if not self.api_key:
            raise ValueError("OPENWEATHER_API_KEY not set.")

    async def get_weather(
        self,
        city: Optional[str] = None,
        lat: Optional[float] = None,
        lon: Optional[float] = None,
    ) -> WeatherData:
        params = {"appid": self.api_key, "units": "metric"}

        if lat is not None and lon is not None:
            params["lat"] = lat
            params["lon"] = lon
        elif city:
            params["q"] = city
        else:
            raise ValueError("Either city or lat/lon must be provided.")

        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(BASE_URL, params=params)
            response.raise_for_status()
            data = response.json()

        return WeatherData(
            city=data["name"],
            temperature=round(data["main"]["temp"], 1),
            feels_like=round(data["main"]["feels_like"], 1),
            description=data["weather"][0]["description"].capitalize(),
            humidity=data["main"]["humidity"],
            wind_speed=round(data["wind"]["speed"], 1),
            icon=data["weather"][0]["icon"],
        )
