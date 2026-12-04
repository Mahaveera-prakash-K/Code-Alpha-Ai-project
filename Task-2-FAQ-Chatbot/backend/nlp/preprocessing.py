import re
import unicodedata
from pathlib import Path
from typing import Any, Optional
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize

_LOCAL_NLTK_DIR = Path(__file__).resolve().parent.parent / "venv" / "nltk_data"
if _LOCAL_NLTK_DIR.is_dir():
    nltk.data.path = [str(_LOCAL_NLTK_DIR)] + [
        p for p in nltk.data.path if p != str(_LOCAL_NLTK_DIR) and "nltk_data" not in p
    ]

# Meaningful negation and intent-critical words that must never be stripped.
PRESERVED_WORDS: frozenset[str] = frozenset(
    {
        "no",
        "not",
        "nor",
        "neither",
        "never",
        "none",
        "nothing",
        "nowhere",
        "hardly",
        "barely",
        "without",
        "cannot",
        "what",
        "when",
        "where",
        "why",
        "which",
        "who",
        "how",
    }
)

# Deterministic fallback stopwords if NLTK stopwords corpus is unavailable.
_FALLBACK_STOPWORDS: frozenset[str] = frozenset(
    {
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "by",
        "did",
        "do",
        "does",
        "for",
        "from",
        "has",
        "have",
        "i",
        "in",
        "is",
        "it",
        "its",
        "me",
        "my",
        "of",
        "on",
        "or",
        "our",
        "that",
        "the",
        "their",
        "them",
        "there",
        "these",
        "they",
        "this",
        "to",
        "was",
        "we",
        "were",
        "will",
        "with",
        "you",
        "your",
    }
)

_CONTRACTION_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bcan't\b", re.IGNORECASE), "can not"),
    (re.compile(r"\bwon't\b", re.IGNORECASE), "will not"),
    (re.compile(r"\bshan't\b", re.IGNORECASE), "shall not"),
    (re.compile(r"n't\b", re.IGNORECASE), " not"),
    (re.compile(r"'re\b", re.IGNORECASE), " are"),
    (re.compile(r"'ve\b", re.IGNORECASE), " have"),
    (re.compile(r"'ll\b", re.IGNORECASE), " will"),
    (re.compile(r"'m\b", re.IGNORECASE), " am"),
    (re.compile(r"'d\b", re.IGNORECASE), " would"),
)


def _has_nltk_resource(resource_path: str) -> bool:
    """Safely check whether an NLTK resource is available locally."""
    try:
        nltk.data.find(resource_path)
        return True
    except LookupError:
        return False


class TextPreprocessor:
    """Deterministic NLP text preprocessor for FAQ matching."""

    def __init__(self, remove_stopwords: bool = True) -> None:
        self.remove_stopwords = remove_stopwords
        self._has_punkt = _has_nltk_resource("tokenizers/punkt_tab") or _has_nltk_resource(
            "tokenizers/punkt"
        )
        self._has_stopwords = _has_nltk_resource("corpora/stopwords")
        self._has_wordnet = _has_nltk_resource("corpora/wordnet")

        if self._has_stopwords:
            raw_stops = set(stopwords.words("english"))
        else:
            raw_stops = set(_FALLBACK_STOPWORDS)

        self._stopwords: frozenset[str] = frozenset(
            (raw_stops | {"tell", "please", "kindly"}) - PRESERVED_WORDS
        )
        self._lemmatizer: Optional[WordNetLemmatizer] = (
            WordNetLemmatizer() if self._has_wordnet else None
        )

    @staticmethod
    def normalize_text(text: Any) -> str:
        """Normalize Unicode, expand contractions, lowercase, and collapse spaces."""
        if not isinstance(text, str):
            return ""
        cleaned = unicodedata.normalize("NFKC", text).strip()
        if not cleaned:
            return ""
        for pattern, replacement in _CONTRACTION_PATTERNS:
            cleaned = pattern.sub(replacement, cleaned)
        cleaned = cleaned.lower()
        cleaned = re.sub(r"\s+", " ", cleaned).strip()
        return cleaned

    def tokenize(self, normalized_text: str) -> list[str]:
        """Tokenize normalized text and strip punctuation tokens."""
        if not normalized_text:
            return []

        if self._has_punkt:
            try:
                raw_tokens = word_tokenize(normalized_text)
            except LookupError:
                raw_tokens = re.findall(r"[a-z0-9]+", normalized_text)
        else:
            raw_tokens = re.findall(r"[a-z0-9]+", normalized_text)

        cleaned_tokens: list[str] = []
        for token in raw_tokens:
            stripped = re.sub(r"[^a-z0-9]+", "", token.lower())
            if stripped:
                cleaned_tokens.append(stripped)
        return cleaned_tokens

    def lemmatize_token(self, token: str) -> str:
        """Lemmatize a single token deterministically without corrupting negations."""
        if not token or token in PRESERVED_WORDS or self._lemmatizer is None:
            return token
        try:
            lemma = self._lemmatizer.lemmatize(token)
            if lemma == token:
                lemma = self._lemmatizer.lemmatize(token, pos="v")
            return lemma
        except LookupError:
            return token

    def preprocess_tokens(self, text: Any) -> list[str]:
        """Run full normalization, tokenization, stopword filtering, and lemmatization."""
        normalized = self.normalize_text(text)
        if not normalized:
            return []

        tokens = self.tokenize(normalized)
        result: list[str] = []
        for token in tokens:
            if self.remove_stopwords and token in self._stopwords:
                continue
            lemma = self.lemmatize_token(token)
            if self.remove_stopwords and lemma in self._stopwords:
                continue
            result.append(lemma)
        return result

    def preprocess(self, text: Any) -> str:
        """Return preprocessed text as a single space-joined string."""
        return " ".join(self.preprocess_tokens(text))


_DEFAULT_PREPROCESSOR = TextPreprocessor()


def preprocess_text(text: Any) -> str:
    """Convenience function to preprocess text using the default preprocessor."""
    return _DEFAULT_PREPROCESSOR.preprocess(text)
