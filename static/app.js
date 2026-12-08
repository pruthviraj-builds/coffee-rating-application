// Calls the Flask API and returns { ok, status, data }. It never throws, so one place handles every error.
async function api(method, url, body) {
  const options = { method, headers: {} };
  if (body !== undefined) {
    options.headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(body);
  }
  try {
    const res = await fetch(url, options);
    const data = await res.json().catch(() => null);
    return { ok: res.ok, status: res.status, data };
  } catch (err) {
    return { ok: false, status: 0, data: { error: "Cannot reach the server. Is it running?" } };
  }
}

// Picks a readable message from an error reply such as {"error": "..."} or {"errors": {"name": "..."}}.
function errorText(data) {
  if (data && typeof data.error === "string") return data.error;
  if (data && data.errors && typeof data.errors === "object") return Object.values(data.errors).join(" ");
  return "Something went wrong. Please try again.";
}

const list = document.getElementById("items");
const message = document.getElementById("message");
const totalVotesEl = document.getElementById("total-votes");

let items = [];
const coffeeMeta = new Map();
const cardById = new Map();
const pendingById = new Map();

function setMessage(text, isError = false) {
  message.textContent = text;
  message.className = isError ? "message error" : "message";
}

async function loadMetadata() {
  if (coffeeMeta.size > 0) return;
  try {
    const res = await fetch("/static/coffees.json");
    if (!res.ok) return;
    const entries = await res.json();
    if (!Array.isArray(entries)) return;
    for (const entry of entries) {
      if (entry && typeof entry.name === "string") {
        coffeeMeta.set(entry.name, entry);
      }
    }
  } catch {
    // Metadata icons and descriptions are optional enhancements.
  }
}

function createCard(item) {
  const meta = coffeeMeta.get(item.name);

  const li = document.createElement("li");
  li.dataset.itemId = String(item.id);

  if (meta && typeof meta.icon === "string") {
    const img = document.createElement("img");
    img.src = meta.icon;
    img.alt = "";
    img.width = 48;
    img.height = 48;
    li.append(img);
  }

  const nameBox = document.createElement("div");
  nameBox.className = "name";

  const titleRow = document.createElement("div");
  titleRow.className = "title-row";

  const title = document.createElement("span");
  title.className = "title";
  title.textContent = item.name;

  const badge = document.createElement("span");
  badge.className = "badge";
  badge.textContent = "Leader";
  badge.hidden = true;

  titleRow.append(title, badge);
  nameBox.append(titleRow);

  if (meta && typeof meta.description === "string") {
    const desc = document.createElement("small");
    desc.textContent = meta.description;
    nameBox.append(desc);
  }

  const votesGroup = document.createElement("span");
  votesGroup.className = "votes-group";

  const votesEl = document.createElement("span");
  votesEl.className = "votes";

  const unitEl = document.createElement("span");
  unitEl.className = "votes-unit";

  votesGroup.append(votesEl, unitEl);

  const button = document.createElement("button");
  button.type = "button";
  button.textContent = "Vote";
  button.dataset.itemId = String(item.id);
  button.setAttribute("aria-label", `Vote for ${item.name}`);
  button.addEventListener("click", () => vote(item.id));

  li.append(nameBox, votesGroup, button);

  return { li, votesEl, unitEl, badge };
}

function render() {
  const activeItemId = document.activeElement?.dataset?.itemId;
  const sorted = [...items].sort((a, b) => b.votes - a.votes || a.name.localeCompare(b.name));
  const seenIds = new Set();
  let totalVotes = 0;

  sorted.forEach((item, index) => {
    totalVotes += item.votes;
    seenIds.add(item.id);

    let card = cardById.get(item.id);
    if (!card) {
      card = createCard(item);
      cardById.set(item.id, card);
    }

    const isLeader = index === 0 && item.votes > 0;
    card.li.classList.toggle("leader", isLeader);
    card.badge.hidden = !isLeader;
    card.votesEl.textContent = String(item.votes);
    card.unitEl.textContent = item.votes === 1 ? "vote" : "votes";

    const currentAtPosition = list.children[index];
    if (currentAtPosition !== card.li) {
      list.insertBefore(card.li, currentAtPosition || null);
    }
  });

  for (const [id, card] of cardById.entries()) {
    if (!seenIds.has(id)) {
      card.li.remove();
      cardById.delete(id);
    }
  }

  if (totalVotesEl) {
    totalVotesEl.textContent = `${totalVotes} total ${totalVotes === 1 ? "vote" : "votes"}`;
  }

  if (activeItemId && document.activeElement?.dataset?.itemId !== activeItemId) {
    const btn = list.querySelector(`button[data-item-id="${CSS.escape(activeItemId)}"]`);
    if (btn) btn.focus({ preventScroll: true });
  }
}

async function loadItems() {
  const [, result] = await Promise.all([loadMetadata(), api("GET", "/items")]);
  if (!result.ok || !Array.isArray(result.data)) {
    setMessage(errorText(result.data), true);
    return;
  }
  setMessage("");
  items = result.data;
  render();
}

async function vote(id) {
  const pending = (pendingById.get(id) || 0) + 1;
  pendingById.set(id, pending);

  const result = await api("POST", `/items/${id}/vote`);

  const remaining = Math.max(0, (pendingById.get(id) || 1) - 1);
  pendingById.set(id, remaining);

  if (!result.ok || !result.data || typeof result.data.votes !== "number") {
    setMessage(errorText(result.data), true);
    return;
  }

  setMessage("");
  const idx = items.findIndex((item) => item.id === id);
  if (idx === -1) {
    await loadItems();
    return;
  }

  // Only replace if this reply is at least as recent as the displayed server count;
  // if replies arrive out of order during rapid clicking, sync once in-flight requests settle.
  if (result.data.votes >= items[idx].votes) {
    items[idx] = result.data;
    render();
  } else if (remaining === 0) {
    await loadItems();
  }
}

loadItems();
