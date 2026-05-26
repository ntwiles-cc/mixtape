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


def _setup_tape(client, service_id: str = "svc", upstream=None):
    client.post("/api/services", json={"id": service_id, "name": "Svc", "upstream": upstream})
    ep = client.post(
        f"/api/services/{service_id}/endpoints",
        json={"method": "GET", "pattern": "/hello"},
    ).json()
    tape = client.post(
        f"/api/services/{service_id}/endpoints/{ep['id']}/tapes",
        json={"status": 200, "body": {"msg": "hello"}},
    ).json()
    client.put(
        f"/api/services/{service_id}/endpoints/{ep['id']}/default-tape",
        params={"tape_id": tape["id"]},
    )
    return ep["id"], tape["id"]


def test_proxy_serves_default_tape(client):
    _setup_tape(client)
    resp = client.get("/proxy/svc/hello")
    assert resp.status_code == 200
    assert resp.json() == {"msg": "hello"}


def test_proxy_unknown_service_returns_404(client):
    assert client.get("/proxy/nosvc/anything").status_code == 404


def test_proxy_no_tape_no_upstream_returns_503(client):
    client.post("/api/services", json={"id": "bare", "name": "Bare"})
    assert client.get("/proxy/bare/unknown").status_code == 503


def test_proxy_creates_pending_on_unrecognized_path(client):
    client.post("/api/services", json={"id": "svc2", "name": "Svc2"})
    client.get("/proxy/svc2/unknown-path")
    pending = client.get("/api/pending").json()
    assert any(p["raw_path"] == "/unknown-path" for p in pending)
