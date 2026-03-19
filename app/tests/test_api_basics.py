from fastapi.testclient import TestClient
from app.main import app


def test_health_and_docs():
    client = TestClient(app)
    assert client.get("/health").status_code == 200
    assert client.get("/docs").status_code == 200


def test_feed_endpoint_exists():
    client = TestClient(app)
    resp = client.get("/feed")
    assert resp.status_code in (200, 500)
