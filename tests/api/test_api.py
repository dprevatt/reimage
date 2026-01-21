import pytest
from fastapi.testclient import TestClient

from reimage.api.main import app


client = TestClient(app)


def test_api_health():
    """API health endpoint."""
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_api_version():
    """API returns version."""
    response = client.get("/version")

    assert response.status_code == 200
    assert "version" in response.json()
