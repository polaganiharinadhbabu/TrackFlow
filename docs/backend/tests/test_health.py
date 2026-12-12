from fastapi.testclient import TestClient

from app.main import app


def test_home():
    with TestClient(app) as client:
        response = client.get("/")

        assert response.status_code == 200


def test_health():
    with TestClient(app) as client:
        response = client.get("/health")

        assert response.status_code == 200


def test_database_health():
    with TestClient(app) as client:
        response = client.get("/health/database")

        assert response.status_code == 200

        data = response.json()

        assert data["postgresql"] == "connected"
        assert data["mongodb"] == "connected"