# Codebase Concerns

**Analysis Date:** [YYYY-MM-DD]

## Tech Debt

**Synchronous I/O in Async Routes:**
- Issue: `places-service` uses synchronous `httpx.Client` inside `async` FastAPI routes. This blocks the event loop and degrades performance.
- Files: `services/places-service/services/amazon_places_service.py`, `services/places-service/api/routes/hotels.py`, `services/places-service/api/routes/restaurants.py`
- Impact: Reduced throughput and potential latency spikes under concurrent load.
- Fix approach: Replace `httpx.Client` with `httpx.AsyncClient` and use `await` for all network calls.

**In-memory JSON Storage:**
- Issue: Chat history and favorites are stored in flat JSON files without locking or atomic writes.
- Files: `services/chat-service/services/storage_service.py`
- Impact: High risk of data corruption or loss when multiple requests attempt to write simultaneously.
- Fix approach: Implement file locking or migrate to a lightweight database like SQLite.

**Fragile LLM Response Parsing:**
- Issue: The master agent uses basic string manipulation (`.replace("```json", "")`) to extract JSON from LLM output.
- Files: `services/chat-service/agents/master_agent.py`
- Impact: Agent fails if the LLM includes preamble, suffix, or changes markdown formatting.
- Fix approach: Use `PydanticOutputParser` or LangChain's structured output features (`.with_structured_output`).

**Hardcoded Frontend Configuration:**
- Issue: Default city and coordinates are hardcoded in the frontend.
- Files: `frontend/app.py`
- Impact: Limits the application to Jaipur unless code is modified; prevents dynamic location detection.
- Fix approach: Use browser geolocation or allow users to set their location in the UI.

## Security Considerations

**API Key Exposure:**
- Risk: A functional-looking Amazon Location Service API key is included in the `.env.example` file.
- Files: `services/places-service/.env.example`
- Current mitigation: None.
- Recommendations: Replace the key with a placeholder and rotate the exposed key in the AWS console.

**Error Information Leakage:**
- Risk: Raw exception messages are returned directly to the client in API responses.
- Files: `services/chat-service/api/routes/chat.py`, `services/places-service/api/routes/hotels.py`
- Current mitigation: Logging is performed before raising.
- Recommendations: Return generic error messages to the client while keeping detailed logs on the server.

**Missing Authentication:**
- Risk: Microservices have no authentication layer and are vulnerable if exposed to the public internet.
- Files: All services in `services/`
- Current mitigation: None (CORS is configured but not a security boundary).
- Recommendations: Implement API key or JWT-based authentication between services.

## Performance Bottlenecks

**Sequential Tool Execution:**
- Problem: The agent's current flow may wait for each tool response sequentially before the next LLM step.
- Files: `services/chat-service/agents/master_agent.py`
- Cause: Standard LangGraph tool loop design without explicit parallelism.
- Improvement path: Explore parallel tool calling if independent operations (e.g., fetching weather and hotels simultaneously) are required.

**Inefficient History Management:**
- Problem: Reading and rewriting the entire `search_history.json` file on every request.
- Files: `services/chat-service/services/storage_service.py`
- Cause: Use of flat JSON for append-only data.
- Improvement path: Use a database or a more efficient logging mechanism.

## Fragile Areas

**Master Agent Logic:**
- Files: `services/chat-service/agents/master_agent.py`
- Why fragile: Highly dependent on LLM's ability to follow complex JSON instructions in the `SYSTEM_PROMPT`.
- Safe modification: Use few-shot examples in the prompt to improve formatting reliability.

## Test Coverage Gaps

**Missing Automated Tests:**
- What's not tested: Entire codebase lacks unit, integration, and E2E tests.
- Files: All source files.
- Risk: Regressions can be introduced easily when modifying agent logic or service integration.
- Priority: High

---

*Concerns audit: [YYYY-MM-DD]*
