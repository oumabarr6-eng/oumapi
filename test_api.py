import os, sys
os.environ["OUMAPI_PROVIDER"] = "mock"
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fastapi.testclient import TestClient
from app.main import app

c = TestClient(app)

def test_health():
    r = c.get("/health"); assert r.status_code == 200 and r.json()["status"] == "ok"

def test_chat_mock():
    r = c.post("/v1/chat", headers={"X-API-Key": "oum_demo_key"},
               json={"message": "dunk over a car", "mode": "viral"})
    assert r.status_code == 200 and r.json()["provider"] == "mock"

def test_bad_key():
    r = c.post("/v1/chat", headers={"X-API-Key": "nope"}, json={"message": "hi"})
    assert r.status_code == 401

def test_bad_mode():
    r = c.post("/v1/chat", headers={"X-API-Key": "oum_demo_key"},
               json={"message": "hi", "mode": "nope"})
    assert r.status_code == 400
