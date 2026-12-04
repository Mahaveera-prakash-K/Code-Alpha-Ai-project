from pathlib import Path
from typing import Any, Optional
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from config import Config
from nlp.preprocessing import TextPreprocessor
from utils.dataset_validator import load_faqs_json, validate_faq_records

DEFAULT_FALLBACK_MESSAGE = (
    "I couldn't find a closely matching FAQ for that question. "
    "Try rephrasing with keywords about the CodeAlpha internship, task submissions, "
    "technical setup, Git/GitHub, security, or certificates."
)


class FAQChatbotEngine:
    """TF-IDF + cosine similarity FAQ matching engine."""

    def __init__(
        self,
        dataset_path: Optional[str | Path] = None,
        similarity_threshold: Optional[float] = None,
        preprocessor: Optional[TextPreprocessor] = None,
        faqs: Optional[list[dict[str, Any]]] = None,
        min_dataset_count: int = 50,
    ) -> None:
        self.similarity_threshold: float = (
            float(similarity_threshold)
            if similarity_threshold is not None
            else Config.SIMILARITY_THRESHOLD
        )
        if not 0.0 <= self.similarity_threshold <= 1.0:
            raise ValueError("similarity_threshold must be between 0.0 and 1.0.")

        self.preprocessor = preprocessor or TextPreprocessor()

        if faqs is not None:
            validate_faq_records(faqs, min_count=min_dataset_count)
            self.faqs = faqs
        else:
            resolved_path = dataset_path or Config.FAQ_DATASET_PATH
            records = load_faqs_json(resolved_path)
            validate_faq_records(records, min_count=min_dataset_count)
            self.faqs = records

        self._variant_texts: list[str] = []
        self._variant_to_faq_idx: list[int] = []
        self._variant_raw_question: list[str] = []

        for faq_idx, faq in enumerate(self.faqs):
            variants = [faq["question"], *faq["alternate_questions"]]
            for raw_q in variants:
                processed = self.preprocessor.preprocess(raw_q)
                if processed:
                    self._variant_texts.append(processed)
                    self._variant_to_faq_idx.append(faq_idx)
                    self._variant_raw_question.append(raw_q)

        if not self._variant_texts:
            raise ValueError("No valid preprocessed FAQ question variants available.")

        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            sublinear_tf=True,
        )
        self._faq_matrix = self.vectorizer.fit_transform(self._variant_texts)

    def match(self, user_question: Any, top_k: int = 3) -> dict[str, Any]:
        """Match a user question against indexed FAQ variants using cosine similarity.

        Note: `similarity_score` is a TF-IDF cosine similarity value in [0.0, 1.0],
        not a calibrated probability.
        """
        if not isinstance(user_question, str) or not user_question.strip():
            return {
                "matched": False,
                "faq_id": None,
                "category": None,
                "matched_question": None,
                "answer": DEFAULT_FALLBACK_MESSAGE,
                "similarity_score": 0.0,
                "threshold": self.similarity_threshold,
                "top_matches": [],
            }

        processed_query = self.preprocessor.preprocess(user_question)
        if not processed_query:
            return {
                "matched": False,
                "faq_id": None,
                "category": None,
                "matched_question": None,
                "answer": DEFAULT_FALLBACK_MESSAGE,
                "similarity_score": 0.0,
                "threshold": self.similarity_threshold,
                "top_matches": [],
            }

        query_vec = self.vectorizer.transform([processed_query])
        scores: np.ndarray = cosine_similarity(query_vec, self._faq_matrix).flatten()

        # Aggregate best variant score per FAQ
        best_per_faq: dict[int, tuple[float, str]] = {}
        for variant_idx, raw_score in enumerate(scores):
            score = float(raw_score)
            faq_idx = self._variant_to_faq_idx[variant_idx]
            prev = best_per_faq.get(faq_idx)
            if prev is None or score > prev[0]:
                best_per_faq[faq_idx] = (score, self._variant_raw_question[variant_idx])

        ranked = sorted(
            best_per_faq.items(),
            key=lambda item: item[1][0],
            reverse=True,
        )

        top_matches = [
            {
                "faq_id": self.faqs[faq_idx]["id"],
                "category": self.faqs[faq_idx]["category"],
                "question": self.faqs[faq_idx]["question"],
                "matched_variant": matched_variant,
                "similarity_score": round(score, 4),
            }
            for faq_idx, (score, matched_variant) in ranked[: max(1, top_k)]
            if score > 0.0
        ]

        best_faq_idx, (best_score, best_variant) = ranked[0]
        rounded_score = round(best_score, 4)

        if best_score >= self.similarity_threshold:
            best_faq = self.faqs[best_faq_idx]
            return {
                "matched": True,
                "faq_id": best_faq["id"],
                "category": best_faq["category"],
                "matched_question": best_faq["question"],
                "matched_variant": best_variant,
                "answer": best_faq["answer"],
                "similarity_score": rounded_score,
                "threshold": self.similarity_threshold,
                "top_matches": top_matches,
            }

        return {
            "matched": False,
            "faq_id": None,
            "category": None,
            "matched_question": None,
            "answer": DEFAULT_FALLBACK_MESSAGE,
            "similarity_score": rounded_score,
            "threshold": self.similarity_threshold,
            "top_matches": top_matches,
        }
