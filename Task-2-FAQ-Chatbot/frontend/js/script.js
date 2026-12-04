(function () {
  const SESSION_STORAGE_KEY = "codealpha-faq-session-history";
  const REQUEST_TIMEOUT_MS = 15000;

  function resolveApiBase() {
    const configured = window.FAQ_CHATBOT_CONFIG?.API_BASE_URL?.trim();
    if (configured) {
      return configured.replace(/\/+$/, "");
    }
    const host = window.location.hostname;
    if (host === "localhost" || host === "127.0.0.1") {
      return `http://${host}:5001/api`;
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

  const STARTER_QUESTIONS = [
    "How long does the CodeAlpha internship last?",
    "How do I submit my completed CodeAlpha tasks?",
    "Why does my frontend get a CORS error when calling Flask?",
    "When will I receive my CodeAlpha internship completion certificate?",
  ];

  function loadSessionHistory() {
    try {
      const raw = sessionStorage.getItem(SESSION_STORAGE_KEY);
      if (!raw) return [];
      const parsed = JSON.parse(raw);
      return Array.isArray(parsed) ? parsed : [];
    } catch {
      return [];
    }
  }

  function saveSessionHistory() {
    try {
      sessionStorage.setItem(SESSION_STORAGE_KEY, JSON.stringify(sessionHistory));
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
      const count = payload.data?.faq_count;
      setStatus("online", count ? `Ready (${count} FAQs)` : "Ready");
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
    heading.textContent = "Ask anything about the CodeAlpha AI internship";

    const body = document.createElement("p");
    body.className = "welcome-body";
    body.textContent =
      "Get instant answers on task deadlines, GitHub setup, Flask and React configuration, and certificate verification.";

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

  function appendUserMessage(text, persist = true) {
    removeWelcomeState();
    const row = document.createElement("div");
    row.className = "message-row user";

    const bubble = document.createElement("div");
    bubble.className = "message-bubble";
    bubble.textContent = text;

    row.appendChild(bubble);
    chatMessages.appendChild(row);
    scrollToBottom();

    if (persist) {
      sessionHistory.push({ role: "user", text });
      saveSessionHistory();
    }
  }

  function appendTypingIndicator() {
    const row = document.createElement("div");
    row.className = "message-row assistant";
    row.id = "typing-indicator";

    const bubble = document.createElement("div");
    bubble.className = "message-bubble";
    bubble.setAttribute("aria-label", "Assistant is finding an answer");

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
    { answer, category, similarityScore, isFallback, isError },
    persist = true
  ) {
    removeWelcomeState();
    const row = document.createElement("div");
    row.className = "message-row assistant";
    if (isFallback) row.classList.add("is-fallback");
    if (isError) row.classList.add("is-error");

    const bubble = document.createElement("div");
    bubble.className = "message-bubble";
    bubble.textContent = answer;
    row.appendChild(bubble);

    const footer = document.createElement("div");
    footer.className = "message-footer";

    if (isFallback && !isError) {
      const fallbackTag = document.createElement("span");
      fallbackTag.className = "meta-tag";
      fallbackTag.textContent = "No close FAQ match";
      footer.appendChild(fallbackTag);
    }

    if (category) {
      const catTag = document.createElement("span");
      catTag.className = "meta-tag";
      catTag.textContent = category;
      footer.appendChild(catTag);
    }

    if (typeof similarityScore === "number") {
      const scoreTag = document.createElement("span");
      scoreTag.textContent = `Match score: ${similarityScore.toFixed(2)}`;
      footer.appendChild(scoreTag);
    }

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

    if (footer.childNodes.length > 0) {
      row.appendChild(footer);
    }

    chatMessages.appendChild(row);
    scrollToBottom();

    if (persist) {
      sessionHistory.push({
        role: "assistant",
        answer,
        category: category || null,
        similarityScore:
          typeof similarityScore === "number" ? similarityScore : null,
        isFallback: Boolean(isFallback),
        isError: Boolean(isError),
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
        appendUserMessage(entry.text, false);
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
        body: JSON.stringify({ message: text }),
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

      appendAssistantMessage({
        answer: payload.answer,
        category: payload.category,
        similarityScore: payload.similarity_score,
        isFallback: Boolean(payload.fallback),
      });
    } catch (error) {
      removeTypingIndicator();
      const timedOut = error instanceof DOMException && error.name === "AbortError";
      appendAssistantMessage({
        answer: timedOut
          ? "The request timed out while waiting for the server. Please try again."
          : `Cannot reach the Flask backend at ${API_BASE}. Start the backend server and try again.`,
        isError: true,
      });
    } finally {
      window.clearTimeout(timer);
      isSending = false;
      updateComposerState();
      messageInput.focus();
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

  clearChatBtn.addEventListener("click", () => {
    sessionHistory = [];
    saveSessionHistory();
    renderWelcomeState();
    messageInput.focus();
  });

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
