(function () {
  const SESSION_MESSAGES_KEY = "faq-desk-session-messages";
  const SESSION_ID_KEY = "faq-desk-session-id";
  const REQUEST_TIMEOUT_MS = 120000;

  function resolveApiBase() {
    const configured = window.FAQ_CHATBOT_CONFIG?.API_BASE_URL?.trim();
    if (configured) {
      return configured.replace(/\/+$/, "");
    }
    const host = window.location.hostname;
    if (host === "localhost" || host === "127.0.0.1") {
      return `http://${host}:5000/api`;
    }
    return `${window.location.origin}/api`;
  }

  const API_BASE = resolveApiBase();

  const statusDot = document.getElementById("status-dot");
  const statusText = document.getElementById("status-text");
  const chatMessages = document.getElementById("chat-messages");
  const chatForm = document.getElementById("chat-form");
  const messageInput = document.getElementById("message-input");
  const sendBtn = document.getElementById("send-btn");
  const charCount = document.getElementById("char-count");
  const clearChatBtn = document.getElementById("clear-chat-btn");
  const promptsToggle = document.getElementById("prompts-toggle");
  const promptsSidebar = document.getElementById("prompts-sidebar");

  let isSending = false;
  let sessionHistory = [];
  let sessionId = getOrCreateSessionId();

  const STARTER_QUESTIONS = [
    "How long does the CodeAlpha internship last?",
    "How do I submit my completed CodeAlpha tasks?",
    "What is machine learning in simple terms?",
    "When will I receive my CodeAlpha internship completion certificate?",
  ];

  function getOrCreateSessionId() {
    try {
      const existing = sessionStorage.getItem(SESSION_ID_KEY);
      if (existing && /^[a-zA-Z0-9_-]{1,100}$/.test(existing)) {
        return existing;
      }
      const generated =
        typeof crypto !== "undefined" && typeof crypto.randomUUID === "function"
          ? crypto.randomUUID()
          : `sess-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
      sessionStorage.setItem(SESSION_ID_KEY, generated);
      return generated;
    } catch {
      return `sess-${Date.now()}`;
    }
  }

  function formatTime(isoString) {
    const date = isoString ? new Date(isoString) : new Date();
    return date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  }

  function loadSessionHistory() {
    try {
      const raw = sessionStorage.getItem(SESSION_MESSAGES_KEY);
      if (!raw) return [];
      const parsed = JSON.parse(raw);
      return Array.isArray(parsed) ? parsed : [];
    } catch {
      return [];
    }
  }

  function saveSessionHistory() {
    try {
      sessionStorage.setItem(SESSION_MESSAGES_KEY, JSON.stringify(sessionHistory));
    } catch {
      // Ignore storage quota errors
    }
  }

  function setStatus(state, label) {
    statusDot.classList.remove("online", "offline");
    if (state === "online" || state === "offline") {
      statusDot.classList.add(state);
    }
    statusText.textContent = label;
  }

  async function checkBackendHealth() {
    setStatus("pending", "Checking service");
    const controller = new AbortController();
    const timer = window.setTimeout(() => controller.abort(), 5000);

    try {
      const response = await fetch(`${API_BASE}/health`, {
        method: "GET",
        headers: { Accept: "application/json" },
        signal: controller.signal,
      });
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }
      const payload = await response.json();
      if (!payload || payload.success !== true) {
        throw new Error("Invalid health response");
      }
      const data = payload.data || {};
      if (data.ollama_reachable === false) {
        setStatus("offline", "Ollama offline");
        return;
      }
      if (data.model_available === false) {
        setStatus("offline", `Model ${data.model || ""} missing`);
        return;
      }
      const modelLabel = data.model ? ` (${data.model})` : "";
      setStatus("online", `Ready${modelLabel}`);
    } catch {
      setStatus("offline", "Backend offline");
    } finally {
      window.clearTimeout(timer);
    }
  }

  function renderWelcomeState() {
    chatMessages.replaceChildren();

    const wrapper = document.createElement("div");
    wrapper.className = "welcome-state";

    const heading = document.createElement("h2");
    heading.className = "welcome-heading";
    heading.textContent = "Ask FAQ Desk anything";

    const body = document.createElement("p");
    body.className = "welcome-body";
    body.textContent =
      "Answers CodeAlpha internship FAQs from the verified knowledge base and handles general programming questions using local Ollama AI.";

    const startersGrid = document.createElement("div");
    startersGrid.className = "welcome-starters";

    STARTER_QUESTIONS.forEach((question) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "starter-chip";
      btn.textContent = question;
      btn.addEventListener("click", () => submitQuestion(question));
      startersGrid.appendChild(btn);
    });

    wrapper.appendChild(heading);
    wrapper.appendChild(body);
    wrapper.appendChild(startersGrid);
    chatMessages.appendChild(wrapper);
  }

  function removeWelcomeState() {
    const welcome = chatMessages.querySelector(".welcome-state");
    if (welcome) {
      welcome.remove();
    }
  }

  function scrollToBottom() {
    chatMessages.scrollTop = chatMessages.scrollHeight;
  }

  function appendUserMessage(text, timestamp = new Date().toISOString(), persist = true) {
    removeWelcomeState();
    const row = document.createElement("div");
    row.className = "message-row user";

    const bubble = document.createElement("div");
    bubble.className = "message-bubble";
    bubble.textContent = text;
    row.appendChild(bubble);

    const footer = document.createElement("div");
    footer.className = "message-footer";
    const timeTag = document.createElement("span");
    timeTag.textContent = formatTime(timestamp);
    footer.appendChild(timeTag);
    row.appendChild(footer);

    chatMessages.appendChild(row);
    scrollToBottom();

    if (persist) {
      sessionHistory.push({ role: "user", text, timestamp });
      saveSessionHistory();
    }
  }

  function appendTypingIndicator() {
    const row = document.createElement("div");
    row.className = "message-row assistant";
    row.id = "typing-indicator";

    const bubble = document.createElement("div");
    bubble.className = "message-bubble";
    bubble.setAttribute("aria-label", "Assistant is generating a response");

    const dots = document.createElement("div");
    dots.className = "typing-dots";
    for (let i = 0; i < 3; i += 1) {
      dots.appendChild(document.createElement("span"));
    }

    bubble.appendChild(dots);
    row.appendChild(bubble);
    chatMessages.appendChild(row);
    scrollToBottom();
  }

  function removeTypingIndicator() {
    const indicator = document.getElementById("typing-indicator");
    if (indicator) {
      indicator.remove();
    }
  }

  function appendAssistantMessage(
    {
      answer,
      responseMode,
      matchedFaqId,
      category,
      isError,
      timestamp = new Date().toISOString(),
    },
    persist = true
  ) {
    removeWelcomeState();
    const row = document.createElement("div");
    row.className = "message-row assistant";
    if (isError) row.classList.add("is-error");

    const bubble = document.createElement("div");
    bubble.className = "message-bubble";
    bubble.textContent = answer;
    row.appendChild(bubble);

    const footer = document.createElement("div");
    footer.className = "message-footer";

    if (!isError && responseMode) {
      const modeTag = document.createElement("span");
      modeTag.className = `meta-tag ${
        responseMode === "faq" ? "mode-faq" : "mode-general"
      }`;
      modeTag.textContent =
        responseMode === "faq" ? "FAQ Mode" : "General AI Mode";
      footer.appendChild(modeTag);
    }

    if (matchedFaqId) {
      const idTag = document.createElement("span");
      idTag.className = "meta-tag";
      idTag.textContent = matchedFaqId;
      footer.appendChild(idTag);
    }

    if (category) {
      const catTag = document.createElement("span");
      catTag.className = "meta-tag";
      catTag.textContent = category;
      footer.appendChild(catTag);
    }

    const timeTag = document.createElement("span");
    timeTag.textContent = formatTime(timestamp);
    footer.appendChild(timeTag);

    if (!isError) {
      const copyBtn = document.createElement("button");
      copyBtn.type = "button";
      copyBtn.className = "btn-copy";
      copyBtn.textContent = "Copy answer";
      copyBtn.addEventListener("click", async () => {
        try {
          await navigator.clipboard.writeText(answer);
          copyBtn.textContent = "Copied";
          window.setTimeout(() => {
            copyBtn.textContent = "Copy answer";
          }, 1800);
        } catch {
          copyBtn.textContent = "Copy failed";
        }
      });
      footer.appendChild(copyBtn);
    }

    row.appendChild(footer);
    chatMessages.appendChild(row);
    scrollToBottom();

    if (persist) {
      sessionHistory.push({
        role: "assistant",
        answer,
        responseMode: responseMode || null,
        matchedFaqId: matchedFaqId || null,
        category: category || null,
        isError: Boolean(isError),
        timestamp,
      });
      saveSessionHistory();
    }
  }

  function restoreSessionConversation() {
    sessionHistory = loadSessionHistory();
    if (sessionHistory.length === 0) {
      renderWelcomeState();
      return;
    }

    chatMessages.replaceChildren();
    sessionHistory.forEach((entry) => {
      if (entry.role === "user") {
        appendUserMessage(entry.text, entry.timestamp, false);
      } else if (entry.role === "assistant") {
        appendAssistantMessage(entry, false);
      }
    });
  }

  function updateComposerState() {
    const len = messageInput.value.length;
    charCount.textContent = `${len} / 500`;
    sendBtn.disabled = isSending || !messageInput.value.trim();

    messageInput.style.height = "auto";
    messageInput.style.height = `${Math.min(messageInput.scrollHeight, 140)}px`;
  }

  function closeMobilePrompts() {
    promptsSidebar.classList.remove("is-open");
    promptsToggle.setAttribute("aria-expanded", "false");
  }

  async function submitQuestion(rawText) {
    const text = rawText.trim();
    if (!text || isSending) return;

    closeMobilePrompts();
    isSending = true;
    sendBtn.disabled = true;
    messageInput.value = "";
    updateComposerState();

    appendUserMessage(text);
    appendTypingIndicator();

    const controller = new AbortController();
    const timer = window.setTimeout(
      () => controller.abort(),
      REQUEST_TIMEOUT_MS
    );

    try {
      const response = await fetch(`${API_BASE}/chat`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Accept: "application/json",
        },
        body: JSON.stringify({ message: text, session_id: sessionId }),
        signal: controller.signal,
      });

      const payload = await response.json().catch(() => null);
      removeTypingIndicator();

      if (!response.ok || !payload || payload.success !== true) {
        const errMsg =
          payload?.message ||
          `Unable to get an answer (HTTP ${response.status}).`;
        appendAssistantMessage({ answer: errMsg, isError: true });
        return;
      }

      if (payload.session_id) {
        sessionId = payload.session_id;
        try {
          sessionStorage.setItem(SESSION_ID_KEY, sessionId);
        } catch {
          // Ignore storage errors
        }
      }

      appendAssistantMessage({
        answer: payload.answer,
        responseMode: payload.response_mode,
        matchedFaqId: payload.matched_faq_id,
        category: payload.category,
      });
    } catch (error) {
      removeTypingIndicator();
      const timedOut = error instanceof DOMException && error.name === "AbortError";
      appendAssistantMessage({
        answer: timedOut
          ? "The local AI model timed out while generating a response. Please try again."
          : `Cannot reach the Flask backend at ${API_BASE}. Ensure Flask and Ollama are running.`,
        isError: true,
      });
    } finally {
      window.clearTimeout(timer);
      isSending = false;
      updateComposerState();
      messageInput.focus();
    }
  }

  async function resetConversation() {
    sessionHistory = [];
    saveSessionHistory();
    renderWelcomeState();
    messageInput.focus();

    try {
      await fetch(`${API_BASE}/chat/reset`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session_id: sessionId }),
      });
    } catch {
      // Local state is already cleared even if backend is offline
    }
  }

  chatForm.addEventListener("submit", (event) => {
    event.preventDefault();
    submitQuestion(messageInput.value);
  });

  messageInput.addEventListener("input", updateComposerState);

  messageInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      submitQuestion(messageInput.value);
    }
  });

  clearChatBtn.addEventListener("click", resetConversation);

  promptsToggle.addEventListener("click", () => {
    const isOpen = promptsSidebar.classList.toggle("is-open");
    promptsToggle.setAttribute("aria-expanded", String(isOpen));
  });

  document.querySelectorAll(".prompt-item").forEach((btn) => {
    btn.addEventListener("click", () => {
      const question = btn.getAttribute("data-question") || btn.textContent;
      submitQuestion(question);
    });
  });

  document.addEventListener("DOMContentLoaded", () => {
    restoreSessionConversation();
    updateComposerState();
    checkBackendHealth();
  });
})();
