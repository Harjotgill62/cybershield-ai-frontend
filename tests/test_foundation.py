from fastapi.testclient import TestClient
from backend.main import app
from database.connection import init_db

def test_health_endpoint():
    init_db()
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["application"] == "CyberShield AI"
    assert body["database"] == "connected"

def test_root_endpoint():
    with TestClient(app) as client:
        response = client.get("/")
    assert response.status_code == 200
    assert response.json()["docs"] == "/docs"
