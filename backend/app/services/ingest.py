"""Document ingestion pipeline.

Reads files, splits into chunks, embeds, and stores in LanceDB.
"""

import os
import uuid
from pathlib import Path

import docx
import markdown
import pypdf
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.core.config import load_runtime_settings, settings
from app.models.schemas import DocumentMeta
from app.services.embeddings import embed_texts
from app.services.vectorstore import add_chunks, count_chunks

# In-memory document registry — persists for the process lifetime.
doc_registry: dict[str, DocumentMeta] = {}


def _read_pdf(path: str) -> str:
    reader = pypdf.PdfReader(path)
    pages = [p.extract_text() or "" for p in reader.pages]
    return "\n".join(pages)


def _read_docx(path: str) -> str:
    doc = docx.Document(path)
    return "\n".join(p.text for p in doc.paragraphs)


def _read_txt(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def _read_markdown(path: str) -> str:
    raw = _read_txt(path)
    # strip HTML tags produced by markdown conversion — keep plain text
    html = markdown.markdown(raw)
    import re
    return re.sub(r"<[^>]+>", "", html)


READERS = {
    ".pdf": _read_pdf,
    ".docx": _read_docx,
    ".txt": _read_txt,
    ".md": _read_markdown,
}


def ingest_file(filepath: str, filename: str, source: str = "upload") -> DocumentMeta:
    doc_id = uuid.uuid4().hex[:12]
    ext = Path(filename).suffix.lower()

    meta = DocumentMeta(
        id=doc_id,
        filename=filename,
        source=source,
        content_type=ext.lstrip("."),
        size_bytes=os.path.getsize(filepath),
        status="processing",
    )
    doc_registry[doc_id] = meta

    reader = READERS.get(ext)
    if reader is None:
        meta.status = "error"
        meta.error = f"Unsupported file type: {ext}"
        return meta

    try:
        text = reader(filepath)
    except Exception as exc:
        meta.status = "error"
        meta.error = f"Read failed: {exc}"
        return meta

    cfg = load_runtime_settings()
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=cfg.get("chunk_size", 512),
        chunk_overlap=cfg.get("chunk_overlap", 50),
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_text(text)

    if not chunks:
        meta.status = "error"
        meta.error = "No text content extracted"
        return meta

    try:
        vectors = embed_texts(chunks)
        add_chunks(doc_id, filename, chunks, vectors)
        meta.chunk_count = count_chunks(doc_id)
        meta.status = "ready"
    except Exception as exc:
        meta.status = "error"
        meta.error = f"Embedding/storage failed: {exc}"

    return meta


def delete_document(doc_id: str) -> bool:
    from app.services.vectorstore import delete_by_doc_id

    if doc_id not in doc_registry:
        return False
    delete_by_doc_id(doc_id)
    meta = doc_registry.pop(doc_id)
    # remove uploaded file if it exists
    upload_path = os.path.join(settings.upload_dir, meta.filename)
    if os.path.exists(upload_path):
        os.remove(upload_path)
    return True


def reindex_document(doc_id: str) -> DocumentMeta | None:
    if doc_id not in doc_registry:
        return None
    meta = doc_registry[doc_id]
    filepath = os.path.join(settings.upload_dir, meta.filename)
    if not os.path.exists(filepath):
        meta.status = "error"
        meta.error = "Source file missing"
        return meta

    from app.services.vectorstore import delete_by_doc_id
    delete_by_doc_id(doc_id)

    return ingest_file(filepath, meta.filename, meta.source)


def list_documents() -> list[DocumentMeta]:
    return list(doc_registry.values())
