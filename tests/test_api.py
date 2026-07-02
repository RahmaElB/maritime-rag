"""
Integration tests for the API endpoints.
These mock the vector store and RAG engine to test HTTP layer only.
"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock, patch

from app.main import app
from app.models.schemas import QueryResponse, SourceChunk, IngestResponse, HealthResponse


@pytest.fixture
def client():
    return TestClient(app)


def test_root_endpoint(client):
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["service"] == "MaritimeRAG"
    assert "docs" in data


def test_health_endpoint_mocked(client):
    mock_store = MagicMock()
    mock_store.count = 42

    with patch("app.api.routes.get_vector_store", return_value=mock_store):
        response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"


def test_query_validation_too_short(client):
    response = client.post("/api/v1/query", json={"question": "hi"})
    assert response.status_code == 422


def test_query_validation_missing_field(client):
    response = client.post("/api/v1/query", json={})
    assert response.status_code == 422
