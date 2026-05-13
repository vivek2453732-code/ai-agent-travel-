# AI-Powered Travel Assistant

## What This Is

A full-stack AI travel assistant where a user lands in any city and asks natural language questions like:
- "Find nearby restaurants"
- "Suggest hotels near the airport"
- "What's the weather like today?"
- "Find good restaurants near my hotel" ← requires multi-step reasoning

The system uses LangGraph to orchestrate multi-step tool calls, backed by a microservice architecture.

## Core Value

Help travelers instantly get local context (weather, hotels, restaurants) through natural language — no app switching, no searching, just ask.

## Stack

| Layer | Technology |
|---|---|
| AI Agent | LangGraph + Groq (LLaMA 3.3 70B) |
| Backend | FastAPI (3 microservices) |
| Frontend | Streamlit |
| Places | Amazon Location Service |
| Weather | OpenWeather API |
| Storage | JSON files |
| Deployment | Docker + AWS EC2 |

## Architecture

- **Chat Service** (Port 8000) — LangGraph master agent; orchestration brain
- **Weather Service** (Port 8001) — OpenWeather API wrapper
- **Places Service** (Port 8002) — Amazon Location Service wrapper
- **Frontend** (Port 8501) — Streamlit chat UI

## Requirements

### Validated

(None yet — build to validate)

### Active

- [ ] Natural language query understanding via LangGraph + Groq
- [ ] Weather retrieval for current city
- [ ] Hotel search via Amazon Location Service
- [ ] Restaurant search (with optional cuisine filter)
- [ ] Multi-step reasoning ("restaurants near my hotel")
- [ ] Streamlit chat UI with structured result cards
- [ ] JSON search history persistence
- [ ] Microservice architecture with independent services
- [ ] Docker Compose multi-service deployment
- [ ] Clean error handling at all layers

### Out of Scope

- Voice interaction (v2)
- Multi-city planning
- Booking/reservation integration
- Real ratings data (Amazon Location doesn't provide ratings)

## Key Decisions

| Decision | Rationale | Outcome |
|---|---|---|
| Amazon Location Service over Google Places | AWS-native, IAM auth, free tier | — Pending |
| LangGraph for agent | State graph with conditional routing, multi-step tool chaining | — Pending |
| Groq LLaMA 3.3 70B | Fast inference, good tool-calling | — Pending |
| Streamlit frontend | No build step, pure Python, rapid iteration | — Pending |
| JSON storage | Simple, zero-infra, sufficient for MVP | — Pending |
| Microservices | Independent deployment/scaling, clean boundaries | — Pending |

## Evolution

This document evolves at phase transitions and milestone boundaries.

---
*Last updated: 2026-05-13 after initialization*
