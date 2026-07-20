// Universal AI Assistant — frontend chat logic (vanilla JS, no build step)

const messagesEl = document.getElementById("messages");
const inputEl = document.getElementById("messageInput");
const sendBtn = document.getElementById("sendBtn");
const clearBtn = document.getElementById("clearBtn");
const themeToggle = document.getElementById("themeToggle");
const typingIndicator = document.getElementById("typingIndicator");
const welcomeMessage = document.getElementById("welcomeMessage");
const chatArea = document.getElementById("chatArea");

let conversationId = null;

// ---------- Theme (dark mode) ----------
function initTheme() {
  const saved = localStorage.getItem("theme");
  // NOTE: for a Claude Artifact this would need to avoid localStorage, but
  // this is a standalone deployed app served from your own backend, where
  // localStorage works normally in the browser.
  const theme = saved || (window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
  document.documentElement.setAttribute("data-theme", theme);
  themeToggle.textContent = theme === "dark" ? "☀️" : "🌙";
}

themeToggle.addEventListener("click", () => {
  const current = document.documentElement.getAttribute("data-theme");
  const next = current === "dark" ? "light" : "dark";
  document.documentElement.setAttribute("data-theme", next);
  localStorage.setItem("theme", next);
  themeToggle.textContent = next === "dark" ? "☀️" : "🌙";
});

initTheme();

// ---------- Auto-resize textarea ----------
inputEl.addEventListener("input", () => {
  inputEl.style.height = "auto";
  inputEl.style.height = Math.min(inputEl.scrollHeight, 150) + "px";
});

// ---------- Keyboard shortcuts ----------
inputEl.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
});

document.addEventListener("keydown", (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key === "k") {
    e.preventDefault();
    clearConversation();
  }
});

clearBtn.addEventListener("click", clearConversation);
sendBtn.addEventListener("click", sendMessage);

function clearConversation() {
  messagesEl.innerHTML = "";
  conversationId = null;
  welcomeMessage.style.display = "block";
}

function formatTime(date) {
  return date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

function appendMessage(role, content, timestamp) {
  welcomeMessage.style.display = "none";

  const messageDiv = document.createElement("div");
  messageDiv.className = `message ${role}`;

  const bubble = document.createElement("div");
  bubble.className = "bubble";
  // marked.js renders Markdown (code blocks, lists, bold, etc.)
  bubble.innerHTML = typeof marked !== "undefined" ? marked.parse(content) : content;

  const meta = document.createElement("div");
  meta.className = "message-meta";

  const time = document.createElement("span");
  time.textContent = formatTime(timestamp);
  meta.appendChild(time);

  if (role === "assistant") {
    const copyBtn = document.createElement("button");
    copyBtn.className = "copy-btn";
    copyBtn.textContent = "Copy";
    copyBtn.addEventListener("click", () => {
      navigator.clipboard.writeText(content);
      copyBtn.textContent = "Copied!";
      setTimeout(() => (copyBtn.textContent = "Copy"), 1500);
    });
    meta.appendChild(copyBtn);
  }

  messageDiv.appendChild(bubble);
  messageDiv.appendChild(meta);
  messagesEl.appendChild(messageDiv);

  chatArea.scrollTop = chatArea.scrollHeight; // auto-scroll
}

async function sendMessage() {
  const text = inputEl.value.trim();
  if (!text) return;

  appendMessage("user", text, new Date());
  inputEl.value = "";
  inputEl.style.height = "auto";
  sendBtn.disabled = true;
  typingIndicator.style.display = "flex";
  chatArea.scrollTop = chatArea.scrollHeight;

  try {
    const response = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message: text,
        conversation_id: conversationId,
      }),
    });

    if (!response.ok) {
      const errBody = await response.json().catch(() => ({}));
      throw new Error(errBody.detail || `Request failed (${response.status})`);
    }

    const data = await response.json();
    conversationId = data.conversation_id;
    appendMessage("assistant", data.response, new Date(data.timestamp));
  } catch (err) {
    appendMessage("assistant", `⚠️ ${err.message || "Something went wrong. Please try again."}`, new Date());
  } finally {
    typingIndicator.style.display = "none";
    sendBtn.disabled = false;
    inputEl.focus();
  }
}
