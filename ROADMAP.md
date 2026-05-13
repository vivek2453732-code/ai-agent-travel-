# ROADMAP — AI Travel Assistant

## Milestone 1: Working Travel Assistant (Current)

---

### Phase 1: Project Foundation & Environment Setup
**Goal:** Create the complete project structure, virtual environment, and all configuration files.

**Plans:**
1. Create directory structure for all services
2. Create requirements.txt for each service
3. Create .env.example files for each service
4. Create logger utility for each service
5. Create __init__.py files

**UAT:**
- [ ] All directories exist as per folder structure spec
- [ ] Each service has its own requirements.txt
- [ ] .env.example files present for all 4 services

---

### Phase 2: Weather Service
**Goal:** Standalone FastAPI microservice wrapping OpenWeather API.

**Plans:**
1. Create weather-service/main.py (FastAPI app)
2. Create weather_service.py (OpenWeather HTTP client)
3. Create weather route (GET /weather)
4. Create response models

**UAT:**
- [ ] GET /health returns 200
- [ ] GET /weather?city=Jaipur returns WeatherData JSON
- [ ] Invalid city returns 502

---

### Phase 3: Places Service
**Goal:** Standalone FastAPI microservice wrapping Amazon Location Service.

**Plans:**
1. Create places-service/main.py
2. Create amazon_places_service.py (boto3 integration)
3. Create hotels route (GET /hotels)
4. Create restaurants route (GET /restaurants)
5. Create response models

**UAT:**
- [ ] GET /health returns 200
- [ ] GET /hotels?city=Jaipur&latitude=26.9124&longitude=75.7873 returns hotel list
- [ ] GET /restaurants with keyword param returns filtered results
- [ ] Coordinate flip [lon,lat] → (lat,lon) works correctly

---

### Phase 4: Chat Service — Models & Storage
**Goal:** Pydantic models and JSON storage layer for the Chat Service.

**Plans:**
1. Create request_models.py (ChatRequest)
2. Create response_models.py (AgentResponse, WeatherData, HotelData, RestaurantData)
3. Create storage_service.py (initialize, save_search)
4. Create storage/ directory with empty JSON files

**UAT:**
- [ ] ChatRequest validates min_length=1 on query
- [ ] StorageService.initialize_storage() creates JSON files
- [ ] StorageService.save_search() appends to history, keeps last 100

---

### Phase 5: Chat Service — LangGraph Agent
**Goal:** LangGraph master agent with tool chaining.

**Plans:**
1. Create weather_tool.py (@tool — calls Weather Service)
2. Create hotel_tool.py (@tool — calls Places Service)
3. Create restaurant_tool.py (@tool — calls Places Service)
4. Create master_agent.py (LangGraph StateGraph)

**UAT:**
- [ ] Agent correctly routes weather queries to weather_tool
- [ ] Agent correctly routes hotel queries to hotel_tool
- [ ] Multi-step "restaurants near hotel" chains hotel_tool → restaurant_tool
- [ ] Agent returns valid AgentResponse JSON

---

### Phase 6: Chat Service — FastAPI App
**Goal:** FastAPI app wiring — routes, CORS, lifespan.

**Plans:**
1. Create chat-service/main.py (FastAPI app, CORS, lifespan)
2. Create chat route (POST /api/chat)

**UAT:**
- [ ] GET /health returns 200
- [ ] POST /api/chat with valid body returns AgentResponse
- [ ] POST /api/chat with empty query returns 422

---

### Phase 7: Streamlit Frontend
**Goal:** Complete chat UI with structured result cards.

**Plans:**
1. Create frontend/api/travel_api.py (httpx client to Chat Service)
2. Create components/weather_card.py
3. Create components/hotel_card.py
4. Create components/restaurant_card.py
5. Create frontend/app.py (main Streamlit entry point)

**UAT:**
- [ ] Streamlit app loads at localhost:8501
- [ ] Chat input submits queries
- [ ] Weather card renders with icon and metrics
- [ ] Hotel cards render with map links
- [ ] Restaurant cards render with cuisine types

---

### Phase 8: Docker & README
**Goal:** Docker Compose multi-service setup and documentation.

**Plans:**
1. Create Dockerfile for each service
2. Create docker-compose.yml
3. Create README.md
4. Create .gitignore

**UAT:**
- [ ] docker compose build succeeds
- [ ] docker compose up -d starts all 4 services
- [ ] All health endpoints return 200 via Docker

---

## Backlog (Future)

- 999.1: Voice interaction layer
- 999.2: Multi-city trip planning
- 999.3: Booking/reservation integration
- 999.4: Ratings via separate reviews API
- 999.5: Rate limiting (slowapi)
