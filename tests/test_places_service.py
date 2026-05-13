import pytest
from fastapi.testclient import TestClient
import sys
import os

# Add services to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../services/places-service')))

from main import app
from utils.auth import create_access_token

client = TestClient(app)

def test_hotels_endpoint_requires_auth():
    response = client.get("/hotels?city=London&latitude=51.5&longitude=-0.1")
    # Should be 403 Forbidden because no token is provided
    assert response.status_code == 403

def test_hotels_endpoint_with_auth():
    token = create_access_token("test-client")
    response = client.get(
        "/hotels?city=London&latitude=51.5&longitude=-0.1",
        headers={"Authorization": f"Bearer {token}"}
    )
    # Should not be 403. Might be 502 if AWS key is invalid, but auth passes.
    assert response.status_code != 403
