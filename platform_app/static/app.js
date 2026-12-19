const state = {
  register: false,
  user: null,
  documents: [],
  selectedDocuments: new Set(),
  conversationId: null,
  messages: [],
  image: null,
  lastUserId: null,
};

const $ = (id) => document.getElementById(id);
const authView = $("auth-view");
const appView = $("app-view");
const authForm = $("auth-form");

async function api(url, options = {}) {
  const response = await fetch(url, {
    credentials: "same-origin",
    ...options,
  });
  if (!response.ok) {
    let message = `Request failed (${response.status})`;
    try {
      const body = await response.json();
      message = body.detail || message;
    } catch {}
    throw new Error(message);
  }
  return response;
}

function renderStudyTools() {
  const select = $("tools-document");
  if (!select) return;
  const current = select.value;
  select.replaceChildren(new Option("Select a document", ""));
  for (const document of state.documents) {
    select.add(new Option(document.name, document.id));
  }
  if (state.documents.some((item) => item.id === current)) select.value = current;
  else if (state.documents.length) select.value = state.documents[0].id;
}

function showAuthError(message) {
  $("auth-error").textContent = message || "";
}

function setAuthMode(register) {
  state.register = register;
  $("login-tab").classList.toggle("active", !register);
  $("register-tab").classList.toggle("active", register);
  $("auth-submit").textContent = register ? "Create account" : "Sign in";
  $("password-hint").classList.toggle("hidden", !register);
  $("password").autocomplete = register ? "new-password" : "current-password";
  showAuthError("");
}

$("login-tab").addEventListener("click", () => setAuthMode(false));
$("register-tab").addEventListener("click", () => setAuthMode(true));

authForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  showAuthError("");
  const endpoint = state.register ? "/api/auth/register" : "/api/auth/login";
  try {
    const response = await api(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        email: $("email").value,
        password: $("password").value,
      }),
    });
    state.user = await response.json();
    await enterApp();
  } catch (error) {
    showAuthError(error.message);
  }
});

async function checkSession() {
  try {
    const response = await api("/api/auth/me");
    state.user = await response.json();
    await enterApp();
  } catch {
    authView.classList.remove("hidden");
    appView.classList.add("hidden");
  }
}

async function enterApp() {
  if (state.lastUserId !== state.user.id) {
    state.documents = [];
    state.selectedDocuments.clear();
    state.conversationId = null;
    state.messages = [];
    state.lastUserId = state.user.id;
  }
  authView.classList.add("hidden");
  appView.classList.remove("hidden");
  $("current-user").textContent = state.user.email;
  await Promise.all([loadDocuments(), loadConversations(), loadAnalytics()]);
  if (!state.conversationId) await createConversation();
}

$("logout").addEventListener("click", async () => {
  await api("/api/auth/logout", { method: "POST" });
  state.user = null;
  state.conversationId = null;
  state.messages = [];
  state.documents = [];
  state.selectedDocuments.clear();
  state.lastUserId = null;
  renderMessages();
  appView.classList.add("hidden");
  authView.classList.remove("hidden");
});

async function loadDocuments() {
  const response = await api("/api/documents");
  state.documents = await response.json();
  if (!state.conversationId && state.selectedDocuments.size === 0) {
    state.selectedDocuments = new Set(state.documents.map((item) => item.id));
  }
  renderDocuments();
  renderStudyTools();
}

function renderDocuments() {
  const list = $("document-list");
  list.replaceChildren();
  $("doc-count").textContent = String(state.documents.length);
  for (const document of state.documents) {
    const label = document.createElement("label");
    label.className = "document-item";
    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.checked = state.selectedDocuments.has(document.id);
    checkbox.addEventListener("change", () => {
      if (checkbox.checked) state.selectedDocuments.add(document.id);
      else state.selectedDocuments.delete(document.id);
      createConversation().catch((error) => alert(error.message));
    });
    const name = document.createElement("span");
    name.className = "document-name";
    name.append(document.name);
    const pages = document.createElement("small");
    pages.className = "document-pages";
    pages.textContent = `${document.pages || 0} pages`;
    name.append(pages);
    label.append(checkbox, name);
    list.append(label);
  }
}

$("refresh-docs").addEventListener("click", () => loadDocuments().catch(showUploadError));

function showUploadError(error) {
  $("upload-status").textContent = error.message || String(error);
}

$("pdf-upload").addEventListener("change", async (event) => {
  const file = event.target.files[0];
  if (!file) return;
  $("upload-status").textContent = "Uploading and indexing…";
  try {
    const body = new FormData();
    body.append("file", file);
    const response = await api("/api/documents", { method: "POST", body });
    const result = await response.json();
    state.selectedDocuments.add(result.id);
    $("upload-status").textContent = `Added ${result.name} (${result.pages} pages).`;
    await loadDocuments();
    await createConversation();
  } catch (error) {
    showUploadError(error);
  } finally {
    event.target.value = "";
  }
});

async function loadConversations() {
  const response = await api("/api/conversations");
  const conversations = await response.json();
  const select = $("conversation-select");
  select.replaceChildren(new Option("Recent conversations", ""));
  for (const item of conversations) {
    select.add(new Option(item.title, item.id));
  }
}

async function createConversation() {
  const response = await api("/api/conversations", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      title: "New conversation",
      document_ids: [...state.selectedDocuments],
    }),
  });
  const conversation = await response.json();
  state.conversationId = conversation.id;
  state.messages = [];
  $("conversation-title").textContent = "Ask your notes";
  renderMessages();
  await loadConversations();
  $("conversation-select").value = state.conversationId;
}

$("new-conversation").addEventListener("click", () => {
  createConversation().catch((error) => alert(error.message));
});

$("conversation-select").addEventListener("change", async (event) => {
  if (!event.target.value) return;
  try {
    const response = await api(`/api/conversations/${encodeURIComponent(event.target.value)}`);
    const conversation = await response.json();
    state.conversationId = conversation.id;
    state.messages = conversation.messages;
    state.selectedDocuments = new Set(conversation.document_ids);
    $("conversation-title").textContent = conversation.title;
    renderDocuments();
    renderMessages();
  } catch (error) {
    alert(error.message);
  }
});

function appendMessage(role, content, sources = []) {
  state.messages.push({ role, content, sources });
  renderMessages();
  return state.messages.length - 1;
}

function renderMessages() {
  const container = $("messages");
  container.replaceChildren();
  $("empty-state").classList.toggle("hidden", state.messages.length > 0);
  for (const message of state.messages) {
    const wrapper = document.createElement("article");
    wrapper.className = `message ${message.role}`;
    if (message.role === "assistant") {
      const label = document.createElement("div");
      label.className = "message-label";
      label.textContent = "HealthNotes AI";
      wrapper.append(label);
    }
    const bubble = document.createElement("div");
    bubble.className = "bubble";
    bubble.textContent = message.content;
    wrapper.append(bubble);
    if (message.sources?.length) {
      const sources = document.createElement("div");
      sources.className = "source-list";
      for (const source of message.sources) {
        const pill = document.createElement("span");
        pill.className = "source-pill";
        pill.textContent = `${source.document}, p. ${source.page}`;
        sources.append(pill);
      }
      wrapper.append(sources);
    }
    container.append(wrapper);
  }
  container.scrollTop = container.scrollHeight;
}

$("image-upload").addEventListener("change", (event) => {
  state.image = event.target.files[0] || null;
  $("image-name").textContent = state.image ? state.image.name : "";
});

$("chat-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const question = $("question").value.trim();
  if (!question || !state.conversationId) return;

  appendMessage("user", question);
  const assistantIndex = appendMessage("assistant", "");
  const assistant = state.messages[assistantIndex];
  $("send-button").disabled = true;
  $("latency-label").textContent = "Generating…";

  const body = new FormData();
  body.append("conversation_id", state.conversationId);
  body.append("question", question);
  if (state.image) body.append("image", state.image);
  $("question").value = "";

  try {
    const response = await api("/api/chat/stream", { method: "POST", body });
    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    let eventName = "message";

    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const events = buffer.split("\n\n");
      buffer = events.pop() || "";
      for (const eventText of events) {
        let payload = "";
        for (const line of eventText.split("\n")) {
          if (line.startsWith("event:")) eventName = line.slice(6).trim();
          if (line.startsWith("data:")) payload += line.slice(5).trim();
        }
        if (!payload) continue;
        const data = JSON.parse(payload);
        if (eventName === "sources") assistant.sources = data.sources || [];
        if (eventName === "token") assistant.content += data.text;
        if (eventName === "done") $("latency-label").textContent = `${data.latency_ms} ms`;
        if (eventName === "error") assistant.content += `\n\nError: ${data.message}`;
        renderMessages();
        eventName = "message";
      }
    }
    await loadConversations();
    if (state.image) {
      state.image = null;
      $("image-upload").value = "";
      $("image-name").textContent = "";
    }
    loadAnalytics().catch(() => {});
  } catch (error) {
    assistant.content = `Could not complete the request: ${error.message}`;
    renderMessages();
    $("latency-label").textContent = "";
  } finally {
    $("send-button").disabled = false;
  }
});

for (const suggestion of document.querySelectorAll(".suggestion")) {
  suggestion.addEventListener("click", () => {
    $("question").value = suggestion.textContent;
    $("question").focus();
  });
}

async function loadAnalytics() {
  const response = await api("/api/analytics");
  const data = await response.json();
  $("metric-requests").textContent = String(data.chat_requests);
  $("metric-success").textContent = String(data.successful_requests);
  $("metric-latency").textContent = `${data.average_latency_ms} ms`;
  $("metric-docs").textContent = String(data.documents_uploaded);
  const chart = $("usage-chart");
  chart.replaceChildren();
  const daily = data.daily_usage.slice(-14);
  const max = Math.max(1, ...daily.map((item) => item.requests));
  for (const item of daily) {
    const wrap = document.createElement("div");
    wrap.className = "bar-wrap";
    const label = document.createElement("span");
    label.className = "bar-label";
    label.textContent = String(item.requests);
    const bar = document.createElement("div");
    bar.className = "bar";
    bar.style.height = `${Math.max(3, (item.requests / max) * 125)}px`;
    bar.title = `${item.date}: ${item.requests} requests`;
    const date = document.createElement("span");
    date.className = "bar-label";
    date.textContent = item.date.slice(5);
    wrap.append(label, bar, date);
    chart.append(wrap);
  }
}

async function runDocumentTool(kind) {
  const documentId = $("tools-document").value;
  if (!documentId) {
    $("tools-result").textContent = "Upload and select a document first.";
    return;
  }
  $("tools-result").textContent = "Generating…";
  const button = kind === "summary" ? $("generate-summary") : $("generate-practice");
  button.disabled = true;
  try {
    const response = await api(`/api/documents/${encodeURIComponent(documentId)}/${kind}`, {
      method: "POST",
    });
    const result = await response.json();
    $("tools-result").textContent = kind === "summary" ? result.summary : result.questions;
  } catch (error) {
    $("tools-result").textContent = error.message;
  } finally {
    button.disabled = false;
  }
}

$("generate-summary").addEventListener("click", () => runDocumentTool("summary"));
$("generate-practice").addEventListener("click", () => runDocumentTool("practice"));

$("refresh-analytics").addEventListener("click", () => loadAnalytics().catch((error) => alert(error.message)));

for (const tab of document.querySelectorAll(".view-tab")) {
  tab.addEventListener("click", () => {
    for (const item of document.querySelectorAll(".view-tab")) item.classList.remove("active");
    for (const view of document.querySelectorAll(".view")) {
      view.classList.remove("active", "hidden");
    }
    tab.classList.add("active");
    $(tab.dataset.view).classList.add("active");
    if (tab.dataset.view === "analytics-view") loadAnalytics().catch(() => {});
  });
}

checkSession();
