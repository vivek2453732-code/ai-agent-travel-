<!-- refreshed: 2025-05-14 -->
# Architecture

**Analysis Date:** 2025-05-14

## System Overview

```text
┌─────────────────────────────────────────────────────────────┐
│                      Frontend (Streamlit)                    │
│                    `frontend/app.py`                         │
├──────────────────┬──────────────────┬───────────────────────┤
│   Weather Card   │   Hotel Card     │    Restaurant Card    │
│ `components/`    │ `components/`    │   `components/`       │
└────────┬─────────┴────────┬─────────┴──────────┬────────────┘
         │                  │                     │
         ▼                  ▼                     ▼
┌─────────────────────────────────────────────────────────────┐
│                    Chat Service (FastAPI)                    │
│         `services/chat-service/main.py`                      │
│   (LangGraph Master Agent + Groq LLM Orchestration)          │
└────────┬──────────────────┬────────────────────┬────────────┘
         │                  │                    │
         ▼                  ▼                     ▼
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│ Weather Service │ │  Places Service │ │  Local Storage  │
│ `services/`     │ │  `services/`    │ │  `storage/`     │
└────────┬────────┘ └────────┬────────┘ └─────────────────┘
         │                  │
         ▼                  ▼
┌─────────────────┐ ┌─────────────────┐
│  OpenWeather    │ │ Amazon Location │
│      API        │ │    Service      │
└─────────────────┘ └─────────────────┘
```

## Component Responsibilities

| Component | Responsibility | File |
|-----------|----------------|------|
| Frontend | User interface, chat history, and rendering data cards | `frontend/app.py` |
| Chat Service | Orchestrating LLM, tool selection, and state management | `services/chat-service/main.py` |
| Master Agent | LangGraph-based reasoning and multi-step tool execution | `services/chat-service/agents/master_agent.py` |
| Weather Service | Fetching weather data from OpenWeather API | `services/weather-service/main.py` |
| Places Service | Fetching hotel and restaurant data from Amazon Location Service | `services/places-service/main.py` |

## Pattern Overview

**Overall:** Microservices Architecture with Agentic Orchestration

**Key Characteristics:**
- **Agentic Workflow**: Uses LangGraph to manage stateful tool calling and iterative reasoning.
- **Service Mesh (Simple)**: Services communicate over internal Docker network via HTTP REST APIs.
- **Proxy/Wrapper Services**: Specific services encapsulate external API complexities (Amazon Places, OpenWeather).

## Layers

**UI Layer:**
- Purpose: Provides the chat interface and visualizes travel data.
- Location: `frontend/`
- Contains: Streamlit application and component modules.
- Depends on: Chat Service.

**Orchestration Layer:**
- Purpose: Coordinates between user intent and specialized services.
- Location: `services/chat-service/`
- Contains: LangGraph agents, tool definitions, and API routes.
- Depends on: Weather Service, Places Service, Groq LLM.

**Capability Layer:**
- Purpose: Domain-specific services for weather and location data.
- Location: `services/weather-service/`, `services/places-service/`
- Contains: Wrappers for OpenWeather and Amazon Location Service.

## Data Flow

### Primary Request Path

1. **User Input**: User sends a message via `frontend/app.py`.
2. **API Call**: Frontend calls `/api/chat` on the Chat Service (`services/chat-service/api/routes/chat.py`).
3. **Agent Loop**: `MasterAgent` (`services/chat-service/agents/master_agent.py`) starts a LangGraph loop.
4. **Tool Selection**: LLM (Groq) decides which tools to call based on the query.
5. **Tool Execution**: Tools call internal services (`weather-service`, `places-service`) via HTTP.
6. **Final Response**: Agent formats findings into a structured JSON and returns to Frontend.
7. **Rendering**: Frontend parses JSON and displays appropriate UI cards (`frontend/components/`).

### State Management:
- **Session State**: Managed in Streamlit on the frontend and passed via `session_id`.
- **Search History**: Logged to local JSON files in `services/chat-service/storage/` via `StorageService`.

## Key Abstractions

**Tools:**
- Purpose: Decouples LLM reasoning from actual API calls.
- Examples: `services/chat-service/tools/weather_tool.py`
- Pattern: LangChain `@tool` decorator.

**Agents:**
- Purpose: Encapsulates reasoning logic.
- Examples: `services/chat-service/agents/master_agent.py`
- Pattern: LangGraph `StateGraph`.

## Entry Points

**Frontend Entry:**
- Location: `frontend/app.py`
- Triggers: Streamlit execution (`streamlit run app.py`).
- Responsibilities: Render UI, handle user input, call API.

**Chat API Entry:**
- Location: `services/chat-service/main.py`
- Triggers: HTTP POST to `/api/chat`.
- Responsibilities: Initialize agent and return response.

## Architectural Constraints

- **Threading**: FastAPI handles async requests; LangGraph handles sequential/iterative steps.
- **Global state**: Minimal; primarily session-based in Streamlit.
- **Circular imports**: Avoided by separate `models/` and `utils/` packages in each service.

---

*Architecture analysis: 2025-05-14*
