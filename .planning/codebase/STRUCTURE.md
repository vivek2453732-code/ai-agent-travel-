# Codebase Structure

**Analysis Date:** 2025-05-14

## Directory Layout

```
[project-root]/
├── docker/              # Dockerfiles for each service
├── frontend/            # Streamlit frontend application
│   ├── api/             # API client for backend communication
│   └── components/      # UI components (cards for weather, hotels, etc.)
├── services/            # Microservices
│   ├── chat-service/    # Main agentic orchestrator
│   │   ├── agents/      # LangGraph agent definitions
│   │   ├── api/         # FastAPI routes
│   │   ├── models/      # Pydantic request/response models
│   │   ├── services/    # Business logic (storage, etc.)
│   │   ├── tools/       # LangChain tool implementations
│   │   └── utils/       # Shared utilities (logger)
│   ├── places-service/  # Wrapper for Amazon Location Service
│   └── weather-service/ # Wrapper for OpenWeather API
├── docker-compose.yml   # Multi-container orchestration
└── config.json          # Project configuration (global)
```

## Directory Purposes

**frontend/:**
- Purpose: User interface and presentation logic.
- Contains: Streamlit app, custom CSS, and API interaction code.
- Key files: `app.py`, `api/travel_api.py`.

**services/chat-service/:**
- Purpose: The "brain" of the assistant.
- Contains: LLM integration, agentic workflow logic, and tool orchestration.
- Key files: `agents/master_agent.py`, `tools/weather_tool.py`.

**services/places-service/:**
- Purpose: Provides location-based data (hotels, restaurants).
- Contains: Amazon Location Service V1/V2 integration logic.
- Key files: `services/amazon_places_service.py`.

**services/weather-service/:**
- Purpose: Provides real-time weather information.
- Contains: OpenWeather API integration.
- Key files: `services/weather_service.py`.

## Key File Locations

**Entry Points:**
- `frontend/app.py`: Main UI entry.
- `services/chat-service/main.py`: Main API entry for orchestration.
- `services/weather-service/main.py`: Weather microservice entry.
- `services/places-service/main.py`: Places microservice entry.

**Configuration:**
- `docker-compose.yml`: Defines service dependencies and environment variables.
- `services/*/.env.example`: Template for environment secrets.

**Core Logic:**
- `services/chat-service/agents/master_agent.py`: LangGraph state machine.
- `services/places-service/services/amazon_places_service.py`: AWS Places integration.

## Naming Conventions

**Files:**
- Python files: `snake_case.py`
- Models: `*_models.py`
- Tools: `*_tool.py`

**Directories:**
- Plural names for collections: `agents/`, `tools/`, `services/`.

## Where to Add New Code

**New Agent Skill (Tool):**
1. Define tool in `services/chat-service/tools/`.
2. Register tool in `services/chat-service/agents/master_agent.py`.
3. (Optional) Create a new backend service in `services/` if it requires heavy API integration.

**New UI Feature:**
1. Add component to `frontend/components/`.
2. Integrate into `frontend/app.py`.

**New Backend API:**
1. Define Pydantic models in `models/`.
2. Implement route in `api/routes/`.
3. Add service logic in `services/`.

## Special Directories

**docker/:**
- Purpose: Contains individual Dockerfiles for each microservice.
- Generated: No.
- Committed: Yes.

**services/chat-service/storage/:**
- Purpose: Local file-based JSON storage for search history.
- Generated: Yes (at runtime).
- Committed: No (except `.gitkeep` if present).

---

*Structure analysis: 2025-05-14*
