from unittest.mock import MagicMock
import pytest
from nlp.retrieval import FAQRetriever
from services.ai_service import AIServiceUnavailableError
from services.conversation_service import ConversationService


def _make_service(reply_text: str = "Mocked AI reply"):
    retriever = FAQRetriever(similarity_threshold=0.32)
    ai_service = MagicMock()
    ai_service.generate_reply.return_value = {
        "content": reply_text,
        "model": "llama3.2:3b",
        "mode": "general",
    }
    return ConversationService(
        retriever=retriever,
        ai_service=ai_service,
        max_history_messages=6,
    ), ai_service


def test_faq_mode_routing_and_metadata():
    service, ai_mock = _make_service("The internship lasts four weeks.")
    res = service.handle_message(
        "How long does the CodeAlpha internship last?",
        session_id="sess-faq",
    )
    assert res["success"] is True
    assert res["response_mode"] == "faq"
    assert res["matched_faq_id"] == "faq-002"
    assert res["category"] == "Internship & Program"
    assert res["session_id"] == "sess-faq"
    assert ai_mock.generate_reply.call_args[1]["mode"] == "faq"


def test_general_mode_and_unknown_question():
    service, ai_mock = _make_service("Machine learning is a subset of AI.")
    res = service.handle_message("What is machine learning?", session_id="sess-gen")

    assert res["success"] is True
    assert res["response_mode"] == "general"
    assert res["matched_faq_id"] is None
    assert res["category"] is None
    assert ai_mock.generate_reply.call_args[1]["mode"] == "general"
    assert ai_mock.generate_reply.call_args[1]["retrieved_faq"] is None


def test_follow_up_preserves_context_and_isolates_sessions():
    service, ai_mock = _make_service("First answer")
    service.handle_message("What is Python?", session_id="user-a")

    ai_mock.generate_reply.return_value = {
        "content": "Second answer",
        "model": "llama3.2:3b",
        "mode": "general",
    }
    service.handle_message("Can you give an example?", session_id="user-a")

    # User A's second call must include User A's first turn
    user_a_msgs = ai_mock.generate_reply.call_args[1]["conversation_messages"]
    assert len(user_a_msgs) == 3
    assert user_a_msgs[0]["content"] == "What is Python?"

    # User B must have an empty prior history (strict session isolation)
    service.handle_message("What is Docker?", session_id="user-b")
    user_b_msgs = ai_mock.generate_reply.call_args[1]["conversation_messages"]
    assert len(user_b_msgs) == 1
    assert user_b_msgs[0]["content"] == "What is Docker?"


def test_reset_clears_only_target_session():
    service, _ = _make_service("Reply")
    service.handle_message("Hello", session_id="s1")
    service.handle_message("World", session_id="s2")

    reset_res = service.reset_session("s1")
    assert reset_res["cleared"] is True
    assert service.get_session_history("s1") == []
    assert len(service.get_session_history("s2")) == 2


def test_ollama_failure_propagates_safely_without_polluting_history():
    retriever = FAQRetriever(similarity_threshold=0.32)
    ai_service = MagicMock()
    ai_service.generate_reply.side_effect = AIServiceUnavailableError()
    service = ConversationService(retriever=retriever, ai_service=ai_service)

    with pytest.raises(AIServiceUnavailableError):
        service.handle_message("Hello", session_id="s-err")

    assert service.get_session_history("s-err") == []
