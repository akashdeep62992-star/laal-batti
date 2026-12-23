from fastapi.testclient import TestClient

import app as webapp

client = TestClient(webapp.app)


def test_health():
    r = client.get("/api/health")
    assert r.status_code == 200 and r.json()["ok"] is True


def test_home_page():
    assert "Laal Batti" in client.get("/").text


def test_bad_link_is_400(monkeypatch):
    r = client.post("/api/analyze", json={"url": "https://example.com/not-a-pr"})
    assert r.status_code == 400 and "github.com" in r.json()["detail"]


def test_unknown_sample_is_404():
    assert client.get("/api/samples/nope").status_code == 404
    assert client.get("/api/samples/..%2Fapp").status_code == 404


def test_every_sample_replays():
    for s in client.get("/api/samples").json():
        r = client.get(f"/api/samples/{s['id']}")
        assert r.status_code == 200
        job = r.json()["jobs"][0]
        assert job["verdict"] and job["explain"]["what"]
