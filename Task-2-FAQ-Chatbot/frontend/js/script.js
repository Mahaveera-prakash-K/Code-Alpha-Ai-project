(function () {
  const host = window.location.hostname || "localhost";
  const API_HEALTH_URL = `http://${host}:5001/api/health`;

  const statusDot = document.getElementById("status-dot");
  const statusText = document.getElementById("status-text");
  const statusDetails = document.getElementById("status-details");
  const retryBtn = document.getElementById("retry-btn");

  function setStatus(state, label, details) {
    statusDot.classList.remove("online", "offline");
    if (state === "online" || state === "offline") {
      statusDot.classList.add(state);
    }
    statusText.textContent = label;
    statusDetails.textContent = details;
  }

  async function checkBackendHealth() {
    setStatus("pending", "Checking backend...", "Connecting to Flask API...");
    try {
      const response = await fetch(API_HEALTH_URL, {
        method: "GET",
        headers: { Accept: "application/json" },
      });

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }

      const payload = await response.json();
      if (!payload || payload.success !== true) {
        throw new Error("Unexpected health response format");
      }

      const service = payload.data?.service || "FAQ Chatbot Backend";
      const version = payload.data?.version || "0.1.0";
      setStatus(
        "online",
        "Backend Online",
        `Connected to ${service} v${version} (${API_HEALTH_URL})`
      );
    } catch (error) {
      const reason = error instanceof Error ? error.message : "Network error";
      setStatus(
        "offline",
        "Backend Offline",
        `Unable to reach Flask API at ${API_HEALTH_URL} (${reason}).`
      );
    }
  }

  retryBtn.addEventListener("click", checkBackendHealth);
  document.addEventListener("DOMContentLoaded", checkBackendHealth);
})();
