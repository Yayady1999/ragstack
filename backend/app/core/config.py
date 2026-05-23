import json
import os
from pathlib import Path

from pydantic_settings import BaseSettings


_CONFIG_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "settings.json"


class Settings(BaseSettings):
    app_name: str = "RAGStack"
    debug: bool = False
    secret_key: str = "change-me-in-production"
    access_token_expire_minutes: int = 1440

    upload_dir: str = str(Path(__file__).resolve().parent.parent.parent / "uploads")
    data_dir: str = str(Path(__file__).resolve().parent.parent.parent / "data")
    lancedb_dir: str = str(Path(__file__).resolve().parent.parent.parent / "data" / "lancedb")

    default_admin_username: str = "admin"
    default_admin_password: str = "admin"

    class Config:
        env_prefix = "RAG_"


settings = Settings()


def _ensure_dirs():
    for d in [settings.upload_dir, settings.data_dir, settings.lancedb_dir]:
        os.makedirs(d, exist_ok=True)


_ensure_dirs()


# ---------------------------------------------------------------------------
# Persisted runtime settings (LLM provider, model, etc.)
# ---------------------------------------------------------------------------

_DEFAULT_RUNTIME = {
    "llm_provider": "openai",
    "api_key": "",
    "embedding_model": "all-MiniLM-L6-v2",
    "chat_model": "gpt-4o-mini",
    "chunk_size": 512,
    "chunk_overlap": 50,
    "top_k": 5,
    "temperature": 0.3,
}


def load_runtime_settings() -> dict:
    if _CONFIG_PATH.exists():
        with open(_CONFIG_PATH, "r") as f:
            stored = json.load(f)
        merged = {**_DEFAULT_RUNTIME, **stored}
        return merged
    return dict(_DEFAULT_RUNTIME)


def save_runtime_settings(data: dict) -> dict:
    current = load_runtime_settings()
    current.update(data)
    _CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(_CONFIG_PATH, "w") as f:
        json.dump(current, f, indent=2)
    return current
