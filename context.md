# context.md — AI Travel Assistant Project Context

## Project Summary

Full-stack AI travel assistant using LangGraph + Groq (LLaMA 3.3 70B) in a microservice architecture. Users ask natural language questions about their current city (hotels, restaurants, weather) and get structured results via a Streamlit chat UI.

## Architecture

```
Streamlit (8501) → Chat Service (8000) → Weather Service (8001)
                                        → Places Service (8002)
```

- **Chat Service**: LangGraph master agent. Routes queries to tools. Returns structured AgentResponse.
- **Weather Service**: FastAPI wrapping OpenWeather API.
- **Places Service**: FastAPI wrapping Amazon Location Service (boto3).
- **Frontend**: Streamlit chat UI, calls Chat Service only.

## Key Technical Decisions

| Decision | Detail |
|---|---|
| LangGraph version | 1.2.0 (latest; original plan pinned 0.1.19 — incompatible with modern langchain-core) |
| langchain-core | 1.4.0 |
| langchain-groq | 1.1.2 |
| FastAPI | 0.136.1 |
| Single shared venv | `d:\travel_agent\venv\` — all services share one virtualenv |
| Amazon Location Service | boto3 client; uses [lon, lat] GeoJSON order (flipped to lat, lon in code) |
| JSON storage | `services/chat-service/storage/search_history.json` — last 100 searches |
| Agent tools | Synchronous httpx.Client (LangChain tools are sync; uses httpx not asyncio) |

## Environment Variables

Each service has a `.env.example` file at its root. Copy to `.env` and fill in real keys:

| Service | Key | Source |
|---|---|---|
| chat-service | `GROQ_API_KEY` | https://console.groq.com |
| chat-service | `WEATHER_SERVICE_URL` | `http://localhost:8001` |
| chat-service | `PLACES_SERVICE_URL` | `http://localhost:8002` |
| weather-service | `OPENWEATHER_API_KEY` | https://openweathermap.org/api |
| places-service | `AWS_ACCESS_KEY_ID` | AWS IAM |
| places-service | `AWS_SECRET_ACCESS_KEY` | AWS IAM |
| places-service | `AMAZON_PLACE_INDEX_NAME` | Create in AWS Console → Location Service |
| frontend | `CHAT_SERVICE_URL` | `http://localhost:8000` |

## How to Run

```powershell
# Activate venv (once)
.\venv\Scripts\Activate.ps1

# Terminal 1 — Weather Service
cd services/weather-service
uvicorn main:app --reload --port 8001

# Terminal 2 — Places Service
cd services/places-service
uvicorn main:app --reload --port 8002

# Terminal 3 — Chat Service
cd services/chat-service
uvicorn main:app --reload --port 8000

# Terminal 4 — Frontend
cd frontend
streamlit run app.py --server.port 8501
```

## Clean Architecture Rules

- Frontend → Chat Service ONLY (never directly to Weather/Places)
- Tools NEVER raise exceptions — return `{"error": "..."}` JSON
- Services raise exceptions — routes convert to HTTPException
- Amazon Location uses [lon, lat] order; code flips to (lat, lon)

## Files Created

```
services/
  chat-service/          main.py, agents/master_agent.py, tools/*.py, models/*.py, services/storage_service.py
  weather-service/       main.py, services/weather_service.py, api/routes/weather.py, models/response_models.py
  places-service/        main.py, services/amazon_places_service.py, api/routes/hotels.py, api/routes/restaurants.py
frontend/               app.py, api/travel_api.py, components/*.py
docker/                 Dockerfile.* x4
docker-compose.yml
.gitignore
.planning/              PROJECT.md, REQUIREMENTS.md, ROADMAP.md, STATE.md, config.json
context.md              (this file)
progress.md
```
