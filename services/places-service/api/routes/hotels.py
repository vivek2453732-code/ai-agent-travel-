# services/places-service/api/routes/hotels.py

from fastapi import APIRouter, HTTPException, Query, Depends
from services.amazon_places_service import AmazonPlacesService
from models.response_models import HotelData
from utils.auth import verify_token
from typing import List

router = APIRouter()


@router.get("/hotels", response_model=List[HotelData])
async def get_hotels(
    city: str = Query(...),
    latitude: float = Query(...),
    longitude: float = Query(...),
    radius: int = Query(2000),
    token: str = Depends(verify_token),
):
    """Searches for hotels near the given coordinates using Amazon Location Service."""
    try:
        service = AmazonPlacesService()
        return await service.search_hotels(lat=latitude, lon=longitude, radius=radius, city=city)
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))
