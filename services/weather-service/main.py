# services/weather-service/main.py

from fastapi import FastAPI
from dotenv import load_dotenv
from api.routes.weather import router as weather_router

load_dotenv()

app = FastAPI(
    title="Weather Service",
    description="Standalone microservice for OpenWeather API",
    version="1.0.0",
)

app.include_router(weather_router, tags=["Weather"])


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "weather-service"}
