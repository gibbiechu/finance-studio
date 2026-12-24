import csv
import io

import pytest
from fastapi.testclient import TestClient

import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(app, "runs", tmp_path)
    return TestClient(app.app)


@pytest.mark.parametrize("key", list(app.specs))
def test_export(client, key):
    r = client.post("/api/run/" + key, json={})
    assert r.status_code == 200
    data = r.json()
    uid = data["id"]
    assert data == client.post("/api/run/" + key, json=data["inputs"]).json()
    assert client.get("/api/history").json()[0]["id"] == uid
    url = "/api/results/" + uid
    assert client.get(url).json() == data
    assert len(
        list(csv.DictReader(io.StringIO(client.get(url + "?fmt=csv").text)))
    ) == len(data["rows"])
    if key == "thesis":
        assert "$226.27" in client.get("/api/pitch/" + uid).text


@pytest.mark.parametrize(
    "key,p",
    [
        ("pairs", {"stop": 2}),
        ("merger", {"stock": 100}),
        ("lbo", {"entry": 5, "leverage": 8}),
        ("book", {"events": "CANCEL XYZ"}),
        ("monte", {"paths": 500000}),
        ("rates", {"window": 50.5}),
        ("options", {"side": "other"}),
        ("dcf", {"unknown": 1}),
    ],
)
def test_invalid(client, key, p):
    assert client.post("/api/run/" + key, json=p).status_code == 422
    assert not client.get("/api/history").json()


def test_local(client):
    assert client.get("/api/results/missing").status_code == 404
    assert (
        client.post(
            "/api/run/dcf", headers={"origin": "https://example.org"}, json={}
        ).status_code
        == 403
    )
    assert client.post("/api/run/dcf", content="{}").status_code == 415
    assert client.get("/", headers={"host": "bad.example"}).status_code == 400


@pytest.mark.parametrize("key", list(app.specs))
def test_walkthrough(client, key):
    r = client.get("/guides/" + key)
    assert r.status_code == 200 and "<article" in r.text and "<h1>" in r.text


def test_receipt_reloads_and_pitch_changes(client):
    before = client.post("/api/run/thesis", json={}).json()
    after = client.post("/api/run/thesis", json={"wacc": 7}).json()
    assert before["id"] != after["id"]
    assert "$311.79" in client.get("/api/pitch/" + after["id"]).text
    assert client.get("/api/results/" + before["id"]).json()["inputs"]["wacc"] == 8.5
