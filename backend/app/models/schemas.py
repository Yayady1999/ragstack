from datetime import datetime

from pydantic import BaseModel, Field


# ---- Auth ----

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str


class LoginRequest(BaseModel):
    username: str
    password: str


# ---- Documents ----

class DocumentMeta(BaseModel):
    id: str
    filename: str
    source: str = "upload"
    content_type: str = ""
    size_bytes: int = 0
    chunk_count: int = 0
    status: str = "processing"
    uploaded_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    error: str | None = None


# ---- Chat ----

class ChatRequest(BaseModel):
    query: str
    top_k: int | None = None


class SourceChunk(BaseModel):
    text: str
    document: str
    score: float = 0.0


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceChunk] = []


# ---- Settings ----

class RuntimeSettings(BaseModel):
    llm_provider: str | None = None
    api_key: str | None = None
    embedding_model: str | None = None
    chat_model: str | None = None
    chunk_size: int | None = None
    chunk_overlap: int | None = None
    top_k: int | None = None
    temperature: float | None = None


# ---- Integrations ----

class IntegrationSyncRequest(BaseModel):
    connector: str  # "gdrive" | "servicenow" | "confluence"
    config: dict = {}
