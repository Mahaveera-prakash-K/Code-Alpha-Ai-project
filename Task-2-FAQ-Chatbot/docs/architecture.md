# FAQ Desk Architecture

**FAQ Desk** is a dual-mode local AI chatbot combining deterministic **TF-IDF FAQ retrieval** with **local Ollama LLM (`llama3.2:3b`)** inference and session-isolated conversation memory.

## System Flow

```mermaid
flowchart TD
    User["User Browser (HTML5 / CSS3 / Vanilla JS)"] -->|"GET /api/health, POST /api/chat, POST /api/chat/reset"| API["Flask REST API (CORS + Rate Limiter)"]
    API -->|"Validate JSON, length, session_id"| Validator["Payload Validator (utils/validators.py)"]
    Validator -->|"Message + session_id"| Conv["ConversationService (Session-Isolated History)"]
    Conv -->|"Preprocess & vectorize query"| Retriever["FAQRetriever (NLTK + TF-IDF + Cosine Similarity)"]
    Dataset["FAQ Knowledge Base (dataset/faqs.json)"] -->|"52 FAQs / 156 variants"| Retriever
    Retriever -->|"Score >= 0.32 -> FAQ Mode"| PromptFAQ["Grounded FAQ System Prompt + History"]
    Retriever -->|"Score < 0.32 -> General AI Mode"| PromptGen["General AI System Prompt + History"]
    PromptFAQ -->|"POST /api/chat (stream=false)"| Ollama["Local Ollama (llama3.2:3b @ localhost:11434)"]
    PromptGen -->|"POST /api/chat (stream=false)"| Ollama
    Ollama -->|"Generated answer"| Conv
    Conv -->|"Save turn in session & return JSON"| User
```
