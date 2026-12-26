from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="MamasJo Assist AI Core API", version="0.1.0")


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)


@app.get("/health")
def health():
    return {"ok": True, "service": "mamasjo-assist-ai-core", "version": "0.1.0"}


@app.post("/chat")
def chat(payload: ChatRequest):
    # Placeholder: connect an approved AI provider before production use.
    return {
        "assistant": "MamasJo Assist AI",
        "reply": f"Pesan diterima: {payload.message}",
        "note": "Starter mode: provider AI belum diaktifkan."
    }
