"""LanceDB vector store wrapper.

Stores document chunks with embeddings and supports similarity search.
"""

import lancedb
import numpy as np
import pyarrow as pa

from app.core.config import settings


_DB = None
_TABLE_NAME = "documents"


def _get_db() -> lancedb.DBConnection:
    global _DB
    if _DB is None:
        _DB = lancedb.connect(settings.lancedb_dir)
    return _DB


def _schema() -> pa.Schema:
    return pa.schema([
        pa.field("id", pa.string()),
        pa.field("doc_id", pa.string()),
        pa.field("text", pa.string()),
        pa.field("document", pa.string()),
        pa.field("chunk_index", pa.int32()),
        pa.field("vector", pa.list_(pa.float32(), 384)),  # all-MiniLM-L6-v2 dim
    ])


def _get_or_create_table():
    db = _get_db()
    if _TABLE_NAME in db.table_names():
        return db.open_table(_TABLE_NAME)
    return db.create_table(_TABLE_NAME, schema=_schema())


def add_chunks(doc_id: str, filename: str, chunks: list[str], embeddings: list[list[float]]):
    table = _get_or_create_table()
    records = []
    for i, (text, emb) in enumerate(zip(chunks, embeddings)):
        records.append({
            "id": f"{doc_id}_{i}",
            "doc_id": doc_id,
            "text": text,
            "document": filename,
            "chunk_index": i,
            "vector": emb,
        })
    if records:
        table.add(records)


def search(query_vector: list[float], top_k: int = 5) -> list[dict]:
    try:
        table = _get_or_create_table()
    except Exception:
        return []

    results = (
        table.search(np.array(query_vector, dtype=np.float32))
        .limit(top_k)
        .to_pandas()
    )

    hits = []
    for _, row in results.iterrows():
        hits.append({
            "text": row["text"],
            "document": row["document"],
            "score": float(row.get("_distance", 0.0)),
        })
    return hits


def delete_by_doc_id(doc_id: str):
    try:
        table = _get_or_create_table()
        table.delete(f'doc_id = "{doc_id}"')
    except Exception:
        pass


def count_chunks(doc_id: str) -> int:
    try:
        table = _get_or_create_table()
        df = table.to_pandas()
        return int((df["doc_id"] == doc_id).sum())
    except Exception:
        return 0
