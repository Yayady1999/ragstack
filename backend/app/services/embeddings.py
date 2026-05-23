"""Embedding service using sentence-transformers.

Lazily loads the model on first use to keep startup fast.
"""

from sentence_transformers import SentenceTransformer

from app.core.config import load_runtime_settings

_model_cache: dict[str, SentenceTransformer] = {}


def _get_model() -> SentenceTransformer:
    cfg = load_runtime_settings()
    model_name = cfg.get("embedding_model", "all-MiniLM-L6-v2")
    if model_name not in _model_cache:
        _model_cache[model_name] = SentenceTransformer(model_name)
    return _model_cache[model_name]


def embed_texts(texts: list[str]) -> list[list[float]]:
    model = _get_model()
    vectors = model.encode(texts, show_progress_bar=False, normalize_embeddings=True)
    return vectors.tolist()


def embed_query(text: str) -> list[float]:
    return embed_texts([text])[0]
