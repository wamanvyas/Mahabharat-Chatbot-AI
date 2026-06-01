"""
API route definitions for the Mahabharat RAG chatbot.
"""

import time
import uuid
from datetime import datetime

from fastapi import APIRouter, Request, HTTPException
from pydantic import BaseModel, Field

from src.retrieval.query_expansion import expand_query
from src.retrieval.reranker import compress_context
from src.llm.prompt_builder import build_rag_prompt
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

router = APIRouter()


class ChatRequest(BaseModel):
    query: str = Field(..., min_length=1)
    session_id: str | None = Field(default=None)
    character: str = Field(default="default")


class ChatResponse(BaseModel):
    answer: str
    session_id: str
    sources: list[str]
    latency_ms: float


class SessionInfo(BaseModel):
    session_id: str
    title: str
    created_at: str
    message_count: int


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, req: Request):
    start = time.perf_counter()

    session_id = request.session_id or str(uuid.uuid4())

    retriever = req.app.state.retriever
    bm25 = req.app.state.bm25
    kg = req.app.state.kg
    reranker = req.app.state.reranker
    llm_client = req.app.state.llm_client
    memory_manager = req.app.state.memory_manager

    expanded_queries = expand_query(request.query)
    merged_results = retriever.hybrid_search(request.query, bm25_retriever=bm25)
    reranked = reranker.rerank(request.query, merged_results)
    kg_info = kg.query_entity(request.query)
    context = compress_context(reranked)
    history = memory_manager.get_history(session_id)

    system_prompt, user_prompt = build_rag_prompt(
        query=request.query,
        context=context,
        history=history,
        kg_info=kg_info,
        character=request.character,
    )

    answer = await llm_client.generate_response(system_prompt, user_prompt)
    memory_manager.save_interaction(session_id, request.query, answer, request.character)

    sources = list({r["source"] for r in reranked})
    elapsed_ms = (time.perf_counter() - start) * 1000
    logger.info(f"Chat completed in {elapsed_ms:.0f}ms | session={session_id}")

    return ChatResponse(
        answer=answer,
        session_id=session_id,
        sources=sources,
        latency_ms=round(elapsed_ms, 1),
    )


@router.get("/sessions", response_model=list[SessionInfo])
async def list_sessions(req: Request):
    """Return all chat sessions with metadata."""
    memory_manager = req.app.state.memory_manager
    sessions = memory_manager.get_all_sessions()
    return sessions


@router.get("/sessions/{session_id}/messages")
async def get_session_messages(session_id: str, req: Request):
    """Return full message history for a session."""
    memory_manager = req.app.state.memory_manager
    history = memory_manager.get_full_history(session_id)
    if history is None:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"session_id": session_id, "messages": history}


@router.delete("/sessions/{session_id}")
async def delete_session(session_id: str, req: Request):
    """Delete a session."""
    memory_manager = req.app.state.memory_manager
    memory_manager.clear_session(session_id)
    return {"status": "deleted", "session_id": session_id}


@router.get("/health")
async def health_check():
    return {"status": "ok", "service": "mahabharat-rag-chatbot"}
