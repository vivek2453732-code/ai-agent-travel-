# External Integrations

**Analysis Date:** 2025-01-24

## APIs & External Services

**LLM Provider:**
- Groq Cloud - Powered by Llama 3 models (e.g., `llama-3.3-70b-versatile`) for natural language processing and agentic reasoning.
  - SDK/Client: `langchain-groq`
  - Auth: `GROQ_API_KEY`

**Location Services:**
- Amazon Location Service (Places V0) - Used for searching hotels and restaurants nearby.
  - Client: `httpx` (Direct REST API calls)
  - Auth: `AWS_API_KEY` (Key-based authentication)

**Weather Provider:**
- OpenWeather API - Used for fetching real-time weather data for specified cities.
  - Client: `httpx` (Direct REST API calls)
  - Auth: `OPENWEATHER_API_KEY`

## Data Storage

**Databases:**
- None detected. The application uses a file-based storage approach.

**File Storage:**
- Local Filesystem - JSON files are used to persist data.
  - History: `services/chat-service/storage/search_history.json`
  - Favorites: `services/chat-service/storage/favorites.json`

**Caching:**
- None detected.

## Authentication & Identity

**Auth Provider:**
- Custom (Internal) - The services currently do not implement a user authentication layer, relying on API keys for external service access.

## Monitoring & Observability

**Error Tracking:**
- None detected.

**Logs:**
- Standard Python `logging` module. Custom setup in `utils/logger.py` used across all services.

## CI/CD & Deployment

**Hosting:**
- Docker Containerization (intended for any cloud/on-prem host supporting Docker).

**CI Pipeline:**
- Not detected.

## Environment Configuration

**Required env vars:**
- `GROQ_API_KEY`: API key for Groq LLM services.
- `AWS_API_KEY`: API key for Amazon Location Service.
- `OPENWEATHER_API_KEY`: API key for OpenWeather.
- `WEATHER_SERVICE_URL`: URL for the weather microservice.
- `PLACES_SERVICE_URL`: URL for the places microservice.
- `CHAT_SERVICE_URL`: URL for the chat microservice.

**Secrets location:**
- `.env` files (excluded from version control via `.gitignore`).

## Webhooks & Callbacks

**Incoming:**
- None detected.

**Outgoing:**
- None detected.

## Cross-service Communication

**Pattern:**
- Request-Response via HTTP/REST.

**Flows:**
- `frontend` → `chat-service` (`POST /api/chat`)
- `chat-service` → `weather-service` (`GET /weather`)
- `chat-service` → `places-service` (`GET /hotels`, `GET /restaurants`)

---

*Integration audit: 2025-01-24*
