# Technology Stack

**Analysis Date:** 2025-01-24

## Languages

**Primary:**
- Python 3.9+ - All services (frontend, chat-service, places-service, weather-service)

**Secondary:**
- Shell/Dockerfile - Infrastructure configuration

## Runtime

**Environment:**
- Docker / Docker Compose

**Package Manager:**
- pip
- Lockfile: missing (requirements.txt only)

## Frameworks

**Core:**
- FastAPI 0.136.1 - REST API framework for backend services (`services/`)
- Streamlit 1.57.0 - Frontend web framework (`frontend/app.py`)
- LangGraph 1.2.0 - Agent orchestration and state management (`services/chat-service/agents/master_agent.py`)

**Testing:**
- Not detected

**Build/Dev:**
- Uvicorn 0.46.0 - ASGI server for FastAPI
- Docker - Containerization platform

## Key Dependencies

**Critical:**
- LangChain 1.3.0 / LangChain-core 1.4.0 - AI agent framework
- LangChain-Groq 1.1.2 - LLM adapter for Groq Cloud
- Pydantic 2.13.4 - Data validation and models

**Infrastructure:**
- HTTPX 0.28.1 - Asynchronous HTTP client for service-to-service and external API communication
- Python-dotenv 1.2.2 - Environment variable management
- Aiofiles 25.1.0 - Asynchronous filesystem operations

## Configuration

**Environment:**
- Configured via `.env` files and Docker environment variables.
- Requires API keys for Groq, AWS Location Service, and OpenWeather.

**Build:**
- `docker-compose.yml`
- `docker/Dockerfile.*`

## Platform Requirements

**Development:**
- Docker and Docker Compose
- Python 3.9+ (if running locally)

**Production:**
- Deployment target: Container-orchestrated environment (e.g., AWS ECS, K8s)

---

*Stack analysis: 2025-01-24*
