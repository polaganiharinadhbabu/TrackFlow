
from app.core.config import settings


def test_customer_login(client):

    response = client.post(
        "/api/auth/login",
        data={
            "username": settings.TEST_CUSTOMER_EMAIL,
            "password": settings.TEST_CUSTOMER_PASSWORD
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_invalid_password(client):

    response = client.post(
        "/api/auth/login",
        data={
            "username": settings.TEST_CUSTOMER_EMAIL,
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 401


def test_invalid_user(client):

    response = client.post(
        "/api/auth/login",
        data={
            "username": "nonexistent-test@example.com",
            "password": "InvalidTestPassword"
        }
    )

    assert response.status_code == 401


def test_missing_token(client):

    response = client.get("/api/auth/me")

    assert response.status_code == 401


def test_invalid_token(client):

    response = client.get(
        "/api/auth/me",
        headers={
            "Authorization": "Bearer invalid_token"
        }
    )

    assert response.status_code == 401


def test_customer_profile(client, customer_headers):

    response = client.get(
        "/api/auth/me",
        headers=customer_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert data["email"] == settings.TEST_CUSTOMER_EMAIL
    assert data["role"] == "customer"
    assert "password_hash" not in data


def test_partner_login(client):

    response = client.post(
        "/api/auth/login",
        data={
            "username": settings.TEST_PARTNER_EMAIL,
            "password": settings.TEST_PARTNER_PASSWORD
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()


def test_customer_admin_access(client, customer_headers):

    response = client.get(
        "/api/admin/users",
        headers=customer_headers
    )

    assert response.status_code == 403
