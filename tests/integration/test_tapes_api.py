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


@pytest.fixture
def svc_ep(client):
    client.post("/api/services", json={"id": "svc", "name": "Svc"})
    ep = client.post(
        "/api/services/svc/endpoints",
        json={"method": "GET", "pattern": "/users/*"},
    ).json()
    return "svc", ep["id"]


def test_create_and_list_tape(client, svc_ep):
    svc_id, ep_id = svc_ep
    resp = client.post(
        f"/api/services/{svc_id}/endpoints/{ep_id}/tapes",
        json={"status": 200, "body": {"hello": "world"}},
    )
    assert resp.status_code == 201
    tape_id = resp.json()["id"]

    tapes = client.get(f"/api/services/{svc_id}/endpoints/{ep_id}/tapes").json()
    assert any(t["id"] == tape_id for t in tapes)


def test_delete_tape(client, svc_ep):
    svc_id, ep_id = svc_ep
    tape = client.post(
        f"/api/services/{svc_id}/endpoints/{ep_id}/tapes",
        json={"status": 200, "body": "ok"},
    ).json()
    resp = client.delete(f"/api/services/{svc_id}/endpoints/{ep_id}/tapes/{tape['id']}")
    assert resp.status_code == 204


def test_get_tape_not_found(client, svc_ep):
    svc_id, ep_id = svc_ep
    assert client.get(f"/api/services/{svc_id}/endpoints/{ep_id}/tapes/bogus").status_code == 404
