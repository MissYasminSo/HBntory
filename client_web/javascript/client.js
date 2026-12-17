// ---- Settings: change these to match your setup ----
const BASE_URL = "http://localhost:4000";   // where `adk api_server` is running
const APP_NAME = "ai_agent";                // your agent folder name

const BACKOFFICE = "../../backoffice/login.html";
// ----------------------------------------------------

const log = document.getElementById("log");
const form = document.getElementById("form");
const input = document.getElementById("input");
const sendBtn = document.getElementById("send");

const uid = () => (crypto.randomUUID ? crypto.randomUUID() : String(Date.now()) + Math.random().toString(16).slice(2));

let userId = "web-" + uid().slice(0, 8);
try {
  userId = sessionStorage.getItem("adk_user") || userId;
  sessionStorage.setItem("adk_user", userId);
} catch (e) {}
let sessionId = null;
let busy = false;

function addMessage(text, cls) {
  const empty = document.getElementById("empty");
  if (empty) empty.remove();
  const el = document.createElement("div");
  el.className = "msg " + cls;
  el.textContent = text;
  log.appendChild(el);
  log.scrollTop = log.scrollHeight;
  return el;
}

async function httpError(res) {
  const body = await res.text().catch(() => "");
  return new Error(`Request failed: POST ${res.url}\nStatus: ${res.status} ${res.statusText}\nReply: ${body.slice(0, 300) || "(empty)"}`);
}

async function ensureSession() {
  if (sessionId) return;
  const id = "s-" + uid();
  const res = await fetch(`${BASE_URL}/apps/${APP_NAME}/users/${userId}/sessions/${id}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: "{}",
  });
  if (!res.ok) throw await httpError(res);
  sessionId = id;
}

// Pull the agent's final text out of the list of events ADK returns.
function extractAnswer(events) {
  for (let i = events.length - 1; i >= 0; i--) {
    const e = events[i];
    if (e.author === "user") continue;
    const parts = (e.content && e.content.parts) || [];
    const text = parts.map(p => p.text || "").join("").trim();
    if (text) return text;
  }
  return "";
}

async function ask(question) {
  await ensureSession();
  const res = await fetch(`${BASE_URL}/run`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      app_name: APP_NAME,
      user_id: userId,
      session_id: sessionId,
      new_message: { role: "user", parts: [{ text: question }] },
    }),
  });
  if (!res.ok) throw await httpError(res);
  return extractAnswer(await res.json());
}

form.addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const question = input.value.trim();
  if (!question || busy) return;

  busy = true; sendBtn.disabled = true;
  input.value = ""; input.style.height = "auto";
  addMessage(question, "user");
  const pending = addMessage("Thinking...", "bot typing");

  try {
    const answer = await ask(question);
    pending.className = "msg bot";
    pending.textContent = answer || "(The agent returned no text.)";
  } catch (err) {
    pending.className = "msg error";
    pending.textContent = err.message.includes("Failed to fetch")
      ? "Can't reach the agent server. Is `adk api_server` running, and does --allow_origins include this page's address?"
      : err.message;
  } finally {
    busy = false; sendBtn.disabled = false;
    log.scrollTop = log.scrollHeight;
    input.focus();
  }
});

// Enter sends, Shift+Enter makes a new line; textarea grows with content.
input.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); form.requestSubmit(); }
});
input.addEventListener("input", () => {
  input.style.height = "auto";
  input.style.height = Math.min(input.scrollHeight, 140) + "px";
});

document.getElementById("new").addEventListener("click", () => {
  if (busy) return;
  sessionId = null;
  log.innerHTML = '<div class="empty" id="empty">Ask a question to get started.</div>';
  input.focus();
});

document.getElementById("backoffice").addEventListener("click", () => {
  window.location.href = BACKOFFICE;
})
