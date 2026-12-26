from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

def test_health_reports_service():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["service"] == "mamasjo-assist-ai-core"

def test_chat_requires_provider_key_when_not_configured(monkeypatch):
    import app as core
    monkeypatch.setattr(core, "client", None)
    response = client.post("/chat", json={"message": "Halo"})
    assert response.status_code == 503
