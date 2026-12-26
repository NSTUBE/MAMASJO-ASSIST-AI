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

def test_device_control_fails_closed_without_token(monkeypatch):
    import app as core
    monkeypatch.setenv("MAMASJO_API_TOKEN", "")
    response = client.post("/device/command", json={"action":"open_app","target":"notepad"})
    assert response.status_code == 503

def test_device_control_rejects_unknown_app(monkeypatch):
    import app as core
    monkeypatch.setenv("MAMASJO_API_TOKEN", "test-token")
    response = client.post("/device/command", headers={"Authorization":"Bearer test-token"},
                           json={"action":"open_app","target":"powershell"})
    assert response.status_code == 400

def test_device_control_rejects_dangerous_url(monkeypatch):
    import app as core
    monkeypatch.setenv("MAMASJO_API_TOKEN", "test-token")
    response = client.post("/device/command", headers={"Authorization":"Bearer test-token"},
                           json={"action":"open_url","target":"file:///C:/Windows"})
    assert response.status_code == 400
