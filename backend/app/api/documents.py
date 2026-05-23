import os
import shutil

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File

from app.core.auth import get_current_user
from app.core.config import settings
from app.models.schemas import DocumentMeta
from app.services.ingest import (
    delete_document,
    ingest_file,
    list_documents,
    reindex_document,
)

router = APIRouter(prefix="/api/documents", tags=["documents"])


@router.post("/upload", response_model=DocumentMeta)
async def upload_file(
    file: UploadFile = File(...),
    _user: dict = Depends(get_current_user),
):
    dest = os.path.join(settings.upload_dir, file.filename)
    with open(dest, "wb") as buf:
        shutil.copyfileobj(file.file, buf)

    meta = ingest_file(dest, file.filename)
    return meta


@router.get("/", response_model=list[DocumentMeta])
def get_documents(_user: dict = Depends(get_current_user)):
    return list_documents()


@router.delete("/{doc_id}")
def remove_document(doc_id: str, _user: dict = Depends(get_current_user)):
    if not delete_document(doc_id):
        raise HTTPException(status_code=404, detail="Document not found")
    return {"ok": True}


@router.post("/{doc_id}/reindex", response_model=DocumentMeta)
def reindex(doc_id: str, _user: dict = Depends(get_current_user)):
    result = reindex_document(doc_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return result
