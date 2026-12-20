/* ==========================================================================
   EcoBot – script.js
   Handles sending messages, showing replies, quick buttons, timestamps,
   auto-scroll, the typing indicator, clear chat and session history.
   ========================================================================== */

(() => {
  "use strict";

  const MAX_LEN = 500;                 // same limit as the server
  const STORAGE_KEY = "ecobot-history-v1";
  const MIN_TYPING_MS = 600;           // typing dots show at least this long
  const LOGO_URL = document.querySelector(".logo").getAttribute("src");

  // ----- Page elements -----
  const card = document.getElementById("chat-card");
  const chatLog = document.getElementById("chat-log");
  const form = document.getElementById("chat-form");
  const input = document.getElementById("user-input");
  const sendBtn = document.getElementById("send-btn");
  const clearBtn = document.getElementById("clear-btn");
  const quickButtons = document.getElementById("quick-buttons");
  const hint = document.getElementById("hint");

  // ----- State -----
  let history = [];    // every message of this session: {role, text, time, suggestions, error}
  let busy = false;    // true while waiting for EcoBot's reply
  let hintTimer = null;

  // ----- Small helpers -----
  const nowIso = () => new Date().toISOString();
  const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

  function formatTime(iso) {
    const date = new Date(iso);
    if (Number.isNaN(date.getTime())) return "";
    return date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  }

  function escapeHtml(text) {
    return text
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  // Turns EcoBot's plain text into safe HTML: **bold**, "• " bullet lists, paragraphs.
  function formatMessage(text) {
    const inline = (s) => s.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
    let html = "";
    let inList = false;

    for (const rawLine of escapeHtml(text).split("\n")) {
      const line = rawLine.trim();
      if (line.startsWith("• ")) {
        if (!inList) { html += "<ul>"; inList = true; }
        html += `<li>${inline(line.slice(2))}</li>`;
        continue;
      }
      if (inList) { html += "</ul>"; inList = false; }
      if (line) html += `<p>${inline(line)}</p>`;
    }
    if (inList) html += "</ul>";
    return html;
  }

  function scrollToBottom(smooth = true) {
    chatLog.scrollTo({ top: chatLog.scrollHeight, behavior: smooth ? "smooth" : "auto" });
  }

  function saveHistory() {
    try {
      sessionStorage.setItem(STORAGE_KEY, JSON.stringify(history));
    } catch (err) { /* storage unavailable – the chat still works */ }
  }

  function showHint(message) {
    hint.textContent = message;
    clearTimeout(hintTimer);
    hintTimer = setTimeout(() => { hint.textContent = ""; }, 3000);
  }

  function shakeInput() {
    form.classList.remove("shake");
    void form.offsetWidth;            // restart the animation
    form.classList.add("shake");
  }

  function setBusy(value) {
    busy = value;
    sendBtn.disabled = value;
    card.classList.toggle("is-busy", value);
  }

  // ----- Building the message bubbles -----
  function createAvatar() {
    const img = document.createElement("img");
    img.className = "avatar";
    img.src = LOGO_URL;
    img.alt = "";
    return img;
  }

  function buildFollowups(suggestions) {
    const box = document.createElement("div");
    box.className = "followups";
    suggestions.forEach((question) => {
      const chip = document.createElement("button");
      chip.type = "button";
      chip.className = "chip";
      chip.textContent = question;
      chip.dataset.question = question;
      box.appendChild(chip);
    });
    return box;
  }

  function renderMessage(entry, showSuggestions) {
    const row = document.createElement("div");
    row.className = `msg ${entry.role}`;

    const wrap = document.createElement("div");
    wrap.className = "bubble-wrap";

    const bubble = document.createElement("div");
    bubble.className = "bubble" + (entry.error ? " error" : "");
    if (entry.role === "user") {
      const p = document.createElement("p");
      p.textContent = entry.text;           // textContent keeps user text safe
      bubble.appendChild(p);
    } else {
      bubble.innerHTML = formatMessage(entry.text);   // text was escaped first
    }

    const time = document.createElement("div");
    time.className = "time";
    time.textContent = formatTime(entry.time);

    wrap.append(bubble, time);
    if (showSuggestions && Array.isArray(entry.suggestions) && entry.suggestions.length) {
      wrap.appendChild(buildFollowups(entry.suggestions));
    }

    if (entry.role === "bot") row.appendChild(createAvatar());
    row.appendChild(wrap);
    chatLog.appendChild(row);
  }

  function addEntry(entry) {
    // Only the newest bot message keeps its follow-up buttons
    chatLog.querySelectorAll(".followups").forEach((el) => el.remove());
    history.push(entry);
    saveHistory();
    renderMessage(entry, true);
    scrollToBottom();
  }

  // ----- Typing indicator -----
  function showTyping() {
    const row = document.createElement("div");
    row.className = "msg bot typing";
    row.id = "typing";
    row.setAttribute("aria-label", "EcoBot is typing");
    row.appendChild(createAvatar());
    const bubble = document.createElement("div");
    bubble.className = "bubble";
    bubble.innerHTML = "<span></span><span></span><span></span>";
    row.appendChild(bubble);
    chatLog.appendChild(row);
    scrollToBottom();
  }

  function hideTyping() {
    const el = document.getElementById("typing");
    if (el) el.remove();
  }

  // ----- Talking to the Flask server -----
  async function sendMessage(rawText) {
    if (busy) return;

    const text = rawText.trim();
    if (!text) {
      shakeInput();
      showHint("Please type a question first.");
      return;
    }
    if (text.length > MAX_LEN) {
      shakeInput();
      showHint(`Please keep your message under ${MAX_LEN} characters.`);
      return;
    }

    setBusy(true);
    addEntry({ role: "user", text, time: nowIso() });
    input.value = "";
    showTyping();
    const started = Date.now();

    try {
      const response = await fetch("/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: text }),
      });

      let data = {};
      try { data = await response.json(); } catch (err) { data = {}; }

      await wait(Math.max(0, MIN_TYPING_MS - (Date.now() - started)));
      hideTyping();

      if (!response.ok || !data.reply) {
        addEntry({
          role: "bot",
          text: data.error || "Sorry, something went wrong. Please try again.",
          time: nowIso(),
          error: true,
        });
      } else {
        addEntry({
          role: "bot",
          text: data.reply,
          suggestions: data.suggestions || [],
          time: nowIso(),
        });
      }
    } catch (err) {
      await wait(Math.max(0, MIN_TYPING_MS - (Date.now() - started)));
      hideTyping();
      addEntry({
        role: "bot",
        text: "I can't reach the EcoBot server right now. Please check that it is running and try again.",
        time: nowIso(),
        error: true,
      });
    } finally {
      setBusy(false);
      if (!window.matchMedia("(pointer: coarse)").matches) input.focus();
    }
  }

  async function loadWelcome() {
    try {
      const response = await fetch("/welcome");
      const data = await response.json();
      addEntry({ role: "bot", text: data.reply, suggestions: data.suggestions || [], time: nowIso() });
    } catch (err) {
      addEntry({
        role: "bot",
        text: "Hello! I'm **EcoBot** 🌿. I couldn't load my full welcome message, but you can still ask me a question.",
        time: nowIso(),
      });
    }
  }

  function clearChat() {
    if (busy) return;
    history = [];
    try { sessionStorage.removeItem(STORAGE_KEY); } catch (err) { /* ignore */ }
    chatLog.innerHTML = "";
    hint.textContent = "";
    loadWelcome();
  }

  // Bring back the conversation after a page refresh (same browser tab)
  function restoreHistory() {
    try {
      const saved = JSON.parse(sessionStorage.getItem(STORAGE_KEY) || "[]");
      if (!Array.isArray(saved)) return false;
      history = saved.filter(
        (e) => e && (e.role === "user" || e.role === "bot") && typeof e.text === "string"
      );
      if (!history.length) return false;
      history.forEach((entry, i) => renderMessage(entry, i === history.length - 1));
      scrollToBottom(false);
      return true;
    } catch (err) {
      history = [];
      return false;
    }
  }

  // ----- Events -----
  // Send button and Enter key both submit the form
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    sendMessage(input.value);
  });

  // Quick question buttons
  quickButtons.addEventListener("click", (event) => {
    const button = event.target.closest("button[data-question]");
    if (button) sendMessage(button.dataset.question);
  });

  // Follow-up chips inside the chat
  chatLog.addEventListener("click", (event) => {
    const chip = event.target.closest(".chip");
    if (chip) sendMessage(chip.dataset.question);
  });

  clearBtn.addEventListener("click", clearChat);

  // ----- Start -----
  if (!restoreHistory()) loadWelcome();
  if (!window.matchMedia("(pointer: coarse)").matches) input.focus();
})();
