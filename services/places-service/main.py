# services/places-service/main.py

from fastapi import FastAPI
from dotenv import load_dotenv
from api.routes.hotels import router as hotels_router
from api.routes.restaurants import router as restaurants_router

load_dotenv()

app = FastAPI(
    title="Places Service",
    description="Standalone microservice for Amazon Location Service (Places)",
    version="1.0.0",
)

app.include_router(hotels_router, tags=["Hotels"])
app.include_router(restaurants_router, tags=["Restaurants"])


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "places-service"}
