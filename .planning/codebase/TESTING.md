# Testing Patterns

**Analysis Date:** 2025-05-13

## Test Framework

**Runner:**
- `pytest` (Inferred from `.gitignore`, though no tests currently exist)

**Assertion Library:**
- Standard Python `assert` or `pytest` assertions.

**Run Commands:**
```bash
# Not currently implemented. Recommended commands for future:
pytest              # Run all tests
pytest --watch      # Watch mode
pytest --cov        # Coverage
```

## Test File Organization

**Location:**
- No test files currently present.
- Recommended: `tests/` directory at the root or within each service.

**Naming:**
- Recommended: `test_*.py` or `*_test.py` (Common Python pattern).

**Structure:**
```
[No current structure]
```

## Test Structure

**Suite Organization:**
```python
# Recommended pattern for FastAPI/Streamlit:
def test_example():
    # Arrange
    # Act
    # Assert
    pass
```

**Patterns:**
- No patterns currently established.

## Mocking

**Framework:** `unittest.mock` (Standard) or `pytest-mock`.

**Patterns:**
```python
# No current mocking pattern.
```

**What to Mock:**
- External API calls (OpenWeather, Amazon Location Service).
- Database/Storage interactions.
- LLM (Groq) calls.

**What NOT to Mock:**
- Pure logic functions.
- Pydantic model validations.

## Fixtures and Factories

**Test Data:**
```python
# No current test data patterns.
```

**Location:**
- Recommended: `tests/fixtures/`

## Coverage

**Requirements:** None enforced.

**View Coverage:**
```bash
# Recommended command:
pytest --cov=services --cov=frontend
```

## Test Types

**Unit Tests:**
- Not implemented.

**Integration Tests:**
- Not implemented. Recommended for service-to-service communication.

**E2E Tests:**
- Not implemented. Recommended using `playwright` or `selenium` for Streamlit.

## Common Patterns

**Async Testing:**
- Recommended: `pytest-asyncio` for FastAPI and LangGraph agent testing.

**Error Testing:**
- Recommended: `pytest.raises(Exception)` for error handling validation.

---

*Testing analysis: 2025-05-13*
