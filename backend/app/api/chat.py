from fastapi import APIRouter, Depends

from app.core.auth import get_current_user
from app.models.schemas import ChatRequest, ChatResponse
from app.services.chat import ask

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("/", response_model=ChatResponse)
def chat(body: ChatRequest, _user: dict = Depends(get_current_user)):
    return ask(body.query, top_k=body.top_k)
