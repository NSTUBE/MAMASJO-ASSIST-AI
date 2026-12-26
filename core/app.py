import os
from typing import Literal
from anthropic import Anthropic
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

load_dotenv()
APP_VERSION = "1.0.0"
app = FastAPI(title="MamasJo Assist AI Core API", version=APP_VERSION)
client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY")) if os.getenv("ANTHROPIC_API_KEY") else None

class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=8000)

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)
    history: list[ChatMessage] = Field(default_factory=list, max_length=20)

def verify_token(authorization: str | None = Header(default=None)):
    expected = os.getenv("MAMASJO_API_TOKEN", "").strip()
    if expected and authorization != f"Bearer {expected}":
        raise HTTPException(status_code=401, detail="Token API tidak valid.")

@app.get("/health")
def health():
    return {"ok": True, "service": "mamasjo-assist-ai-core", "version": APP_VERSION,
            "ai_configured": client is not None, "auth_enabled": bool(os.getenv("MAMASJO_API_TOKEN", "").strip())}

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
        reply = "\n".join(block.text for block in result.content if block.type == "text").strip()
        return {"assistant": "MamasJo Assist AI", "reply": reply, "model": result.model}
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Layanan AI gagal memproses permintaan: {type(exc).__name__}") from exc
