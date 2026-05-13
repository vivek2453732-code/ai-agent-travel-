# services/places-service/services/amazon_places_service.py

import httpx
import os
from models.response_models import HotelData, RestaurantData
from utils.logger import setup_logger
from typing import List, Optional

logger = setup_logger(__name__)

# Amazon Location Service V2 Places API (API Key auth)
# Docs: https://docs.aws.amazon.com/location/latest/APIReference/API_Operations_Amazon_Location_Service_Places_V2.html


class AmazonPlacesService:
    """
    Wraps Amazon Location Service V1 Places API using API Key auth.
    No IAM credentials required — just the API key and Place Index from AWS Console.
    """

    def __init__(self):
        self.region = os.getenv("AWS_REGION", "us-east-1")
        self.api_key = os.getenv("AWS_API_KEY")
        self.place_index = os.getenv("AMAZON_PLACE_INDEX_NAME", "TravelAssistantPlaceIndex")
        
        if not self.api_key:
            raise ValueError("AWS_API_KEY not set in environment.")
            
        self.base_url = f"https://places.geo.{self.region}.amazonaws.com/places/v0/indexes/{self.place_index}"

    async def _search_nearby(
        self,
        lat: float,
        lon: float,
        max_results: int = 10,
        filter_categories: Optional[List[str]] = None,
    ) -> list:
        """Calls SearchPlaceIndexForPosition."""
        body = {
            "Position": [lon, lat],  # [lon, lat] order
            "MaxResults": max_results,
        }
        if filter_categories:
            body["FilterCategories"] = filter_categories

        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                f"{self.base_url}/search/position",
                params={"key": self.api_key},
                json=body,
            )
            response.raise_for_status()
            return response.json().get("Results", [])

    async def _search_by_text(
        self,
        text: str,
        lat: float,
        lon: float,
        max_results: int = 10,
        filter_categories: Optional[List[str]] = None,
    ) -> list:
        """Calls SearchPlaceIndexForText."""
        body = {
            "Text": text,
            "BiasPosition": [lon, lat],  # [lon, lat] order
            "MaxResults": max_results,
        }
        if filter_categories:
            body["FilterCategories"] = filter_categories

        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                f"{self.base_url}/search/text",
                params={"key": self.api_key},
                json=body,
            )
            response.raise_for_status()
            return response.json().get("Results", [])

    def _extract_name(self, result: dict) -> str:
        place = result.get("Place", {})
        return place.get("Label", "Unknown").split(",")[0].strip()

    def _extract_address(self, result: dict) -> str:
        return result.get("Place", {}).get("Label", "Address not available")

    def _extract_place_id(self, result: dict) -> str:
        return result.get("Place", {}).get("PlaceId", "")

    def _extract_coordinates(self, result: dict) -> tuple:
        """Returns (latitude, longitude). Amazon returns [lon, lat] — we flip."""
        geometry = result.get("Place", {}).get("Geometry", {})
        point = geometry.get("Point", [0, 0])
        return point[1], point[0]  # flip [lon, lat] → (lat, lon)

    async def search_hotels(
        self, lat: float, lon: float, radius: int = 2000, city: str = ""
    ) -> List[HotelData]:
        try:
            results = await self._search_by_text(
                text="Hotel", lat=lat, lon=lon, max_results=10
            )
            hotels = []
            for item in results:
                place_lat, place_lon = self._extract_coordinates(item)
                hotels.append(HotelData(
                    name=self._extract_name(item),
                    address=self._extract_address(item),
                    place_id=self._extract_place_id(item),
                    latitude=place_lat,
                    longitude=place_lon,
                ))
            return hotels
        except Exception as e:
            logger.error(f"search_hotels error: {e}")
            raise

    async def search_restaurants(
        self,
        lat: float,
        lon: float,
        radius: int = 2000,
        city: str = "",
        keyword: Optional[str] = None,
    ) -> List[RestaurantData]:
        try:
            query_text = f"{keyword} restaurant" if keyword else "Restaurant"
            if city:
                query_text += f" {city}"
                
            results = await self._search_by_text(
                text=query_text.strip(), lat=lat, lon=lon, max_results=10
            )

            restaurants = []
            for item in results:
                place_lat, place_lon = self._extract_coordinates(item)
                place = item.get("Place", {})
                categories = place.get("Categories", [])
                restaurants.append(RestaurantData(
                    name=self._extract_name(item),
                    address=self._extract_address(item),
                    place_id=self._extract_place_id(item),
                    latitude=place_lat,
                    longitude=place_lon,
                    cuisine_types=categories,
                ))
            return restaurants
        except Exception as e:
            logger.error(f"search_restaurants error: {e}")
            raise
