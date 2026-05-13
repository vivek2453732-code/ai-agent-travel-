# Coding Conventions

**Analysis Date:** 2025-05-13

## Naming Patterns

**Files:**
- `snake_case.py` (e.g., `master_agent.py`, `weather_service.py`)

**Functions:**
- `snake_case` (e.g., `setup_logger`, `send_chat`)

**Variables:**
- `snake_case` (e.g., `allowed_origins`, `session_id`)

**Types:**
- `PascalCase` for classes (e.g., `MasterAgent`, `ChatRequest`, `StorageService`)
- `TypedDict` for complex state objects (e.g., `AgentState` in `services/chat-service/agents/master_agent.py`)

## Code Style

**Formatting:**
- Standard Python (PEP 8) observed.
- No explicit configuration file (like `.flake8` or `pyproject.toml`) found.

**Linting:**
- No explicit linter configuration detected.

## Import Organization

**Order:**
1. Standard library (e.g., `os`, `json`, `uuid`)
2. Third-party packages (e.g., `fastapi`, `pydantic`, `langchain`)
3. Local modules (e.g., `from models.request_models import ChatRequest`)

**Path Aliases:**
- Relative imports are common within services (e.g., `from ..utils.logger import setup_logger`).

## Error Handling

**Patterns:**
- `try...except` blocks in API route handlers.
- Errors are logged with `logger.error(..., exc_info=True)`.
- `HTTPException` is raised to return 500 status code with detail message (e.g., `services/chat-service/api/routes/chat.py`).

## Logging

**Framework:** `logging` (Standard Python)

**Patterns:**
- Custom `setup_logger` utility in `utils/logger.py` for each service.
- Log format: `%(asctime)s | %(levelname)-8s | %(name)s | %(message)s`.
- Log level configurable via `LOG_LEVEL` environment variable (default: `INFO`).

## Comments

**When to Comment:**
- Docstrings are used for major functions and class methods.
- Section dividers used in `frontend/app.py` (e.g., `# ── Page Config ──`).

**JSDoc/TSDoc:**
- Python standard docstrings (triple quotes) used (e.g., `services/chat-service/api/routes/chat.py`).

## Function Design

**Size:** Generally small and focused.

**Parameters:** Type hints are consistently used (e.g., `def setup_logger(name: str) -> logging.Logger`).

**Return Values:** Type hints used for return values.

## Module Design

**Exports:** Implicit.

**Barrel Files:** `__init__.py` files are present in most directories but are generally empty.

---

*Convention analysis: 2025-05-13*
