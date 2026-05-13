# services/weather-service/models/response_models.py

from pydantic import BaseModel


class WeatherData(BaseModel):
    city: str
    temperature: float
    feels_like: float
    description: str
    humidity: int
    wind_speed: float
    icon: str
