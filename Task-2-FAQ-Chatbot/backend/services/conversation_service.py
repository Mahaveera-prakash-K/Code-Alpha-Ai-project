from collections import OrderedDict, deque
import logging
import threading
from typing import Any, Optional
import uuid

from nlp.retrieval import FAQRetriever
from services.ai_service import AIService

logger = logging.getLogger(__name__)


class ConversationService:
    """Session-isolated conversation orchestrator routing between FAQ and General AI modes."""

    def __init__(
        self,
        retriever: Optional[FAQRetriever] = None,
        ai_service: Optional[AIService] = None,
        max_history_messages: int = 10,
        max_sessions: int = 200,
    ) -> None:
        self.retriever = retriever or FAQRetriever()
        self.ai_service = ai_service or AIService()
        self.max_history_messages = max(2, max_history_messages)
        self.max_sessions = max(10, max_sessions)
        self._sessions: OrderedDict[str, deque[dict[str, str]]] = OrderedDict()
        self._lock = threading.Lock()

    @staticmethod
    def normalize_session_id(session_id: Optional[str]) -> str:
        """Return a valid session ID, generating a new UUID4 if omitted."""
        if isinstance(session_id, str) and session_id.strip():
            return session_id.strip()
        return str(uuid.uuid4())

    def _get_history_snapshot(self, session_id: str) -> list[dict[str, str]]:
        with self._lock:
            history = self._sessions.get(session_id)
            if history is None:
                return []
            self._sessions.move_to_end(session_id)
            return list(history)

    def _append_turn(
        self, session_id: str, user_message: str, assistant_reply: str
    ) -> None:
        with self._lock:
            if session_id not in self._sessions:
                if len(self._sessions) >= self.max_sessions:
                    self._sessions.popitem(last=False)
                self._sessions[session_id] = deque(maxlen=self.max_history_messages)
            else:
                self._sessions.move_to_end(session_id)

            self._sessions[session_id].append(
                {"role": "user", "content": user_message}
            )
            self._sessions[session_id].append(
                {"role": "assistant", "content": assistant_reply}
            )

    def get_session_history(self, session_id: str) -> list[dict[str, str]]:
        """Return a copy of the bounded message list for a single session."""
        return self._get_history_snapshot(session_id)

    def reset_session(self, session_id: Optional[str]) -> dict[str, Any]:
        """Clear conversation history for the given session only."""
        sid = self.normalize_session_id(session_id)
        with self._lock:
            existed = sid in self._sessions
            self._sessions.pop(sid, None)
        return {
            "success": True,
            "session_id": sid,
            "cleared": existed,
            "message": "Conversation history cleared.",
        }

    def handle_message(
        self,
        message: str,
        session_id: Optional[str] = None,
    ) -> dict[str, Any]:
        """Process a user message using FAQ retrieval + Ollama local AI."""
        sid = self.normalize_session_id(session_id)
        retrieval = self.retriever.retrieve(message)
        is_faq_match = bool(retrieval.get("matched"))
        response_mode = "faq" if is_faq_match else "general"

        history = self._get_history_snapshot(sid)
        context_messages = [*history, {"role": "user", "content": message}]

        ai_result = self.ai_service.generate_reply(
            conversation_messages=context_messages,
            mode=response_mode,
            retrieved_faq=retrieval if is_faq_match else None,
        )

        answer = ai_result["content"]
        self._append_turn(sid, message, answer)

        response: dict[str, Any] = {
            "success": True,
            "answer": answer,
            "response_mode": response_mode,
            "matched_faq_id": retrieval["faq_id"] if is_faq_match else None,
            "category": retrieval["category"] if is_faq_match else None,
            "similarity_score": retrieval["similarity_score"] if is_faq_match else None,
            "model": ai_result["model"],
            "session_id": sid,
        }
        return response
