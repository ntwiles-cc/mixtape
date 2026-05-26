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


def test_create_log(client):
    resp = client.post("/api/logs", json={"level": "info", "message": "hello"})
    assert resp.status_code == 201
    data = resp.json()
    assert data["level"] == "info"
    assert data["message"] == "hello"
    assert "id" in data
    assert "timestamp" in data


def test_create_log_with_service_and_metadata(client):
    resp = client.post(
        "/api/logs",
        json={"level": "error", "message": "boom", "service": "payments", "metadata": {"code": 500}},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["service"] == "payments"
    assert data["metadata"] == {"code": 500}


def test_invalid_level_returns_422(client):
    resp = client.post("/api/logs", json={"level": "debug", "message": "x"})
    assert resp.status_code == 422


def test_list_logs(client):
    client.post("/api/logs", json={"level": "info", "message": "a"})
    client.post("/api/logs", json={"level": "warn", "message": "b"})
    resp = client.get("/api/logs")
    assert resp.status_code == 200
    assert len(resp.json()) == 2


def test_list_logs_filter_by_level(client):
    client.post("/api/logs", json={"level": "info", "message": "a"})
    client.post("/api/logs", json={"level": "error", "message": "b"})
    resp = client.get("/api/logs", params={"level": "info"})
    assert resp.status_code == 200
    results = resp.json()
    assert len(results) == 1
    assert results[0]["level"] == "info"


def test_list_logs_filter_by_service(client):
    client.post("/api/logs", json={"level": "info", "message": "a", "service": "svc1"})
    client.post("/api/logs", json={"level": "info", "message": "b", "service": "svc2"})
    resp = client.get("/api/logs", params={"service": "svc1"})
    assert resp.status_code == 200
    results = resp.json()
    assert len(results) == 1
    assert results[0]["service"] == "svc1"


def test_get_log(client):
    created = client.post("/api/logs", json={"level": "success", "message": "done"}).json()
    resp = client.get(f"/api/logs/{created['id']}")
    assert resp.status_code == 200
    assert resp.json()["id"] == created["id"]


def test_get_log_not_found(client):
    assert client.get("/api/logs/nonexistent").status_code == 404


def test_delete_log(client):
    created = client.post("/api/logs", json={"level": "warn", "message": "tmp"}).json()
    assert client.delete(f"/api/logs/{created['id']}").status_code == 204
    assert client.get(f"/api/logs/{created['id']}").status_code == 404


def test_delete_log_not_found(client):
    assert client.delete("/api/logs/nonexistent").status_code == 404


def test_clear_all_logs(client):
    client.post("/api/logs", json={"level": "info", "message": "a"})
    client.post("/api/logs", json={"level": "error", "message": "b"})
    assert client.delete("/api/logs").status_code == 204
    assert client.get("/api/logs").json() == []


def test_clear_logs_filter_by_level(client):
    client.post("/api/logs", json={"level": "info", "message": "keep"})
    client.post("/api/logs", json={"level": "error", "message": "remove"})
    assert client.delete("/api/logs", params={"level": "error"}).status_code == 204
    remaining = client.get("/api/logs").json()
    assert len(remaining) == 1
    assert remaining[0]["level"] == "info"


def test_clear_logs_filter_by_service(client):
    client.post("/api/logs", json={"level": "info", "message": "a", "service": "svc1"})
    client.post("/api/logs", json={"level": "info", "message": "b", "service": "svc2"})
    assert client.delete("/api/logs", params={"service": "svc1"}).status_code == 204
    remaining = client.get("/api/logs").json()
    assert len(remaining) == 1
    assert remaining[0]["service"] == "svc2"


def test_logs_sorted_newest_first(client):
    client.post("/api/logs", json={"level": "info", "message": "first"})
    client.post("/api/logs", json={"level": "info", "message": "second"})
    logs = client.get("/api/logs").json()
    assert logs[0]["message"] == "second"
