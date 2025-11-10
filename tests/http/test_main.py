"""Tests for FastAPI main application."""

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client() -> TestClient:
    """Create a test client."""
    import sys
    from pathlib import Path

    # Add http directory to path
    http_dir = Path(__file__).parent.parent.parent / "http"
    sys.path.insert(0, str(http_dir))

    from app.main import app

    return TestClient(app)


def test_root_endpoint(client: TestClient) -> None:
    """Test the root endpoint returns application info."""
    response = client.get("/")
    assert response.status_code == 200

    data = response.json()
    assert "name" in data
    assert "version" in data
    assert "status" in data
    assert data["status"] == "running"


def test_health_endpoint(client: TestClient) -> None:
    """Test the health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "healthy"


def test_models_endpoint(client: TestClient) -> None:
    """Test the models listing endpoint."""
    response = client.get("/v1/models")
    assert response.status_code == 200

    data = response.json()
    assert "data" in data
    assert isinstance(data["data"], list)
    assert len(data["data"]) > 0


def test_chat_completions_endpoint_structure(client: TestClient) -> None:
    """Test the chat completions endpoint accepts OpenAI-compatible requests."""
    # Test that the endpoint accepts the correct request structure
    # This doesn't make actual API calls, just validates the endpoint structure
    request_data = {
        "model": "gpt-4o-mini",
        "messages": [{"role": "user", "content": "Hello"}],
        "temperature": 0.7,
        "stream": False,
    }

    # This will fail if API keys aren't set, but that's expected in CI
    # The important part is that the endpoint accepts the correct structure
    response = client.post("/v1/chat/completions", json=request_data)

    # Should either succeed (if API keys are set) or fail with 500 (if not)
    # But not 422 (validation error) or 404 (not found)
    assert response.status_code in [200, 500]

    if response.status_code == 200:
        # If successful, verify OpenAI-compatible response structure
        data = response.json()
        assert "id" in data
        assert "object" in data
        assert data["object"] == "chat.completion"
        assert "created" in data
        assert "model" in data
        assert "choices" in data
        assert isinstance(data["choices"], list)
        assert len(data["choices"]) > 0
        assert "usage" in data
