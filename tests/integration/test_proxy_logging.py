"""Integration tests verifying that proxy requests produce the correct log entries."""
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


def _setup_tape(client, service_id="svc", status=200, upstream=None):
    client.post("/api/services", json={"id": service_id, "name": "Svc", "upstream": upstream})
    ep = client.post(
        f"/api/services/{service_id}/endpoints",
        json={"method": "GET", "pattern": "/hello"},
    ).json()
    tape = client.post(
        f"/api/services/{service_id}/endpoints/{ep['id']}/tapes",
        json={"status": status, "body": {"msg": "hello"}},
    ).json()
    client.put(
        f"/api/services/{service_id}/endpoints/{ep['id']}/default-tape",
        params={"tape_id": tape["id"]},
    )
    return ep["id"], tape["id"]


def _logs(client, **params):
    return client.get("/api/logs", params=params).json()


# ---------------------------------------------------------------------------
# No service matched
# ---------------------------------------------------------------------------

def test_no_service_logs_error(client):
    client.get("/proxy/ghost/anything")
    logs = _logs(client)
    assert len(logs) == 1
    log = logs[0]
    assert log["level"] == "error"
    assert "ghost" in log["message"]
    assert log["metadata"]["source"] == "error"
    assert log["metadata"]["method"] == "GET"
    assert log["metadata"]["path"] == "/anything"


# ---------------------------------------------------------------------------
# Tape playback
# ---------------------------------------------------------------------------

def test_tape_2xx_logs_success(client):
    _setup_tape(client, status=200)
    client.get("/proxy/svc/hello")
    logs = _logs(client)
    assert len(logs) == 1
    log = logs[0]
    assert log["level"] == "info"
    assert log["metadata"]["source"] == "tape"
    assert log["metadata"]["status"] == 200
    assert log["metadata"]["matched_endpoint"] is True
    assert log["service"] == "svc"


def test_tape_4xx_logs_info(client):
    _setup_tape(client, status=404)
    client.get("/proxy/svc/hello")
    logs = _logs(client)
    assert len(logs) == 1
    log = logs[0]
    assert log["level"] == "info"
    assert log["metadata"]["source"] == "tape"
    assert log["metadata"]["status"] == 404


def test_tape_5xx_logs_info(client):
    _setup_tape(client, status=500)
    client.get("/proxy/svc/hello")
    logs = _logs(client)
    assert len(logs) == 1
    assert logs[0]["level"] == "info"


# ---------------------------------------------------------------------------
# No tape, no upstream (503)
# ---------------------------------------------------------------------------

def test_no_tape_no_upstream_logs_error(client):
    client.post("/api/services", json={"id": "bare", "name": "Bare"})
    client.get("/proxy/bare/unknown")
    logs = _logs(client)
    assert len(logs) == 1
    log = logs[0]
    assert log["level"] == "error"
    assert log["metadata"]["status"] == 503
    assert log["metadata"]["source"] == "error"
    assert log["service"] == "bare"


# ---------------------------------------------------------------------------
# Log metadata fields
# ---------------------------------------------------------------------------

def test_log_includes_method_and_path(client):
    _setup_tape(client)
    client.get("/proxy/svc/hello")
    log = _logs(client)[0]
    assert log["metadata"]["method"] == "GET"
    assert log["metadata"]["path"] == "/hello"


def test_log_message_contains_method_path_status(client):
    _setup_tape(client)
    client.get("/proxy/svc/hello")
    log = _logs(client)[0]
    assert "GET" in log["message"]
    assert "/hello" in log["message"]
    assert "200" in log["message"]


def test_log_service_field_set(client):
    _setup_tape(client)
    client.get("/proxy/svc/hello")
    log = _logs(client)[0]
    assert log["service"] == "svc"


# ---------------------------------------------------------------------------
# Pending endpoint creation
# ---------------------------------------------------------------------------

def test_unmatched_endpoint_no_upstream_logs_error(client):
    client.post("/api/services", json={"id": "svc2", "name": "Svc2"})
    client.get("/proxy/svc2/new-path")
    logs = _logs(client)
    assert len(logs) == 1
    log = logs[0]
    assert log["level"] == "error"
    assert log["metadata"]["source"] == "error"
    assert log["metadata"]["matched_endpoint"] is False


# ---------------------------------------------------------------------------
# Log filtering by service
# ---------------------------------------------------------------------------

def test_logs_filterable_by_service(client):
    _setup_tape(client, service_id="svc")
    client.post("/api/services", json={"id": "other", "name": "Other"})
    client.get("/proxy/svc/hello")
    client.get("/proxy/other/nope")  # 503
    svc_logs = _logs(client, service="svc")
    assert all(l["service"] == "svc" for l in svc_logs)
    assert len(svc_logs) == 1
