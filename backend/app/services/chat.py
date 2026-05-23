"""RAG chat service.

Retrieves relevant chunks, feeds them to the LLM, and returns
an answer with source citations.
"""

from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage

from app.core.config import load_runtime_settings
from app.models.schemas import ChatResponse, SourceChunk
from app.services.embeddings import embed_query
from app.services.vectorstore import search


_SYSTEM_PROMPT = """You are a helpful assistant that answers questions based on the provided context.
Use ONLY the context below to answer. If the context does not contain enough information,
say so clearly — do not make things up.

Context:
{context}
"""


def ask(query: str, top_k: int | None = None) -> ChatResponse:
    cfg = load_runtime_settings()
    k = top_k or cfg.get("top_k", 5)

    query_vec = embed_query(query)
    hits = search(query_vec, top_k=k)

    if not hits:
        return ChatResponse(
            answer="No relevant documents found. Please upload some files first.",
            sources=[],
        )

    context_parts = []
    sources = []
    for h in hits:
        context_parts.append(h["text"])
        sources.append(SourceChunk(
            text=h["text"][:300],
            document=h["document"],
            score=h["score"],
        ))

    context_block = "\n---\n".join(context_parts)

    api_key = cfg.get("api_key", "")
    if not api_key:
        return ChatResponse(
            answer="LLM API key not configured. Please set it in Admin Settings.",
            sources=sources,
        )

    llm = ChatOpenAI(
        model=cfg.get("chat_model", "gpt-4o-mini"),
        api_key=api_key,
        temperature=cfg.get("temperature", 0.3),
    )

    messages = [
        SystemMessage(content=_SYSTEM_PROMPT.format(context=context_block)),
        HumanMessage(content=query),
    ]

    response = llm.invoke(messages)
    return ChatResponse(answer=response.content, sources=sources)
