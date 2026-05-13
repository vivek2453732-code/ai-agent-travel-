# services/places-service/api/routes/restaurants.py

from fastapi import APIRouter, HTTPException, Query, Depends
from services.amazon_places_service import AmazonPlacesService
from models.response_models import RestaurantData
from utils.auth import verify_token
from typing import List, Optional

router = APIRouter()


@router.get("/restaurants", response_model=List[RestaurantData])
async def get_restaurants(
    city: str = Query(...),
    latitude: float = Query(...),
    longitude: float = Query(...),
    radius: int = Query(2000),
    keyword: Optional[str] = Query(None, description="e.g. 'indian', 'chinese'"),
    token: str = Depends(verify_token),
):
    """Searches for restaurants using Amazon Location Service."""
    try:
        service = AmazonPlacesService()
        return await service.search_restaurants(
            lat=latitude, lon=longitude, radius=radius, city=city, keyword=keyword
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))
