import json
from pathlib import Path
from nlp.retrieval import DEFAULT_FALLBACK_MESSAGE, FAQRetriever


def test_retrieval_exact_and_alternate_question():
    retriever = FAQRetriever(similarity_threshold=0.32)

    exact = retriever.retrieve("How long does the CodeAlpha internship last?")
    assert exact["matched"] is True
    assert exact["faq_id"] == "faq-002"
    assert exact["similarity_score"] >= 0.9

    alt = retriever.retrieve("How many weeks is the CodeAlpha program?")
    assert alt["matched"] is True
    assert alt["faq_id"] == "faq-002"


def test_retrieval_different_wording_and_related_question():
    retriever = FAQRetriever(similarity_threshold=0.32)

    diff_wording = retriever.retrieve("Can I work on this internship from home?")
    assert diff_wording["matched"] is True
    assert diff_wording["faq_id"] == "faq-003"

    related = retriever.retrieve("What URL checks if my Flask server is alive?")
    assert related["matched"] is True
    assert related["faq_id"] == "faq-024"


def test_retrieval_unrelated_and_empty_question_avoid_false_positives():
    retriever = FAQRetriever(similarity_threshold=0.32)

    unrelated = retriever.retrieve("How do I bake sourdough bread at home?")
    assert unrelated["matched"] is False
    assert unrelated["answer"] == DEFAULT_FALLBACK_MESSAGE

    empty = retriever.retrieve("   ")
    assert empty["matched"] is False
    assert empty["similarity_score"] == 0.0


def test_retrieval_ambiguous_negation_and_typo_queries():
    retriever = FAQRetriever(similarity_threshold=0.32)

    # Negation query
    neg = retriever.retrieve("Should I not force push to main?")
    assert neg["matched"] is True
    assert neg["faq_id"] == "faq-038"

    # Minor typo in one word ("intership")
    typo = retriever.retrieve("How long does the CodeAlpha intership last?")
    assert typo["matched"] is True
    assert typo["faq_id"] == "faq-002"

    # Ambiguous short query returns ranked candidates list
    ambig = retriever.retrieve("internship certificate", top_k=3)
    assert len(ambig["top_matches"]) >= 2


def test_retrieval_evaluation_accuracy():
    eval_path = Path(__file__).resolve().parent / "eval_dataset.json"
    eval_cases = json.loads(eval_path.read_text(encoding="utf-8"))

    retriever = FAQRetriever(similarity_threshold=0.32)
    correct = sum(
        1
        for c in eval_cases
        if retriever.retrieve(c["query"]).get("faq_id") == c["expected_faq_id"]
    )
    accuracy = correct / len(eval_cases)
    assert len(eval_cases) == 15
    assert accuracy >= 0.85
