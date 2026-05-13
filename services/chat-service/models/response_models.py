# services/chat-service/models/response_models.py

from pydantic import BaseModel
from typing import List, Optional


class WeatherData(BaseModel):
    city: Optional[str] = None
    temperature: Optional[float] = None
    feels_like: Optional[float] = None
    description: Optional[str] = None
    humidity: Optional[int] = None
    wind_speed: Optional[float] = None
    icon: Optional[str] = None


class HotelData(BaseModel):
    name: str
    address: str
    rating: Optional[float] = None
    total_ratings: Optional[int] = None
    place_id: str
    latitude: float
    longitude: float
    open_now: Optional[bool] = None


class RestaurantData(BaseModel):
    name: str
    address: str
    rating: Optional[float] = None
    total_ratings: Optional[int] = None
    place_id: str
    latitude: float
    longitude: float
    cuisine_types: List[str] = []
    open_now: Optional[bool] = None
    price_level: Optional[int] = None


class AgentResponse(BaseModel):
    message: str
    intent: str
    tools_used: List[str]
    weather: Optional[WeatherData] = None
    hotels: Optional[List[HotelData]] = None
    restaurants: Optional[List[RestaurantData]] = None
    session_id: Optional[str] = None
    error: Optional[str] = None
