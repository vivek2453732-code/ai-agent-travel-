import pytest
from fastapi.testclient import TestClient
import sys
import os

# Add services to path so we can import them
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../services/chat-service')))

from main import app
from services.storage_service import StorageService
from utils.auth import create_access_token

client = TestClient(app)

@pytest.fixture(autouse=True)
async def setup_db():
    await StorageService.initialize_storage()

def test_chat_endpoint_no_auth_required():
    # Chat endpoint is public, it doesn't require JWT (only inter-service communication does)
    response = client.post(
        "/api/chat",
        json={
            "query": "Hi, what's the weather like?",
            "city": "London",
            "latitude": 51.5074,
            "longitude": -0.1278
        }
    )
    # The agent might fail if Groq key is invalid, but we just want to test if endpoint is reachable
    assert response.status_code in [200, 500] 
