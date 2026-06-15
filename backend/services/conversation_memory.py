from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any


@dataclass
class ConversationSession:
    session_id: str
    mode: str
    messages: list[dict[str, str]] = field(default_factory=list)
    selected_constraints: list[str] = field(default_factory=list)
    last_recommended_products: list[dict[str, Any]] = field(default_factory=list)
    discussed_product_id: str | int | None = None
    pending_nutrient_field: str | None = None
    nutritional_payload: dict[str, Any] = field(default_factory=dict)
    updated_at: float = field(default_factory=time.time)


class ConversationMemory:
    def __init__(self, ttl_seconds: int = 60 * 60):
        self.ttl_seconds = ttl_seconds
        self._sessions: dict[str, ConversationSession] = {}

    def get_or_create(self, session_id: str, mode: str) -> ConversationSession:
        self._expire_old_sessions()
        session = self._sessions.get(session_id)
        if session is None:
            session = ConversationSession(session_id=session_id, mode=mode)
            self._sessions[session_id] = session
        session.updated_at = time.time()
        return session

    def reset(self, session_id: str) -> None:
        self._sessions.pop(session_id, None)

    def _expire_old_sessions(self) -> None:
        now = time.time()
        expired = [key for key, session in self._sessions.items() if now - session.updated_at > self.ttl_seconds]
        for key in expired:
            self._sessions.pop(key, None)
