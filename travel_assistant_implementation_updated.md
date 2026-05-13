# AI-Powered Travel Assistant — Updated Implementation Documentation

> **AI Provider:** Groq (LLaMA 3.3 70B)
> **Agent Framework:** LangGraph (Single Master Agent with State Graph)
> **Storage:** JSON Files
> **Stack:** Streamlit · FastAPI (Microservices) · LangGraph · Groq · Amazon Location Service (Places API) · OpenWeather API
> **Architecture:** Microservice Architecture

---

## TABLE OF CONTENTS

1. [Project Overview](#1-project-overview)
2. [Folder Structure](#2-folder-structure)
3. [Local Development Setup](#3-local-development-setup)
4. [Environment Variables](#4-environment-variables)
5. [Backend — Chat Service](#5-backend--chat-service)
6. [Backend — Weather Service](#6-backend--weather-service)
7. [Backend — Places Service](#7-backend--places-service)
8. [Hotel Tool](#8-hotel-tool)
9. [Restaurant Tool](#9-restaurant-tool)
10. [Master Agent — LangGraph](#10-master-agent--langgraph)
11. [LangGraph + Groq Integration](#11-langgraph--groq-integration)
12. [JSON Storage Layer](#12-json-storage-layer)
13. [Streamlit Frontend](#13-streamlit-frontend)
14. [Complete User Flow](#14-complete-user-flow)
15. [Error Handling Strategy](#15-error-handling-strategy)
16. [Security Practices](#16-security-practices)
17. [Docker Setup](#17-docker-setup)
18. [AWS EC2 Deployment](#18-aws-ec2-deployment)
19. [Testing Strategy](#19-testing-strategy)
20. [Logging Strategy](#20-logging-strategy)
21. [Clean Architecture Rules](#21-clean-architecture-rules)
22. [README.md Template](#22-readmemd-template)

---

## 1. PROJECT OVERVIEW

### What This Project Does

A full-stack AI travel assistant where a user lands in any city (e.g., Jaipur) and asks natural language questions like:

- "Find nearby restaurants"
- "Suggest hotels near the airport"
- "What's the weather like today?"
- "Find good restaurants near my hotel" ← requires multi-step reasoning

The system understands intent, chains tool calls intelligently using LangGraph, combines results, and displays them in a clean Streamlit chat UI.

### Why Microservice Architecture

The system is split into independent services, each deployable and scalable independently:

- **Chat Service** — hosts the LangGraph master agent; the orchestration brain
- **Weather Service** — wraps OpenWeather API; scales separately
- **Places Service** — wraps Amazon Location Service Places API; scales separately
- **Streamlit Frontend** — standalone UI service; no build step needed

Each service communicates via HTTP REST. This means:

- A failure in the Weather Service does not take down the Chat Service
- Each service can be independently deployed, containerized, and load-balanced
- New capabilities (e.g., a Flights Service) can be added without touching existing services
- Services can be tested in complete isolation

### Why Amazon Location Service (Places API)

Amazon Location Service provides a fully managed places/geocoding API that integrates natively with AWS:

- No external API key dependency beyond AWS credentials
- Native IAM-based auth — no key rotation complexity
- Lower latency when deployed on AWS EC2/ECS
- Supports nearby search, geocoding, and place details
- Free tier available; pricing is per request

### Architecture Diagram

```
User (Browser)
    │
    │  Streamlit (Port 8501)
    ▼
┌─────────────────────────────────────────────────────┐
│              Streamlit Frontend Service              │
│  (Port 8501)                                        │
│  - Chat UI with message history                     │
│  - Result cards for weather, hotels, restaurants    │
│  - HTTP calls to Chat Service only                  │
└────────────────────┬────────────────────────────────┘
                     │ POST /chat
                     ▼
┌─────────────────────────────────────────────────────┐
│              Chat Service  (Port 8000)               │
│  FastAPI + LangGraph Master Agent                   │
│  - Receives user query                              │
│  - Runs LangGraph agent loop                        │
│  - Tools call Weather Service & Places Service      │
└────────┬────────────────────────┬───────────────────┘
         │ GET /weather           │ GET /hotels, /restaurants
         ▼                        ▼
┌─────────────────┐   ┌──────────────────────────────┐
│ Weather Service │   │       Places Service          │
│  (Port 8001)    │   │       (Port 8002)             │
│  OpenWeather    │   │  Amazon Location Service      │
│  API wrapper    │   │  (Hotels + Restaurants)       │
└─────────────────┘   └──────────────────────────────┘
         │                        │
         ▼                        ▼
┌─────────────────────────────────────────────────────┐
│              JSON Storage Layer                      │
│  (search_history.json, favorites.json)              │
└─────────────────────────────────────────────────────┘
```

### LangGraph State Flow (Visual)

```
[START]
   │
   ▼
[agent_node]          ← LLM reads query + message history, decides action
   │
   ├─ "call_tool" ──► [tool_node]     ← calls weather_tool / hotel_tool / restaurant_tool
   │                      │               (each tool calls its dedicated microservice)
   │                      └──► [agent_node]   ← LLM reads tool result, decides next
   │
   └─ "end" ──► [END]    ← LLM has enough info, returns final answer
```

---

## 2. FOLDER STRUCTURE

```
travel-assistant/
│
├── services/
│   │
│   ├── chat-service/                      # Port 8000 — LangGraph Agent
│   │   ├── main.py                        # FastAPI app entry point
│   │   ├── requirements.txt
│   │   ├── .env
│   │   ├── .env.example
│   │   │
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   └── routes/
│   │   │       ├── __init__.py
│   │   │       └── chat.py                # POST /chat
│   │   │
│   │   ├── agents/
│   │   │   ├── __init__.py
│   │   │   └── master_agent.py            # LangGraph state graph
│   │   │
│   │   ├── tools/
│   │   │   ├── __init__.py
│   │   │   ├── weather_tool.py            # Calls Weather Service HTTP
│   │   │   ├── hotel_tool.py              # Calls Places Service HTTP
│   │   │   └── restaurant_tool.py         # Calls Places Service HTTP
│   │   │
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── request_models.py
│   │   │   └── response_models.py
│   │   │
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   └── storage_service.py         # JSON file operations
│   │   │
│   │   ├── storage/
│   │   │   ├── search_history.json
│   │   │   └── favorites.json
│   │   │
│   │   └── utils/
│   │       ├── __init__.py
│   │       └── logger.py
│   │
│   ├── weather-service/                   # Port 8001 — Weather Microservice
│   │   ├── main.py
│   │   ├── requirements.txt
│   │   ├── .env
│   │   ├── .env.example
│   │   │
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   └── routes/
│   │   │       ├── __init__.py
│   │   │       └── weather.py             # GET /weather
│   │   │
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   └── weather_service.py         # OpenWeather API HTTP calls
│   │   │
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   └── response_models.py
│   │   │
│   │   └── utils/
│   │       ├── __init__.py
│   │       └── logger.py
│   │
│   └── places-service/                    # Port 8002 — Places Microservice
│       ├── main.py
│       ├── requirements.txt
│       ├── .env
│       ├── .env.example
│       │
│       ├── api/
│       │   ├── __init__.py
│       │   └── routes/
│       │       ├── __init__.py
│       │       ├── hotels.py              # GET /hotels
│       │       └── restaurants.py         # GET /restaurants
│       │
│       ├── services/
│       │   ├── __init__.py
│       │   └── amazon_places_service.py   # Amazon Location Service API calls
│       │
│       ├── models/
│       │   ├── __init__.py
│       │   └── response_models.py
│       │
│       └── utils/
│           ├── __init__.py
│           └── logger.py
│
├── frontend/                              # Port 8501 — Streamlit UI Service
│   ├── app.py                             # Main Streamlit entry point
│   ├── requirements.txt
│   ├── .env
│   ├── pages/
│   │   └── (reserved for multi-page future)
│   ├── components/
│   │   ├── weather_card.py                # st.container() weather UI
│   │   ├── hotel_card.py                  # st.container() hotel UI
│   │   └── restaurant_card.py             # st.container() restaurant UI
│   └── api/
│       └── travel_api.py                  # httpx calls to Chat Service
│
├── docker/
│   ├── Dockerfile.chat
│   ├── Dockerfile.weather
│   ├── Dockerfile.places
│   ├── Dockerfile.frontend
│   └── nginx.conf                         # Optional reverse proxy
│
├── docker-compose.yml
└── README.md
```

### Service Responsibility Table

| Service | Port | Responsibility |
|---|---|---|
| `chat-service` | 8000 | LangGraph agent orchestration; routes to tools; returns structured AgentResponse |
| `weather-service` | 8001 | OpenWeather HTTP calls; returns WeatherData |
| `places-service` | 8002 | Amazon Location Service calls; returns HotelData / RestaurantData lists |
| `frontend` | 8501 | Streamlit chat UI; calls only Chat Service |

### Folder Responsibility Table (within each service)

| Path | Responsibility |
|---|---|
| `agents/master_agent.py` | LangGraph graph definition: nodes, edges, state, conditional routing |
| `tools/*.py` | `@tool` decorated functions — make HTTP calls to sibling microservices |
| `services/*.py` | Pure external API HTTP call logic — no agent awareness |
| `api/routes/*.py` | FastAPI endpoints — receive requests, call agents/services, return HTTP response |
| `models/*.py` | Pydantic schemas for validation |
| `utils/logger.py` | Single logger used everywhere within that service |
| `storage/*.json` | Flat JSON files for persistence (chat-service only) |
| `frontend/api/` | All Chat Service communication |
| `frontend/components/` | Pure Streamlit UI display functions |

---

## 3. LOCAL DEVELOPMENT SETUP

### Prerequisites

- Python 3.11 or higher
- Git
- AWS account with Amazon Location Service enabled
- AWS credentials configured locally (`~/.aws/credentials` or environment variables)

### Step 1 — Clone Repository

```bash
git clone https://github.com/YOUR_USERNAME/travel-assistant.git
cd travel-assistant
```

### Step 2 — Set Up Each Service (repeat for each)

```bash
# Example for chat-service (repeat for weather-service, places-service, frontend)
cd services/chat-service
python3 -m venv venv
source venv/bin/activate          # Mac/Linux
# venv\Scripts\activate           # Windows
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your keys
```

### Step 3 — requirements.txt per service

**services/chat-service/requirements.txt**
```txt
fastapi==0.111.0
uvicorn[standard]==0.30.1
python-dotenv==1.0.1
httpx==0.27.0
pydantic==2.7.1
langgraph==0.1.19
langchain==0.2.5
langchain-core==0.2.9
langchain-groq==0.1.6
aiofiles==23.2.1
pytest==8.2.2
pytest-asyncio==0.23.7
```

**services/weather-service/requirements.txt**
```txt
fastapi==0.111.0
uvicorn[standard]==0.30.1
python-dotenv==1.0.1
httpx==0.27.0
pydantic==2.7.1
```

**services/places-service/requirements.txt**
```txt
fastapi==0.111.0
uvicorn[standard]==0.30.1
python-dotenv==1.0.1
boto3==1.34.0
pydantic==2.7.1
```

**frontend/requirements.txt**
```txt
streamlit==1.35.0
httpx==0.27.0
python-dotenv==1.0.1
```

### Step 4 — Run All Services (separate terminals)

```bash
# Terminal 1: Weather Service
cd services/weather-service
source venv/bin/activate
uvicorn main:app --reload --port 8001

# Terminal 2: Places Service
cd services/places-service
source venv/bin/activate
uvicorn main:app --reload --port 8002

# Terminal 3: Chat Service
cd services/chat-service
source venv/bin/activate
uvicorn main:app --reload --port 8000

# Terminal 4: Streamlit Frontend
cd frontend
source venv/bin/activate
streamlit run app.py --server.port 8501
```

| Service | URL |
|---|---|
| Chat Service API | http://localhost:8000 |
| Chat Service Docs | http://localhost:8000/docs |
| Weather Service API | http://localhost:8001 |
| Weather Service Docs | http://localhost:8001/docs |
| Places Service API | http://localhost:8002 |
| Places Service Docs | http://localhost:8002/docs |
| Streamlit Frontend | http://localhost:8501 |

---

## 4. ENVIRONMENT VARIABLES

### services/chat-service/.env

```env
# ── Groq ──────────────────────────────────────────
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile

# ── Sibling Microservices ──────────────────────────
WEATHER_SERVICE_URL=http://localhost:8001
PLACES_SERVICE_URL=http://localhost:8002

# ── App Config ─────────────────────────────────────
APP_ENV=development
LOG_LEVEL=INFO
ALLOWED_ORIGINS=http://localhost:8501

# ── Storage ────────────────────────────────────────
STORAGE_DIR=storage
```

### services/weather-service/.env

```env
OPENWEATHER_API_KEY=your_openweather_api_key_here
APP_ENV=development
LOG_LEVEL=INFO
```

### services/places-service/.env

```env
# ── Amazon Location Service ────────────────────────
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_aws_access_key_id
AWS_SECRET_ACCESS_KEY=your_aws_secret_access_key
# Optional: Use IAM Role instead of access keys on EC2 (recommended for production)
AMAZON_PLACE_INDEX_NAME=TravelAssistantPlaceIndex

APP_ENV=development
LOG_LEVEL=INFO
```

### frontend/.env

```env
CHAT_SERVICE_URL=http://localhost:8000
```

### Where to Get Keys / Resources

| Key / Resource | URL / Method |
|---|---|
| Groq | https://console.groq.com |
| OpenWeather | https://openweathermap.org/api |
| AWS credentials | https://console.aws.amazon.com → IAM → Create User |
| Amazon Location Place Index | AWS Console → Location Service → Place indexes → Create index |

### Amazon Location Service Setup (One-time)

In the AWS Console:
1. Go to **Amazon Location Service → Place indexes → Create place index**
2. Name it `TravelAssistantPlaceIndex`
3. Choose a data provider: **Esri** or **HERE** (both are supported)
4. Set the intended use to "Single Use" for development
5. Note the ARN and ensure your IAM user/role has `geo:SearchPlaceIndexForPosition` and `geo:SearchPlaceIndexForText` permissions

---

## 5. BACKEND — CHAT SERVICE

The Chat Service is the orchestration hub. It receives user queries, runs the LangGraph agent, and returns structured results. Its tools make HTTP calls to the Weather Service and Places Service — it does NOT call external APIs directly.

### 5.1 — chat-service/main.py

```python
# services/chat-service/main.py

import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from dotenv import load_dotenv
import os

from api.routes.chat import router as chat_router
from utils.logger import setup_logger
from services.storage_service import StorageService

load_dotenv()
logger = setup_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Chat Service starting up...")
    StorageService.initialize_storage()
    logger.info("JSON storage initialized.")
    yield
    logger.info("Chat Service shutting down.")


app = FastAPI(
    title="Chat Service — AI Travel Assistant",
    description="LangGraph Master Agent orchestrating Weather and Places microservices",
    version="1.0.0",
    lifespan=lifespan,
)

allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:8501").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router, prefix="/api", tags=["Chat"])


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "chat-service"}
```

### 5.2 — chat-service/models/request_models.py

```python
# services/chat-service/models/request_models.py

from pydantic import BaseModel, Field
from typing import Optional


class ChatRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=500)
    city: str = Field(..., min_length=1, max_length=100)
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    session_id: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "query": "Find good restaurants near my hotel",
                "city": "Jaipur",
                "latitude": 26.9124,
                "longitude": 75.7873,
                "session_id": "user_abc_123"
            }
        }
```

### 5.3 — chat-service/models/response_models.py

```python
# services/chat-service/models/response_models.py

from pydantic import BaseModel
from typing import List, Optional


class WeatherData(BaseModel):
    city: str
    temperature: float
    feels_like: float
    description: str
    humidity: int
    wind_speed: float
    icon: str


class HotelData(BaseModel):
    name: str
    address: str
    rating: Optional[float]
    total_ratings: Optional[int]
    place_id: str
    latitude: float
    longitude: float
    open_now: Optional[bool]


class RestaurantData(BaseModel):
    name: str
    address: str
    rating: Optional[float]
    total_ratings: Optional[int]
    place_id: str
    latitude: float
    longitude: float
    cuisine_types: List[str]
    open_now: Optional[bool]
    price_level: Optional[int]


class AgentResponse(BaseModel):
    message: str
    intent: str
    tools_used: List[str]
    weather: Optional[WeatherData] = None
    hotels: Optional[List[HotelData]] = None
    restaurants: Optional[List[RestaurantData]] = None
    session_id: Optional[str] = None
    error: Optional[str] = None
```

### 5.4 — chat-service/api/routes/chat.py

```python
# services/chat-service/api/routes/chat.py

from fastapi import APIRouter, HTTPException
from models.request_models import ChatRequest
from models.response_models import AgentResponse
from agents.master_agent import MasterAgent
from services.storage_service import StorageService
from utils.logger import setup_logger
import uuid

router = APIRouter()
logger = setup_logger(__name__)


@router.post("/chat", response_model=AgentResponse)
async def chat(request: ChatRequest):
    """
    Main orchestration endpoint. Receives user query, runs the LangGraph
    Master Agent, which in turn calls Weather Service and Places Service.
    """
    try:
        session_id = request.session_id or str(uuid.uuid4())
        logger.info(f"[{session_id}] Query: '{request.query}' | City: {request.city}")

        agent = MasterAgent()
        response = await agent.run(
            query=request.query,
            city=request.city,
            latitude=request.latitude,
            longitude=request.longitude,
            session_id=session_id,
        )

        StorageService.save_search({
            "session_id": session_id,
            "query": request.query,
            "city": request.city,
            "intent": response.intent,
            "tools_used": response.tools_used,
        })

        return response

    except Exception as e:
        logger.error(f"Chat endpoint error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Agent error: {str(e)}")
```

---

## 6. BACKEND — WEATHER SERVICE

The Weather Service is a standalone FastAPI microservice. It only knows how to fetch weather from OpenWeather. It has no LangGraph, no Places, no agent logic.

### 6.1 — weather-service/main.py

```python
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
```

### 6.2 — weather-service/services/weather_service.py

```python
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
        try:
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

        except httpx.HTTPStatusError as e:
            logger.error(f"OpenWeather HTTP error: {e.response.status_code}")
            raise Exception(f"Weather API error: {e.response.status_code}")
        except httpx.TimeoutException:
            raise Exception("Weather service timed out.")
```

### 6.3 — weather-service/api/routes/weather.py

```python
# services/weather-service/api/routes/weather.py

from fastapi import APIRouter, HTTPException, Query
from services.weather_service import WeatherService
from models.response_models import WeatherData
from typing import Optional

router = APIRouter()


@router.get("/weather", response_model=WeatherData)
async def get_weather(
    city: str = Query(...),
    latitude: Optional[float] = Query(None),
    longitude: Optional[float] = Query(None),
):
    """Returns current weather for the given city or coordinates."""
    try:
        service = WeatherService()
        return await service.get_weather(city=city, lat=latitude, lon=longitude)
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))
```

---

## 7. BACKEND — PLACES SERVICE

The Places Service replaces the Google Places API with **Amazon Location Service**. It is a standalone FastAPI microservice. It uses `boto3` to call Amazon's `SearchPlaceIndexForPosition` (nearby search) and `SearchPlaceIndexForText` (text/keyword search).

### 7.1 — places-service/main.py

```python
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
```

### 7.2 — places-service/services/amazon_places_service.py

This is the key Amazon Location Service integration. Replaces all Google Places API calls.

```python
# services/places-service/services/amazon_places_service.py

import boto3
import os
from models.response_models import HotelData, RestaurantData
from utils.logger import setup_logger
from typing import List, Optional

logger = setup_logger(__name__)


class AmazonPlacesService:
    """
    Wraps Amazon Location Service for nearby place searches.

    Authentication: Uses boto3 default credentials chain:
      1. Environment vars (AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY)
      2. ~/.aws/credentials file
      3. EC2/ECS IAM Role (recommended for production)

    Place Index: Must be created in AWS Console → Location Service → Place indexes.
    Configured via AMAZON_PLACE_INDEX_NAME env var.

    Key API calls used:
      - search_place_index_for_position: nearby search by lat/lon
      - search_place_index_for_text: keyword search with bias position
    """

    def __init__(self):
        self.region = os.getenv("AWS_REGION", "us-east-1")
        self.place_index = os.getenv("AMAZON_PLACE_INDEX_NAME", "TravelAssistantPlaceIndex")

        # boto3 picks up credentials from env vars or IAM role automatically
        self.client = boto3.client("location", region_name=self.region)

    def _search_nearby(
        self,
        lat: float,
        lon: float,
        max_results: int = 10,
        filter_categories: Optional[List[str]] = None,
    ) -> list:
        """
        Calls SearchPlaceIndexForPosition — returns places near a lat/lon point.

        Amazon Location Service returns places within a default radius (~50km).
        Use filter_categories to narrow results (e.g. ["Hotel", "Restaurant"]).

        Note: Amazon Location Service uses [longitude, latitude] order (GeoJSON standard),
        NOT [latitude, longitude]. This is opposite to Google Places.
        """
        params = {
            "IndexName": self.place_index,
            "Position": [lon, lat],   # IMPORTANT: Amazon uses [lon, lat] order
            "MaxResults": max_results,
        }
        if filter_categories:
            params["FilterCategories"] = filter_categories

        response = self.client.search_place_index_for_position(**params)
        return response.get("Results", [])

    def _search_by_text(
        self,
        text: str,
        lat: float,
        lon: float,
        max_results: int = 10,
        filter_categories: Optional[List[str]] = None,
    ) -> list:
        """
        Calls SearchPlaceIndexForText — keyword search with a bias position.
        Use for cuisine-type searches like "indian restaurant near Jaipur".
        """
        params = {
            "IndexName": self.place_index,
            "Text": text,
            "BiasPosition": [lon, lat],   # IMPORTANT: Amazon uses [lon, lat] order
            "MaxResults": max_results,
        }
        if filter_categories:
            params["FilterCategories"] = filter_categories

        response = self.client.search_place_index_for_text(**params)
        return response.get("Results", [])

    def _extract_place_id(self, result: dict) -> str:
        """
        Amazon Location Service returns PlaceId inside the Place object.
        """
        return result.get("Place", {}).get("PlaceId", "")

    def _extract_label(self, result: dict) -> str:
        """Full formatted address from Amazon Location."""
        return result.get("Place", {}).get("Label", "Address not available")

    def _extract_coordinates(self, result: dict) -> tuple:
        """
        Returns (latitude, longitude).
        Amazon returns [lon, lat] in GeoJSON order — we flip to (lat, lon).
        """
        geometry = result.get("Place", {}).get("Geometry", {})
        point = geometry.get("Point", [0, 0])
        return point[1], point[0]   # flip [lon, lat] → (lat, lon)

    def _extract_name(self, result: dict) -> str:
        place = result.get("Place", {})
        return place.get("Label", "Unknown").split(",")[0].strip()

    def search_hotels(
        self, lat: float, lon: float, radius: int = 2000, city: str = ""
    ) -> List[HotelData]:
        """
        Searches for hotels near the given coordinates.

        Amazon Location Service filter category for hotels: "Hotel and Motel"
        Radius is approximate — Amazon does not support strict radius filtering.
        For stricter filtering, post-filter by distance from (lat, lon).
        """
        try:
            # Use category filter for hotel/motel results
            results = self._search_nearby(
                lat=lat,
                lon=lon,
                max_results=10,
                filter_categories=["Hotel and Motel"],
            )

            hotels = []
            for result in results:
                place_lat, place_lon = self._extract_coordinates(result)
                hotels.append(HotelData(
                    name=self._extract_name(result),
                    address=self._extract_label(result),
                    rating=None,            # Amazon Location Service does not provide ratings
                    total_ratings=None,     # Use a separate reviews API if needed
                    place_id=self._extract_place_id(result),
                    latitude=place_lat,
                    longitude=place_lon,
                    open_now=None,          # Amazon Location does not provide opening hours
                ))
            return hotels

        except Exception as e:
            logger.error(f"search_hotels error: {e}")
            raise

    def search_restaurants(
        self,
        lat: float,
        lon: float,
        radius: int = 2000,
        city: str = "",
        keyword: Optional[str] = None,
    ) -> List[RestaurantData]:
        """
        Searches for restaurants near the given coordinates.

        If a keyword (cuisine type) is given, uses text search for better results.
        Otherwise uses nearby search with "Restaurant" category filter.

        Amazon Location Service category for restaurants: "Restaurant"
        """
        try:
            if keyword:
                # Text search: "indian restaurant Jaipur" with bias position
                query_text = f"{keyword} restaurant {city}".strip()
                results = self._search_by_text(
                    text=query_text,
                    lat=lat,
                    lon=lon,
                    max_results=10,
                    filter_categories=["Restaurant"],
                )
            else:
                results = self._search_nearby(
                    lat=lat,
                    lon=lon,
                    max_results=10,
                    filter_categories=["Restaurant"],
                )

            restaurants = []
            for result in results:
                place_lat, place_lon = self._extract_coordinates(result)
                place = result.get("Place", {})
                categories = place.get("Categories", [])

                restaurants.append(RestaurantData(
                    name=self._extract_name(result),
                    address=self._extract_label(result),
                    rating=None,            # Amazon Location does not provide ratings
                    total_ratings=None,
                    place_id=self._extract_place_id(result),
                    latitude=place_lat,
                    longitude=place_lon,
                    cuisine_types=categories,
                    open_now=None,
                    price_level=None,       # Not provided by Amazon Location Service
                ))
            return restaurants

        except Exception as e:
            logger.error(f"search_restaurants error: {e}")
            raise
```

### 7.3 — places-service/api/routes/hotels.py

```python
# services/places-service/api/routes/hotels.py

from fastapi import APIRouter, HTTPException, Query
from services.amazon_places_service import AmazonPlacesService
from models.response_models import HotelData
from typing import List

router = APIRouter()


@router.get("/hotels", response_model=List[HotelData])
async def get_hotels(
    city: str = Query(...),
    latitude: float = Query(...),
    longitude: float = Query(...),
    radius: int = Query(2000),
):
    """Searches for hotels near the given coordinates using Amazon Location Service."""
    try:
        service = AmazonPlacesService()
        return service.search_hotels(lat=latitude, lon=longitude, radius=radius, city=city)
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))
```

### 7.4 — places-service/api/routes/restaurants.py

```python
# services/places-service/api/routes/restaurants.py

from fastapi import APIRouter, HTTPException, Query
from services.amazon_places_service import AmazonPlacesService
from models.response_models import RestaurantData
from typing import List, Optional

router = APIRouter()


@router.get("/restaurants", response_model=List[RestaurantData])
async def get_restaurants(
    city: str = Query(...),
    latitude: float = Query(...),
    longitude: float = Query(...),
    radius: int = Query(2000),
    keyword: Optional[str] = Query(None, description="e.g. 'indian', 'chinese'"),
):
    """Searches for restaurants using Amazon Location Service."""
    try:
        service = AmazonPlacesService()
        return service.search_restaurants(
            lat=latitude, lon=longitude, radius=radius, city=city, keyword=keyword
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))
```

---

## 8. HOTEL TOOL

The hotel_tool in the Chat Service makes an HTTP call to the Places Service. It does NOT call Amazon directly — that is the Places Service's responsibility.

### 8.1 — chat-service/tools/hotel_tool.py

```python
# services/chat-service/tools/hotel_tool.py

from langchain_core.tools import tool
from utils.logger import setup_logger
import httpx
import json
import os

logger = setup_logger(__name__)

PLACES_SERVICE_URL = os.getenv("PLACES_SERVICE_URL", "http://localhost:8002")


@tool
def hotel_tool(latitude: float, longitude: float, radius: int = 2000, city: str = "") -> str:
    """
    Use this tool to find nearby hotels or accommodations.
    Input: latitude and longitude of the location to search around, radius in meters (default 2000).
    Returns: JSON list of hotels with name, address, rating, and coordinates.
    Use this when the user asks for hotels, stays, accommodations, or places to sleep.
    """
    try:
        params = {"latitude": latitude, "longitude": longitude, "radius": radius, "city": city}

        with httpx.Client(timeout=10.0) as client:
            response = client.get(f"{PLACES_SERVICE_URL}/hotels", params=params)
            response.raise_for_status()
            hotels = response.json()

        return json.dumps({"hotels": hotels, "count": len(hotels)})

    except httpx.HTTPStatusError as e:
        logger.error(f"hotel_tool HTTP error: {e.response.status_code}")
        return json.dumps({"error": f"Places Service error: {e.response.status_code}", "tool": "hotel_tool"})
    except Exception as e:
        logger.error(f"hotel_tool error: {e}")
        return json.dumps({"error": str(e), "tool": "hotel_tool"})
```

---

## 9. RESTAURANT TOOL

### 9.1 — chat-service/tools/restaurant_tool.py

```python
# services/chat-service/tools/restaurant_tool.py

from langchain_core.tools import tool
from utils.logger import setup_logger
import httpx
import json
import os
from typing import Optional

logger = setup_logger(__name__)

PLACES_SERVICE_URL = os.getenv("PLACES_SERVICE_URL", "http://localhost:8002")


@tool
def restaurant_tool(
    latitude: float,
    longitude: float,
    radius: int = 2000,
    city: str = "",
    cuisine: Optional[str] = None,
) -> str:
    """
    Use this tool to find nearby restaurants or food places.
    Input: latitude, longitude, optional radius (meters), optional cuisine keyword (e.g. 'indian', 'pizza', 'chinese').
    Returns: JSON list of restaurants with name, address, cuisine types.
    Use this when the user asks for restaurants, food, dining, eating places, or specific cuisines.
    """
    try:
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "radius": radius,
            "city": city,
        }
        if cuisine:
            params["keyword"] = cuisine

        with httpx.Client(timeout=10.0) as client:
            response = client.get(f"{PLACES_SERVICE_URL}/restaurants", params=params)
            response.raise_for_status()
            restaurants = response.json()

        return json.dumps({"restaurants": restaurants, "count": len(restaurants)})

    except httpx.HTTPStatusError as e:
        logger.error(f"restaurant_tool HTTP error: {e.response.status_code}")
        return json.dumps({"error": f"Places Service error: {e.response.status_code}", "tool": "restaurant_tool"})
    except Exception as e:
        logger.error(f"restaurant_tool error: {e}")
        return json.dumps({"error": str(e), "tool": "restaurant_tool"})
```

### 9.2 — chat-service/tools/weather_tool.py

```python
# services/chat-service/tools/weather_tool.py

from langchain_core.tools import tool
from utils.logger import setup_logger
import httpx
import json
import os

logger = setup_logger(__name__)

WEATHER_SERVICE_URL = os.getenv("WEATHER_SERVICE_URL", "http://localhost:8001")


@tool
def weather_tool(city: str, latitude: float = None, longitude: float = None) -> str:
    """
    Use this tool to get current weather for a city.
    Input: city name (required), latitude and longitude (optional but preferred).
    Returns: JSON string with temperature, description, humidity, wind speed.
    Use this when the user asks about weather, temperature, climate, or what to wear.
    """
    try:
        params = {"city": city}
        if latitude is not None:
            params["latitude"] = latitude
        if longitude is not None:
            params["longitude"] = longitude

        with httpx.Client(timeout=10.0) as client:
            response = client.get(f"{WEATHER_SERVICE_URL}/weather", params=params)
            response.raise_for_status()
            data = response.json()

        return json.dumps(data)

    except httpx.HTTPStatusError as e:
        logger.error(f"weather_tool HTTP error: {e.response.status_code}")
        return json.dumps({"error": f"Weather Service error: {e.response.status_code}", "tool": "weather_tool"})
    except Exception as e:
        logger.error(f"weather_tool error: {e}")
        return json.dumps({"error": str(e), "tool": "weather_tool"})
```

---

## 10. MASTER AGENT — LANGGRAPH

The Master Agent logic is unchanged from the original design. The only change is that its tools now make HTTP calls to sibling microservices instead of calling external APIs directly.

### 10.1 — chat-service/agents/master_agent.py

```python
# services/chat-service/agents/master_agent.py

import os
import json
from typing import Annotated, TypedDict, List, Optional
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from tools.weather_tool import weather_tool
from tools.hotel_tool import hotel_tool
from tools.restaurant_tool import restaurant_tool
from models.response_models import AgentResponse, WeatherData, HotelData, RestaurantData
from utils.logger import setup_logger

logger = setup_logger(__name__)

SYSTEM_PROMPT = """You are an AI travel assistant helping users find hotels, restaurants,
and weather information in their current city.

You have access to three tools:
- weather_tool: Get current weather for a city
- hotel_tool: Find nearby hotels given lat/lon
- restaurant_tool: Find nearby restaurants given lat/lon, with optional cuisine filter

RULES:
1. Always use the user's coordinates when provided.
2. For multi-step queries like "restaurants near my hotel", first call hotel_tool,
   then use the first hotel's coordinates to call restaurant_tool.
3. Once you have gathered all needed information, respond ONLY with a JSON object
   in this exact format (no markdown, no extra text):
{
  "message": "Natural language summary for the user",
  "intent": "weather|hotels|restaurants|restaurants_near_hotel|multi",
  "tools_used": ["list", "of", "tools", "called"],
  "weather": null or {...weather fields...},
  "hotels": null or [...hotel objects...],
  "restaurants": null or [...restaurant objects...]
}
"""


class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    city: str
    latitude: Optional[float]
    longitude: Optional[float]
    session_id: str
    tools_used: List[str]


class MasterAgent:

    def __init__(self):
        self.tools = [weather_tool, hotel_tool, restaurant_tool]
        self.llm = ChatGroq(
            api_key=os.getenv("GROQ_API_KEY"),
            model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
            temperature=0,
        ).bind_tools(self.tools)
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        graph = StateGraph(AgentState)
        graph.add_node("agent_node", self._agent_node)
        graph.add_node("tool_node", ToolNode(self.tools))
        graph.set_entry_point("agent_node")
        graph.add_conditional_edges("agent_node", self._should_continue)
        graph.add_edge("tool_node", "agent_node")
        return graph.compile()

    def _agent_node(self, state: AgentState) -> dict:
        logger.info(f"[{state['session_id']}] agent_node: {len(state['messages'])} messages")
        response = self.llm.invoke(state["messages"])

        tools_used = state.get("tools_used", [])
        if hasattr(response, "tool_calls") and response.tool_calls:
            called = [tc["name"] for tc in response.tool_calls]
            tools_used = list(set(tools_used + called))
            logger.info(f"[{state['session_id']}] Routing to tool_node. Tools: {called}")

        return {"messages": [response], "tools_used": tools_used}

    def _should_continue(self, state: AgentState) -> str:
        last = state["messages"][-1]
        if hasattr(last, "tool_calls") and last.tool_calls:
            return "tool_node"
        return END

    def _parse_final_response(self, state: AgentState, session_id: str) -> AgentResponse:
        last_message = state["messages"][-1]
        content = last_message.content

        try:
            clean = content.strip().replace("```json", "").replace("```", "").strip()
            data = json.loads(clean)

            weather = WeatherData(**data["weather"]) if data.get("weather") else None
            hotels = [HotelData(**h) for h in data["hotels"]] if data.get("hotels") else None
            restaurants = [RestaurantData(**r) for r in data["restaurants"]] if data.get("restaurants") else None

            return AgentResponse(
                message=data.get("message", content),
                intent=data.get("intent", "unknown"),
                tools_used=state.get("tools_used", []),
                weather=weather,
                hotels=hotels,
                restaurants=restaurants,
                session_id=session_id,
            )

        except (json.JSONDecodeError, KeyError) as e:
            logger.warning(f"JSON parse fallback: {e}")
            return AgentResponse(
                message=content,
                intent="unknown",
                tools_used=state.get("tools_used", []),
                session_id=session_id,
            )

    async def run(
        self,
        query: str,
        city: str,
        latitude: Optional[float],
        longitude: Optional[float],
        session_id: str,
    ) -> AgentResponse:
        logger.info(f"[{session_id}] Starting LangGraph run for: '{query}'")

        location_context = f"[User is in {city}"
        if latitude and longitude:
            location_context += f" at coordinates ({latitude:.4f}, {longitude:.4f})"
        location_context += f"] {query}"

        initial_state: AgentState = {
            "messages": [
                SystemMessage(content=SYSTEM_PROMPT),
                HumanMessage(content=location_context),
            ],
            "city": city,
            "latitude": latitude,
            "longitude": longitude,
            "session_id": session_id,
            "tools_used": [],
        }

        final_state = await self.graph.ainvoke(initial_state, {"recursion_limit": 10})
        return self._parse_final_response(final_state, session_id)
```

---

## 11. LANGGRAPH + GROQ INTEGRATION

No changes from the original design. The agent uses `langchain-groq` with `ChatGroq` and binds tools via `.bind_tools()`. The state graph has two nodes: `agent_node` (LLM reasoning) and `tool_node` (tool execution), with conditional routing. The tools in this microservice architecture make HTTP calls to sibling services instead of calling external APIs directly.

---

## 12. JSON STORAGE LAYER

No changes. Storage lives only in the Chat Service.

### 12.1 — chat-service/services/storage_service.py

```python
# services/chat-service/services/storage_service.py

import json
import os
from datetime import datetime
from utils.logger import setup_logger

logger = setup_logger(__name__)

STORAGE_DIR = os.getenv("STORAGE_DIR", "storage")
HISTORY_FILE = os.path.join(STORAGE_DIR, "search_history.json")
FAVORITES_FILE = os.path.join(STORAGE_DIR, "favorites.json")


class StorageService:

    @staticmethod
    def initialize_storage():
        os.makedirs(STORAGE_DIR, exist_ok=True)
        for filepath, default in [
            (HISTORY_FILE, {"searches": []}),
            (FAVORITES_FILE, {"favorites": []}),
        ]:
            if not os.path.exists(filepath):
                with open(filepath, "w") as f:
                    json.dump(default, f, indent=2)
                logger.info(f"Created: {filepath}")

    @staticmethod
    def save_search(data: dict):
        try:
            with open(HISTORY_FILE, "r") as f:
                history = json.load(f)
            data["timestamp"] = datetime.utcnow().isoformat()
            history["searches"].append(data)
            history["searches"] = history["searches"][-100:]   # keep last 100
            with open(HISTORY_FILE, "w") as f:
                json.dump(history, f, indent=2)
        except Exception as e:
            logger.warning(f"Storage save failed: {e}")
```

---

## 13. STREAMLIT FRONTEND

Streamlit replaces React + TailwindCSS. The frontend is a single Python process. No build step, no npm, no JSX. State is managed with `st.session_state`. The frontend only talks to the Chat Service — it never calls Weather or Places Service directly.

### 13.1 — frontend/api/travel_api.py

```python
# frontend/api/travel_api.py

import httpx
import os
from typing import Optional

CHAT_SERVICE_URL = os.getenv("CHAT_SERVICE_URL", "http://localhost:8000")


def send_chat(
    query: str,
    city: str,
    latitude: Optional[float] = None,
    longitude: Optional[float] = None,
    session_id: Optional[str] = None,
) -> dict:
    """
    Calls the Chat Service POST /api/chat endpoint.
    Returns the AgentResponse as a dict.
    Raises on HTTP or connection errors.
    """
    payload = {
        "query": query,
        "city": city,
        "latitude": latitude,
        "longitude": longitude,
        "session_id": session_id,
    }
    with httpx.Client(timeout=30.0) as client:
        response = client.post(f"{CHAT_SERVICE_URL}/api/chat", json=payload)
        response.raise_for_status()
        return response.json()
```

### 13.2 — frontend/components/weather_card.py

```python
# frontend/components/weather_card.py

import streamlit as st


def render_weather_card(weather: dict):
    """Renders weather data in a styled Streamlit container."""
    if not weather:
        return

    icon_url = f"https://openweathermap.org/img/wn/{weather.get('icon', '01d')}@2x.png"

    with st.container(border=True):
        col1, col2 = st.columns([1, 3])
        with col1:
            st.image(icon_url, width=80)
        with col2:
            st.markdown(f"### {weather.get('temperature')}°C — {weather.get('city')}")
            st.caption(weather.get("description", ""))
            st.caption(
                f"Feels like {weather.get('feels_like')}°C  •  "
                f"Humidity {weather.get('humidity')}%  •  "
                f"Wind {weather.get('wind_speed')} m/s"
            )
```

### 13.3 — frontend/components/hotel_card.py

```python
# frontend/components/hotel_card.py

import streamlit as st


def render_hotel_card(hotel: dict):
    """Renders a single hotel in a Streamlit container."""
    maps_url = (
        f"https://www.google.com/maps/search/?api=1"
        f"&query={hotel.get('latitude')},{hotel.get('longitude')}"
    )

    with st.container(border=True):
        col1, col2 = st.columns([3, 1])
        with col1:
            st.markdown(f"**{hotel.get('name', 'Unknown Hotel')}**")
            st.caption(hotel.get("address", ""))
            if hotel.get("open_now") is not None:
                status = "🟢 Open Now" if hotel["open_now"] else "🔴 Closed"
                st.caption(status)
        with col2:
            if hotel.get("rating"):
                st.metric("Rating", f"★ {hotel['rating']}")
            st.link_button("View on Map", maps_url)


def render_hotel_list(hotels: list):
    if not hotels:
        return
    st.markdown("#### 🏨 Hotels Found")
    for hotel in hotels[:5]:
        render_hotel_card(hotel)
```

### 13.4 — frontend/components/restaurant_card.py

```python
# frontend/components/restaurant_card.py

import streamlit as st

PRICE_LABELS = {1: "$", 2: "$$", 3: "$$$", 4: "$$$$"}


def render_restaurant_card(restaurant: dict):
    """Renders a single restaurant in a Streamlit container."""
    maps_url = (
        f"https://www.google.com/maps/search/?api=1"
        f"&query={restaurant.get('latitude')},{restaurant.get('longitude')}"
    )

    with st.container(border=True):
        col1, col2 = st.columns([3, 1])
        with col1:
            st.markdown(f"**{restaurant.get('name', 'Unknown Restaurant')}**")
            st.caption(restaurant.get("address", ""))
            price = PRICE_LABELS.get(restaurant.get("price_level"))
            cuisine = ", ".join(restaurant.get("cuisine_types", [])[:2])
            if price or cuisine:
                st.caption(f"{price or ''} {cuisine}".strip())
            if restaurant.get("open_now") is not None:
                status = "🟢 Open Now" if restaurant["open_now"] else "🔴 Closed"
                st.caption(status)
        with col2:
            if restaurant.get("rating"):
                st.metric("Rating", f"★ {restaurant['rating']}")
            st.link_button("View on Map", maps_url)


def render_restaurant_list(restaurants: list):
    if not restaurants:
        return
    st.markdown("#### 🍽️ Restaurants Found")
    for restaurant in restaurants[:5]:
        render_restaurant_card(restaurant)
```

### 13.5 — frontend/app.py (Main Streamlit Entry Point)

```python
# frontend/app.py

import streamlit as st
import uuid
from dotenv import load_dotenv
from api.travel_api import send_chat
from components.weather_card import render_weather_card
from components.hotel_card import render_hotel_list
from components.restaurant_card import render_restaurant_list

load_dotenv()

# ── Page Config ────────────────────────────────────────────
st.set_page_config(
    page_title="AI Travel Assistant",
    page_icon="✈️",
    layout="centered",
)

# ── Session State ──────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

# ── Constants ──────────────────────────────────────────────
CITY = "Jaipur"
COORDS = {"latitude": 26.9124, "longitude": 75.7873}

# ── Header ─────────────────────────────────────────────────
st.title("✈️ AI Travel Assistant")
st.caption(f"Currently in: **{CITY}** | Powered by LangGraph + Groq + Amazon Location Service")

st.divider()

# ── Suggested Queries ──────────────────────────────────────
st.markdown("**Try asking:**")
suggestions = [
    "What's the weather today?",
    "Find nearby hotels",
    "Best restaurants near me",
    "Find restaurants near my hotel",
]
cols = st.columns(len(suggestions))
for col, suggestion in zip(cols, suggestions):
    if col.button(suggestion, use_container_width=True):
        st.session_state.pending_query = suggestion

st.divider()

# ── Message History ─────────────────────────────────────────
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

        # Render structured result cards if present
        data = msg.get("data")
        if data:
            if data.get("weather"):
                render_weather_card(data["weather"])
            if data.get("hotels"):
                render_hotel_list(data["hotels"])
            if data.get("restaurants"):
                render_restaurant_list(data["restaurants"])

# ── Handle Suggestion Button Click ─────────────────────────
if "pending_query" in st.session_state:
    user_query = st.session_state.pop("pending_query")
    st.session_state.messages.append({"role": "user", "content": user_query, "data": None})
    st.rerun()

# ── Chat Input ──────────────────────────────────────────────
user_input = st.chat_input("Ask me anything about your destination...")

if user_input:
    # Add user message to history
    st.session_state.messages.append({"role": "user", "content": user_input, "data": None})

    # Call Chat Service
    with st.spinner("Agent is thinking..."):
        try:
            response = send_chat(
                query=user_input,
                city=CITY,
                latitude=COORDS["latitude"],
                longitude=COORDS["longitude"],
                session_id=st.session_state.session_id,
            )

            assistant_message = {
                "role": "assistant",
                "content": response.get("message", "Here are the results."),
                "data": {
                    "weather": response.get("weather"),
                    "hotels": response.get("hotels"),
                    "restaurants": response.get("restaurants"),
                },
            }
            st.session_state.messages.append(assistant_message)

        except Exception as e:
            error_message = {
                "role": "assistant",
                "content": f"Sorry, I encountered an error: {str(e)}",
                "data": None,
            }
            st.session_state.messages.append(error_message)

    st.rerun()
```

---

## 14. COMPLETE USER FLOW

### Full Request Lifecycle

```
1. USER TYPES: "Find good restaurants near my hotel"
   └─ Streamlit chat_input captures query
   └─ Appended to st.session_state.messages
   └─ st.rerun() triggered

2. STREAMLIT: send_chat() called in travel_api.py
   └─ httpx POST to Chat Service :8000/api/chat
   Body: {
     "query": "Find good restaurants near my hotel",
     "city": "Jaipur",
     "latitude": 26.9124,
     "longitude": 75.7873,
     "session_id": "abc-123"
   }

3. CHAT SERVICE: chat.py receives request
   └─ Validates with ChatRequest Pydantic model
   └─ Creates MasterAgent()
   └─ Calls agent.run(query, city, lat, lon, session_id)

4. LANGGRAPH AGENT STARTS:
   ─ agent_node (Round 1):
     Groq LLM sees: "[User is in Jaipur at (26.91, 75.78)] Find good restaurants near my hotel"
     Decides: call hotel_tool first
     Returns: AIMessage with tool_calls=[{name:"hotel_tool", args:{lat:26.91, lon:75.78}}]

   ─ _should_continue: tool_calls found → route to tool_node

   ─ tool_node: hotel_tool executes
     Makes GET http://localhost:8002/hotels?latitude=26.91&longitude=75.78
     Places Service receives request
     Places Service calls Amazon Location Service SearchPlaceIndexForPosition
     Returns JSON list of hotels

   ─ agent_node (Round 2):
     LLM reads hotel results; picks Hotel Samode Haveli at (26.923, 75.819)
     Decides: call restaurant_tool near that hotel
     Returns: AIMessage with tool_calls=[{name:"restaurant_tool", args:{lat:26.923, lon:75.819}}]

   ─ tool_node: restaurant_tool executes
     Makes GET http://localhost:8002/restaurants?latitude=26.923&longitude=75.819
     Places Service calls Amazon Location Service SearchPlaceIndexForPosition
     Returns JSON list of restaurants

   ─ agent_node (Round 3):
     LLM has hotel + restaurant data
     Composes final structured JSON response
     No more tool_calls → END

5. CHAT SERVICE RESPONSE:
   {
     "message": "I found Hotel Samode Haveli. Here are the best restaurants nearby...",
     "intent": "restaurants_near_hotel",
     "tools_used": ["hotel_tool", "restaurant_tool"],
     "weather": null,
     "hotels": [{"name": "Hotel Samode Haveli", ...}],
     "restaurants": [{"name": "Tapri", ...}],
     "session_id": "abc-123"
   }

6. STREAMLIT: receives response
   └─ Appends assistant message to st.session_state.messages with data dict
   └─ st.rerun() renders new messages
   └─ render_hotel_list() and render_restaurant_list() called
   └─ Hotel and Restaurant cards rendered inline in chat
```

---

## 15. ERROR HANDLING STRATEGY

### Backend — Per Layer

```python
# services/ — HTTP errors in each microservice
try:
    response = await client.get(URL, params=params)
    response.raise_for_status()
except httpx.HTTPStatusError as e:
    raise Exception(f"External API error: {e.response.status_code}")
except httpx.TimeoutException:
    raise Exception("External service timed out.")

# tools/ — tool errors returned as JSON (never raised)
# Tools MUST NOT raise exceptions — return error JSON for agent to handle
except Exception as e:
    return json.dumps({"error": str(e), "tool": "hotel_tool"})

# api/routes/ — HTTP errors for callers
except Exception as e:
    raise HTTPException(status_code=500, detail=f"Service error: {str(e)}")
```

### Fallback Strategy Table

| Scenario | Handling |
|---|---|
| Groq API down | HTTPException 503 from Chat Service → Streamlit shows error message |
| Amazon Location returns empty | Tool returns `{"places": [], "count": 0}` — agent tells user "no results found" |
| OpenWeather error | weather_tool returns error JSON — agent explains to user |
| Places Service unreachable | hotel_tool/restaurant_tool catch httpx.ConnectError, return error JSON |
| Weather Service unreachable | weather_tool catches httpx.ConnectError, return error JSON |
| Invalid query (empty) | Pydantic validates min_length=1 at Chat Service request level |
| Agent recursion limit hit | LangGraph raises — caught in run(), HTTPException 500 |
| JSON parse fails | _parse_final_response falls back to plain text message |
| Streamlit API timeout | httpx timeout=30s → error banner added to chat as assistant message |

### Streamlit Error Display

```python
# frontend/app.py — already handled:
try:
    response = send_chat(...)
    # success path
except Exception as e:
    st.session_state.messages.append({
        "role": "assistant",
        "content": f"Sorry, I encountered an error: {str(e)}",
        "data": None,
    })
```

---

## 16. SECURITY PRACTICES

### API Key Protection

```bash
# NEVER commit .env files to git
echo "**/.env" >> .gitignore
echo "**/storage/*.json" >> .gitignore
```

### Amazon Location Service IAM (Production)

On EC2/ECS, use IAM Roles instead of access keys. Attach a policy with:
```json
{
  "Effect": "Allow",
  "Action": [
    "geo:SearchPlaceIndexForPosition",
    "geo:SearchPlaceIndexForText"
  ],
  "Resource": "arn:aws:geo:us-east-1:YOUR_ACCOUNT:place-index/TravelAssistantPlaceIndex"
}
```
This eliminates key rotation complexity entirely.

### Inter-service Communication (Production)

In production, microservices should communicate on an internal Docker/VPC network — not exposed publicly. Only the Streamlit frontend port (8501) and optionally an API gateway port should be public.

### CORS Configuration

```python
# chat-service/main.py — allow only Streamlit frontend origin
allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:8501").split(",")
```

### Request Validation

```python
# All inputs validated via Pydantic models
class ChatRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=500)
    city: str = Field(..., min_length=1, max_length=100)
```

### Rate Limiting (Production Recommendation)

```python
# Add to chat-service requirements.txt: slowapi==0.1.9
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@router.post("/chat")
@limiter.limit("10/minute")
async def chat(request: Request, body: ChatRequest):
    ...
```

---

## 17. DOCKER SETUP

Each microservice has its own Dockerfile. They all run on the same Docker network so inter-service HTTP calls work.

### 17.1 — docker/Dockerfile.chat

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY services/chat-service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY services/chat-service/ .
RUN mkdir -p storage
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 17.2 — docker/Dockerfile.weather

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY services/weather-service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY services/weather-service/ .
EXPOSE 8001
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]
```

### 17.3 — docker/Dockerfile.places

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY services/places-service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY services/places-service/ .
EXPOSE 8002
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8002"]
```

### 17.4 — docker/Dockerfile.frontend

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY frontend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY frontend/ .
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

### 17.5 — docker-compose.yml

```yaml
version: "3.9"

services:

  weather-service:
    build:
      context: .
      dockerfile: docker/Dockerfile.weather
    container_name: travel-weather
    ports:
      - "8001:8001"
    env_file:
      - services/weather-service/.env
    restart: unless-stopped

  places-service:
    build:
      context: .
      dockerfile: docker/Dockerfile.places
    container_name: travel-places
    ports:
      - "8002:8002"
    env_file:
      - services/places-service/.env
    restart: unless-stopped

  chat-service:
    build:
      context: .
      dockerfile: docker/Dockerfile.chat
    container_name: travel-chat
    ports:
      - "8000:8000"
    env_file:
      - services/chat-service/.env
    environment:
      # Override localhost URLs to Docker service names
      - WEATHER_SERVICE_URL=http://weather-service:8001
      - PLACES_SERVICE_URL=http://places-service:8002
    volumes:
      - ./services/chat-service/storage:/app/storage
    depends_on:
      - weather-service
      - places-service
    restart: unless-stopped

  frontend:
    build:
      context: .
      dockerfile: docker/Dockerfile.frontend
    container_name: travel-frontend
    ports:
      - "8501:8501"
    env_file:
      - frontend/.env
    environment:
      - CHAT_SERVICE_URL=http://chat-service:8000
    depends_on:
      - chat-service
    restart: unless-stopped
```

### How to Run

```bash
docker compose build
docker compose up -d

# Check logs
docker compose logs -f chat-service
docker compose logs -f places-service
```

| Service | URL |
|---|---|
| Streamlit Frontend | http://localhost:8501 |
| Chat Service Docs | http://localhost:8000/docs |
| Weather Service Docs | http://localhost:8001/docs |
| Places Service Docs | http://localhost:8002/docs |

---

## 18. AWS EC2 DEPLOYMENT

### Instance Setup

```bash
# Launch EC2 (Ubuntu 24.04 LTS, t3.medium recommended)
# Open security group inbound: port 8501 (Streamlit), port 8000 (optional API access)

# SSH in, then:
sudo apt update && sudo apt install -y docker.io docker-compose-plugin git
sudo usermod -aG docker ubuntu
# Log out and back in

git clone https://github.com/YOUR_USERNAME/travel-assistant.git
cd travel-assistant

# Edit .env files for production
# For places-service, use IAM Role instead of access keys (preferred)
# Attach IAM Role with geo:SearchPlaceIndexForPosition to the EC2 instance
# In places-service/.env, leave AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY blank

docker compose build
docker compose up -d
```

### Amazon Location Service on EC2 with IAM Roles

When running on EC2 with an attached IAM Role, `boto3` automatically picks up credentials from the EC2 Instance Metadata Service. No access key configuration needed. This is the recommended production setup.

```bash
# Verify IAM role is attached
curl http://169.254.169.254/latest/meta-data/iam/security-credentials/
# Should show your role name

# Verify Amazon Location works from EC2
aws location search-place-index-for-text \
  --index-name TravelAssistantPlaceIndex \
  --text "hotels in Jaipur" \
  --region us-east-1
```

---

## 19. TESTING STRATEGY

### Service-Level Tests

Each service has its own `tests/` directory and can be tested in complete isolation — a major advantage of microservice architecture.

```bash
# Test Places Service alone (no Groq needed)
cd services/places-service
pytest tests/ -v

# Test Weather Service alone (no Groq needed)
cd services/weather-service
pytest tests/ -v

# Test Chat Service (mocks calls to Weather and Places Services)
cd services/chat-service
pytest tests/ -v
```

### Key Test Files

**services/places-service/tests/test_amazon_places.py**
```python
# Test AmazonPlacesService with boto3 mocked
import pytest
from unittest.mock import patch, MagicMock
from services.amazon_places_service import AmazonPlacesService


def test_search_hotels_returns_hotel_data(monkeypatch):
    """Mocks boto3 client, verifies coordinate flip and HotelData mapping."""
    mock_response = {
        "Results": [{
            "Place": {
                "Label": "Hotel Nahargarh, Civil Lines, Jaipur",
                "PlaceId": "test-place-id-001",
                "Geometry": {"Point": [75.7873, 26.9124]},   # Amazon returns [lon, lat]
            }
        }]
    }

    with patch("boto3.client") as mock_client:
        mock_client.return_value.search_place_index_for_position.return_value = mock_response
        service = AmazonPlacesService()
        hotels = service.search_hotels(lat=26.9124, lon=75.7873)

    assert len(hotels) == 1
    assert hotels[0].name == "Hotel Nahargarh"
    assert hotels[0].latitude == 26.9124   # Verify [lon, lat] → (lat, lon) flip
    assert hotels[0].longitude == 75.7873
    assert hotels[0].place_id == "test-place-id-001"
```

**services/chat-service/tests/test_agent.py**
```python
# Test MasterAgent with mocked microservice HTTP calls
import pytest
from unittest.mock import patch, MagicMock
from agents.master_agent import MasterAgent


@pytest.mark.asyncio
async def test_agent_weather_query():
    """Agent should call weather_tool and return WeatherData."""
    # Mock the httpx call inside weather_tool to return test data
    # Mock Groq to return a structured JSON response
    ...
```

### Postman Collection (Import This JSON)

```json
{
  "info": { "name": "Travel Assistant API (Microservices)", "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json" },
  "item": [
    {
      "name": "Chat Service — Health",
      "request": { "method": "GET", "url": "http://localhost:8000/health" }
    },
    {
      "name": "Weather Service — Health",
      "request": { "method": "GET", "url": "http://localhost:8001/health" }
    },
    {
      "name": "Places Service — Health",
      "request": { "method": "GET", "url": "http://localhost:8002/health" }
    },
    {
      "name": "Chat — Weather Query",
      "request": {
        "method": "POST",
        "url": "http://localhost:8000/api/chat",
        "header": [{ "key": "Content-Type", "value": "application/json" }],
        "body": {
          "mode": "raw",
          "raw": "{\"query\": \"What is the weather today?\", \"city\": \"Jaipur\", \"latitude\": 26.9124, \"longitude\": 75.7873}"
        }
      }
    },
    {
      "name": "Chat — Hotels Query",
      "request": {
        "method": "POST",
        "url": "http://localhost:8000/api/chat",
        "header": [{ "key": "Content-Type", "value": "application/json" }],
        "body": {
          "mode": "raw",
          "raw": "{\"query\": \"Find nearby hotels\", \"city\": \"Jaipur\", \"latitude\": 26.9124, \"longitude\": 75.7873}"
        }
      }
    },
    {
      "name": "Places Service — Direct Hotels",
      "request": {
        "method": "GET",
        "url": "http://localhost:8002/hotels?city=Jaipur&latitude=26.9124&longitude=75.7873"
      }
    },
    {
      "name": "Places Service — Direct Restaurants",
      "request": {
        "method": "GET",
        "url": "http://localhost:8002/restaurants?city=Jaipur&latitude=26.9124&longitude=75.7873&keyword=indian"
      }
    }
  ]
}
```

---

## 20. LOGGING STRATEGY

Each microservice has its own logger. Log entries include the service name so aggregated logs are easy to trace.

```
[weather-service]   INFO  | GET /weather?city=Jaipur → 200 OK
[places-service]    INFO  | SearchPlaceIndexForPosition: 8 results returned
[chat-service]      INFO  | [abc-123] agent_node: 3 messages in state
[chat-service]      INFO  | [abc-123] Routing to tool_node. Tools: ['hotel_tool']
[chat-service]      INFO  | [abc-123] Starting LangGraph run for: 'Find hotels'
[chat-service]      ERROR | hotel_tool HTTP error: 502 — Places Service unreachable
```

### Log Level Usage

| Level | When Used |
|---|---|
| `INFO` | Normal operations: request received, tool called, service started |
| `WARNING` | Non-critical issues: JSON parse fallback, empty results from Amazon |
| `ERROR` | API failures, connection errors, unexpected exceptions (`exc_info=True`) |
| `DEBUG` | Set `LOG_LEVEL=DEBUG` locally for full message content |

---

## 21. CLEAN ARCHITECTURE RULES

### Microservice Boundary Rules (NEVER Cross These)

```
Frontend      → talks ONLY to Chat Service (no direct calls to Weather or Places)
Chat Service  → tools make HTTP calls to Weather Service and Places Service
              → does NOT call Amazon Location Service or OpenWeather directly
Weather Service → calls ONLY OpenWeather API
Places Service  → calls ONLY Amazon Location Service
              → does NOT import LangChain/LangGraph
```

### Layer Responsibilities Within Each Service

```
routes/   → ONLY: receive HTTP, validate input, call service/agent, return HTTP response
agents/   → ONLY: LangGraph graph logic, routing decisions, response parsing (chat-service only)
tools/    → ONLY: @tool wrappers that make HTTP calls to sibling services, return JSON strings
services/ → ONLY: external API HTTP calls or AWS SDK calls, data mapping to Pydantic models
models/   → ONLY: Pydantic schemas — no logic
utils/    → ONLY: shared utilities — logger, helpers
```

### Naming Conventions

```
Files:           snake_case          amazon_places_service.py, weather_tool.py
Classes:         PascalCase          AmazonPlacesService, MasterAgent, WeatherService
Functions:       snake_case          search_hotels(), get_weather(), _agent_node()
Constants:       UPPER_SNAKE_CASE    BASE_URL, SYSTEM_PROMPT, PLACES_SERVICE_URL
Private:         _prefix             _agent_node(), _should_continue(), _search_nearby()
Streamlit:       snake_case          render_weather_card(), render_hotel_list()
```

### Rules for Tools (in Chat Service)

1. Tools NEVER raise exceptions — always return JSON with `{"error": "..."}` on failure
2. Tools NEVER import from `api/` or `agents/` — only `httpx`, `os`, `json`, `utils/`
3. Tools are synchronous (`@tool` decorator) — use `httpx.Client` (sync), not `httpx.AsyncClient`
4. Tool docstrings are critical — the LLM reads them to decide when to call the tool
5. Tools call sibling microservices via HTTP — never call external APIs directly

### Rules for Services

1. Services are pure HTTP/SDK clients — no LangChain/LangGraph imports
2. Services raise exceptions (unlike tools) — let callers handle
3. One service per external API — `amazon_places_service.py` for Amazon, `weather_service.py` for OpenWeather
4. `AmazonPlacesService` uses synchronous `boto3` (not async) — boto3 has no native async support

---

## 22. README.md TEMPLATE

````markdown
# AI Travel Assistant

An AI-powered travel assistant using LangGraph + Groq that helps users find hotels,
restaurants, and weather through natural language queries.

## Tech Stack

- **Frontend**: Streamlit
- **AI Agent**: LangGraph, LangChain, Groq (LLaMA 3.3 70B)
- **Architecture**: Microservices (Chat Service, Weather Service, Places Service)
- **Places API**: Amazon Location Service
- **Weather API**: OpenWeather API
- **Storage**: JSON files
- **Deployment**: Docker, AWS EC2

## Services

| Service | Port | Role |
|---|---|---|
| Chat Service | 8000 | LangGraph agent orchestration |
| Weather Service | 8001 | OpenWeather API wrapper |
| Places Service | 8002 | Amazon Location Service wrapper |
| Streamlit Frontend | 8501 | Chat UI |

## Local Setup

### Prerequisites
- Python 3.11+
- AWS account with Amazon Location Service Place Index created
- API keys for Groq and OpenWeather

### 1. Clone
```bash
git clone https://github.com/YOUR_USERNAME/travel-assistant.git
cd travel-assistant
```

### 2. Set Up Each Service
```bash
# Repeat for each: chat-service, weather-service, places-service, frontend
cd services/chat-service
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your keys
```

### 3. Run All Services
```bash
# Terminal 1
cd services/weather-service && uvicorn main:app --reload --port 8001

# Terminal 2
cd services/places-service && uvicorn main:app --reload --port 8002

# Terminal 3
cd services/chat-service && uvicorn main:app --reload --port 8000

# Terminal 4
cd frontend && streamlit run app.py --server.port 8501
```

## Docker (All Services at Once)
```bash
docker compose build
docker compose up -d
```

## Environment Variables

| Variable | Service | Description |
|---|---|---|
| `GROQ_API_KEY` | chat-service | From https://console.groq.com |
| `GROQ_MODEL` | chat-service | `llama-3.3-70b-versatile` |
| `WEATHER_SERVICE_URL` | chat-service | URL of Weather Service |
| `PLACES_SERVICE_URL` | chat-service | URL of Places Service |
| `OPENWEATHER_API_KEY` | weather-service | From openweathermap.org |
| `AWS_REGION` | places-service | e.g. `us-east-1` |
| `AWS_ACCESS_KEY_ID` | places-service | From AWS IAM (or use EC2 role) |
| `AWS_SECRET_ACCESS_KEY` | places-service | From AWS IAM (or use EC2 role) |
| `AMAZON_PLACE_INDEX_NAME` | places-service | Name of your Place Index in AWS |
| `CHAT_SERVICE_URL` | frontend | URL of Chat Service |

## Example Queries

- "What's the weather today?"
- "Find nearby hotels"
- "Best restaurants near me"
- "Find restaurants near my hotel" ← multi-step LangGraph chain
- "Find indian restaurants within 1km"
````

---

*Document Version: 2.0 | Stack: FastAPI (Microservices) + LangGraph + Groq + Streamlit + Amazon Location Service | Updated from v1.0*
