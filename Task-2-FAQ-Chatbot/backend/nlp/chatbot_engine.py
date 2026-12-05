from typing import Any
from nlp.retrieval import DEFAULT_FALLBACK_MESSAGE, FAQRetriever


class FAQChatbotEngine(FAQRetriever):
    """Backward-compatible alias wrapping FAQRetriever."""

    def match(self, user_question: Any, top_k: int = 3) -> dict[str, Any]:
        """Match a user question against indexed FAQ variants."""
        return self.retrieve(user_question, top_k=top_k)


__all__ = ["DEFAULT_FALLBACK_MESSAGE", "FAQChatbotEngine"]
