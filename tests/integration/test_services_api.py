import pytest
from fastapi.testclient import TestClient

from main import create_app
from mixtape.core.config import settings


@pytest.fixture(autouse=True)
def temp_data_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "data_dir", str(tmp_path))


@pytest.fixture
def client():
    return TestClient(create_app())


def test_create_and_list_service(client):
    resp = client.post("/api/services", json={"id": "payments", "name": "Payments"})
    assert resp.status_code == 201
    assert resp.json()["id"] == "payments"

    resp = client.get("/api/services")
    assert resp.status_code == 200
    assert any(s["id"] == "payments" for s in resp.json())


def test_get_service_not_found(client):
    assert client.get("/api/services/nonexistent").status_code == 404


def test_update_service(client):
    client.post("/api/services", json={"id": "svc1", "name": "Old"})
    resp = client.put("/api/services/svc1", json={"name": "New"})
    assert resp.status_code == 200
    assert resp.json()["name"] == "New"


def test_delete_service(client):
    client.post("/api/services", json={"id": "del", "name": "Del"})
    assert client.delete("/api/services/del").status_code == 204
    assert client.get("/api/services/del").status_code == 404


def test_duplicate_service_returns_409(client):
    client.post("/api/services", json={"id": "dup", "name": "Dup"})
    resp = client.post("/api/services", json={"id": "dup", "name": "Dup"})
    assert resp.status_code == 409
