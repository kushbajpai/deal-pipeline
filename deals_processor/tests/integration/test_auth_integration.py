"""Integration tests for registration, login, tokens and access control."""

PASSWORD = "SecurePassword123!"


def test_health_check(client, base_url):
    response = client.get(f"{base_url}/health")
    assert response.status_code == 200
    assert "status" in response.json()


def test_user_registration(tokens):
    assert "access_token" in tokens
    assert "refresh_token" in tokens
    assert "user" in tokens


def test_user_login(client, tokens):
    response = client.post("/auth/login", json={"email": "analyst@example.com", "password": PASSWORD})
    assert response.status_code == 200
    assert "access_token" in response.json()


def test_get_current_user(client, auth_headers):
    response = client.get("/auth/me", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "analyst@example.com"
    assert "id" in data


def test_refresh_token(client, tokens):
    response = client.post("/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert response.status_code == 200
    assert "access_token" in response.json()


def test_unauthorized_access(client):
    assert client.get("/auth/me").status_code in (401, 403)


def test_invalid_credentials(client, tokens):
    response = client.post("/auth/login", json={"email": "analyst@example.com", "password": "wrong-password"})
    assert response.status_code == 401


def test_duplicate_email(client, tokens):
    response = client.post(
        "/auth/register", json={"email": "analyst@example.com", "password": PASSWORD, "full_name": "Again"}
    )
    assert response.status_code == 409
