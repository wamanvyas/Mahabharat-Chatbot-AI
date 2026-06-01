"""
Conversation memory manager with full session history and metadata.
"""

from collections import deque
from datetime import datetime
import uuid

from src.utils.logger import setup_logger

logger = setup_logger(__name__)

MAX_HISTORY = 6  # last 6 turns kept for LLM context


class MemoryManager:
    def __init__(self, max_history: int = MAX_HISTORY):
        self._store: dict = {}       # session_id -> full message list
        self._meta: dict = {}        # session_id -> metadata
        self._max_history = max_history

    def save_interaction(self, session_id: str, query: str, answer: str, character: str = "default") -> None:
        if session_id not in self._store:
            self._store[session_id] = []
            self._meta[session_id] = {
                "session_id": session_id,
                "title": query[:50] + ("..." if len(query) > 50 else ""),
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "character": character,
            }

        self._store[session_id].append({"query": query, "answer": answer})
        logger.info(f"Session {session_id}: {len(self._store[session_id])} interactions stored")

    def get_history(self, session_id: str) -> list[dict]:
        """Returns last N interactions for LLM context."""
        full = self._store.get(session_id, [])
        return full[-self._max_history:]

    def get_full_history(self, session_id: str) -> list[dict] | None:
        """Returns complete message history for UI display."""
        if session_id not in self._store:
            return None
        return self._store[session_id]

    def get_all_sessions(self) -> list[dict]:
        """Returns all sessions sorted by most recent first."""
        sessions = []
        for sid, meta in self._meta.items():
            sessions.append({
                "session_id": sid,
                "title": meta["title"],
                "created_at": meta["created_at"],
                "message_count": len(self._store.get(sid, [])),
            })
        return sorted(sessions, key=lambda x: x["created_at"], reverse=True)

    def clear_session(self, session_id: str) -> None:
        self._store.pop(session_id, None)
        self._meta.pop(session_id, None)
        logger.info(f"Session {session_id}: cleared")
