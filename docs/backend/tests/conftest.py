
import pytest

from fastapi.testclient import TestClient
from app.main import app
from app.core.config import settings


@pytest.fixture
def client():

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def customer_headers(client):

    response = client.post(
        "/api/auth/login",
        data={
            "username": settings.TEST_CUSTOMER_EMAIL,
            "password": settings.TEST_CUSTOMER_PASSWORD
        }
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}"
    }


@pytest.fixture
def partner_headers(client):

    response = client.post(
        "/api/auth/login",
        data={
            "username": settings.TEST_PARTNER_EMAIL,
            "password": settings.TEST_PARTNER_PASSWORD
        }
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}"
    }
