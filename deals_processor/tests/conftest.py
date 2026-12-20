"""Test configuration and fixtures.

Every test gets a fresh SQLite file, so tests never touch the local dev database
and never depend on each other.
"""

import pytest
from fastapi.testclient import TestClient

from deals_processor.core import database
from deals_processor.main import create_app


@pytest.fixture
def app(tmp_path, monkeypatch):
    """Fixture: FastAPI app bound to a throwaway database."""
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'test.db'}")
    monkeypatch.setattr(database, "_db_instance", None)
    yield create_app()
    if database._db_instance is not None:
        database._db_instance.close()
    monkeypatch.setattr(database, "_db_instance", None)


@pytest.fixture
def client(app):
    """Fixture: TestClient with startup events run (tables created, demo admin seeded)."""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def base_url():
    """Fixture: prefix of the versioned health endpoints."""
    return "/api/v1"


def _register(client, email, password="SecurePassword123!"):
    response = client.post("/auth/register", json={"email": email, "password": password, "full_name": "Test User"})
    assert response.status_code == 200, response.text
    return response.json()


@pytest.fixture
def tokens(client):
    """Fixture: access and refresh tokens for a freshly registered user."""
    return _register(client, "analyst@example.com")


@pytest.fixture
def auth_headers(tokens):
    """Fixture: Authorization header for a regular user."""
    return {"Authorization": f"Bearer {tokens['access_token']}"}


@pytest.fixture
def admin_headers(client):
    """Fixture: Authorization header for the seeded demo admin."""
    response = client.post("/auth/login", json={"email": "admin@default.com", "password": "admin123"})
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}
