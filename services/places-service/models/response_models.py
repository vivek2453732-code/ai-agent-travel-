# services/places-service/models/response_models.py

from pydantic import BaseModel
from typing import List, Optional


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
