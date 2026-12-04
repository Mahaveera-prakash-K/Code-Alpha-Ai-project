# FAQ Chatbot Architecture

The **CodeAlpha Intern Desk** FAQ Chatbot uses a decoupled client-server architecture: a static HTML5/CSS3/Vanilla JS frontend communicating over HTTP/JSON with a Python Flask REST API powered by an NLTK + Scikit-learn TF-IDF matching engine.

## System Flow

```mermaid
flowchart TD
    User["User Browser (HTML5 / CSS3 / Vanilla JS)"] -->|"GET /api/health or POST /api/chat"| API["Flask REST API (Gunicorn / CORS)"]
    API -->|"Validate JSON, length, content-type"| Validator["Payload Validator (utils/validators.py)"]
    Validator -->|"Normalized question"| Engine["FAQChatbotEngine (nlp/chatbot_engine.py)"]
    Engine -->|"Normalize, tokenize, lemmatize"| Preprocessor["TextPreprocessor (NLTK)"]
    Dataset["FAQ Knowledge Base (dataset/faqs.json)"] -->|"Validated & vectorized at startup"| Engine
    Engine -->|"Cosine similarity >= threshold (0.32)"| Match["Return Matched FAQ + Score"]
    Engine -->|"Cosine similarity < threshold"| Fallback["Return Safe Fallback Message"]
    Match --> API
    Fallback --> API
    API -->|"Structured JSON Response"| User
```

## Request Lifecycle

1. **Startup:** `create_app()` loads `dataset/faqs.json`, validates all 52 FAQ records (`utils/dataset_validator.py`), preprocesses all 156 question variants, and fits a `TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)`.
2. **Query:** The frontend sends `POST /api/chat` with `{"message": "..."}` via the Fetch API.
3. **Validation:** `routes/chat.py` verifies `application/json`, parses JSON safely, and enforces a 500-character limit.
4. **Matching:** `FAQChatbotEngine.match()` preprocesses the user query, transforms it with the fitted TF-IDF vectorizer, computes cosine similarity against all indexed variants, and returns either the highest-scoring FAQ (with category, ID, and similarity score) or a safe fallback response.
