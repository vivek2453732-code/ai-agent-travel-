# REQUIREMENTS — AI Travel Assistant

## Functional Requirements

### FR-1: Natural Language Query Understanding
- User types plain English: "Find nearby restaurants", "What's the weather?"
- LangGraph agent interprets intent and routes to correct tools
- Multi-step queries supported: "restaurants near my hotel" → hotel_tool → restaurant_tool

### FR-2: Weather Information
- Get current weather by city name or coordinates
- Return: temperature, feels_like, description, humidity, wind_speed, weather icon

### FR-3: Hotel Search
- Search hotels near given coordinates via Amazon Location Service
- Return: name, address, place_id, coordinates
- Category filter: "Hotel and Motel"

### FR-4: Restaurant Search
- Search restaurants near given coordinates
- Support cuisine keyword filter (e.g., "indian", "chinese")
- Return: name, address, cuisine_types, coordinates

### FR-5: Multi-Step Agent Reasoning
- Agent can chain: find hotel → use hotel coords → find restaurants near hotel
- LangGraph recursion_limit=10 prevents infinite loops

### FR-6: Chat UI
- Streamlit chat interface with message history
- Structured result cards: weather card, hotel cards, restaurant cards
- Quick-action suggestion buttons
- City + coordinates pre-configured (default: Jaipur)

### FR-7: Search History Persistence
- Every query saved to `storage/search_history.json`
- Last 100 searches retained

## Non-Functional Requirements

### NFR-1: Architecture
- Microservice boundaries strictly enforced
- Frontend → Chat Service only
- Chat Service tools → Weather/Places Services only
- Each service independently deployable

### NFR-2: Error Handling
- Tools NEVER raise exceptions; return `{"error": "..."}` JSON
- Services raise exceptions; callers (routes) convert to HTTPException
- Streamlit shows error message inline in chat on failure

### NFR-3: Security
- API keys via .env files only (never hardcoded)
- CORS restricted to Streamlit frontend origin
- Pydantic validation on all inputs (min_length, max_length)

### NFR-4: Performance
- Weather/Places Service timeout: 10 seconds
- Chat Service (Streamlit) timeout: 30 seconds
- LangGraph recursion limit: 10 steps

## API Contracts

### Chat Service — POST /api/chat
**Request:**
```json
{
  "query": "Find nearby restaurants",
  "city": "Jaipur",
  "latitude": 26.9124,
  "longitude": 75.7873,
  "session_id": "optional-uuid"
}
```
**Response:** AgentResponse with message, intent, tools_used, weather?, hotels?, restaurants?

### Weather Service — GET /weather
**Params:** `city`, `latitude?`, `longitude?`
**Response:** WeatherData

### Places Service — GET /hotels
**Params:** `city`, `latitude`, `longitude`, `radius?`
**Response:** List[HotelData]

### Places Service — GET /restaurants
**Params:** `city`, `latitude`, `longitude`, `radius?`, `keyword?`
**Response:** List[RestaurantData]
