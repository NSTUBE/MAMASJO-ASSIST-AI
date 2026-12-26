import os
import subprocess
import webbrowser
from urllib.parse import urlparse
from typing import Literal
from anthropic import Anthropic
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

load_dotenv()
APP_VERSION = "1.1.0"
app = FastAPI(title="MamasJo Assist AI Core API", version=APP_VERSION)
client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY")) if os.getenv("ANTHROPIC_API_KEY") else None

class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=8000)

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)
    history: list[ChatMessage] = Field(default_factory=list, max_length=20)

class DeviceCommand(BaseModel):
    action: Literal["open_app", "open_url"]
    target: str = Field(min_length=1, max_length=2048)

WINDOWS_APPS = {
    "notepad": ["notepad.exe"],
    "calculator": ["calc.exe"],
    "explorer": ["explorer.exe"],
    "paint": ["mspaint.exe"],
    "task_manager": ["taskmgr.exe"],
    "settings": ["cmd", "/c", "start", "", "ms-settings:"],
}

def verify_token(authorization: str | None = Header(default=None)):
    expected = os.getenv("MAMASJO_API_TOKEN", "").strip()
    if expected and authorization != f"Bearer {expected}":
        raise HTTPException(status_code=401, detail="Token API tidak valid.")

def verify_device_token(authorization: str | None = Header(default=None)):
    expected = os.getenv("MAMASJO_API_TOKEN", "").strip()
    if not expected:
        raise HTTPException(status_code=503, detail="Atur MAMASJO_API_TOKEN sebelum mengaktifkan kendali perangkat.")
    if authorization != f"Bearer {expected}":
        raise HTTPException(status_code=401, detail="Token API tidak valid.")

@app.get("/health")
def health():
    return {"ok": True, "service": "mamasjo-assist-ai-core", "version": APP_VERSION,
            "ai_configured": client is not None, "auth_enabled": bool(os.getenv("MAMASJO_API_TOKEN", "").strip()),
            "device_control": True}

@app.post("/chat", dependencies=[Depends(verify_token)])
def chat(payload: ChatRequest):
    if client is None:
        raise HTTPException(status_code=503, detail="ANTHROPIC_API_KEY belum diatur pada server.")
    messages = [{"role": item.role, "content": item.content} for item in payload.history]
    messages.append({"role": "user", "content": payload.message})
    try:
        result = client.messages.create(
            model=os.getenv("MAMASJO_MODEL", "claude-sonnet-5-6"), max_tokens=1600,
            system="You are MamasJo Assist AI, a helpful Indonesian personal assistant. Reply in the user's language, be practical and honest. Never claim to perform actions on a device unless a connected, authorized tool actually performed them. Ask for confirmation before consequential actions.",
            messages=messages)
        reply = "\\n".join(block.text for block in result.content if block.type == "text").strip()
        return {"assistant": "MamasJo Assist AI", "reply": reply, "model": result.model}
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Layanan AI gagal memproses permintaan: {type(exc).__name__}") from exc

@app.post("/device/command", dependencies=[Depends(verify_device_token)])
def device_command(command: DeviceCommand):
    if command.action == "open_app":
        key = command.target.strip().lower()
        if key not in WINDOWS_APPS:
            raise HTTPException(status_code=400, detail="Aplikasi tidak ada dalam daftar aman. Pilihan: notepad, calculator, explorer, paint, task_manager, settings.")
        try:
            subprocess.Popen(WINDOWS_APPS[key], shell=False)
            return {"ok": True, "action": "open_app", "target": key, "message": f"Membuka {key} di Windows."}
        except OSError as exc:
            raise HTTPException(status_code=500, detail=f"Gagal membuka aplikasi: {type(exc).__name__}") from exc
    parsed = urlparse(command.target.strip())
    if parsed.scheme not in ("https", "http") or not parsed.netloc or parsed.username or parsed.password:
        raise HTTPException(status_code=400, detail="URL harus berupa alamat http/https yang valid.")
    webbrowser.open(command.target.strip(), new=2)
    return {"ok": True, "action": "open_url", "target": command.target.strip(), "message": "Meminta Windows membuka alamat web."}
