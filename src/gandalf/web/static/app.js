// Gandalf's page: one connection, a sidebar of chats, and three views: a chat, the Signal Fires, or the mithril threads.
// The open view lives in the address (?chat=ID or ?view=fires|threads); the # is kept for the personal link's key.
import "./enter.js";
import { $, el, icon, icons, json } from "./dom.js";
import { chatView } from "./chat.js";
import { firesView } from "./fires.js";
import { liveView } from "./live.js";
import { recordDrawer } from "./record.js";
import { sidebar } from "./sidebar.js";
import { threadsView } from "./threads.js";

icons();
const state = { view: "chat", chat: "", turn: "", working: false };  // turn: the chat a running turn belongs to
const NEEDS_YOU = ["approval", "keyhole", "signin", "choice"];
let socket, queue = Promise.resolve();

const send = message => socket?.readyState === WebSocket.OPEN && socket.send(JSON.stringify(message));
const chat = chatView({ send, say });
const side = sidebar({ go });
const fires = firesView({ idea: text => go({ chat: "" }).then(() => chat.say(text)) });
const threads = threadsView(startChat);
const PAGES = { fires: "Signal Fires", threads: "Mithril threads" };
const record = recordDrawer();
const live = liveView();

function status(now) {
  const words = { ready: "Ready", working: "Working", offline: "Reconnecting", connecting: "Connecting" };
  Object.assign($("#status"), { textContent: words[now] }).dataset.state = now;
  $("#send").disabled = now !== "ready";
}

function say(text) {
  if (state.working || socket?.readyState !== WebSocket.OPEN) return false;
  Object.assign(state, { turn: state.chat, working: true });
  status("working");
  send({ text, chat: state.chat });
  return true;
}

const address = () => (PAGES[state.view] ? `/?view=${state.view}` : state.chat ? `/?chat=${state.chat}` : "/");
function fromAddress() {
  const asked = new URLSearchParams(location.search);
  return PAGES[asked.get("view")] ? { view: asked.get("view") } : { chat: asked.get("chat") || "" };
}

function title(text, renamable) {
  const heading = Object.assign($("#title"), { textContent: text, title: renamable ? "Click to rename" : "", tabIndex: renamable ? 0 : -1 });
  heading.classList.toggle("renamable", renamable);
  document.title = `${text} · Gandalf`;
}

function startChat(text) {  // a new chat with the request ready to send
  go({});
  chat.draft(text);
}

async function go(where, remember = true) {
  Object.assign(state, { view: where.view || "chat", chat: where.chat || "" });
  if (remember) history.pushState(null, "", address());
  menu(false);
  live.hide();
  $("#chat-view").hidden = state.view !== "chat";
  for (const page in PAGES) {
    $(`#${page}-view`).hidden = state.view !== page;
    $(`#to-${page}`).classList.toggle("on", state.view === page);
  }
  side.render(state.view === "chat" ? state.chat : "");
  if (PAGES[state.view]) title(PAGES[state.view], false);
  if (state.view === "fires") return count(await fires.refresh());
  if (state.view === "threads") return tally(await threads.refresh());
  const events = state.chat ? await json(`/chats/${state.chat}`) : [];
  if (!events) {  // a chat that is not there (any more)
    state.chat = "";
    history.replaceState(null, "", address());
  }
  chat.open(events || []);
  title(state.chat ? side.title(state.chat) || "Chat" : "New chat", Boolean(state.chat));
  seeHere();
  if (matchMedia("(min-width: 821px)").matches) chat.focus();
}
addEventListener("popstate", () => go(fromAddress(), false));

async function receive(event) {
  if (event.type === "chat") {  // the first message of a new chat gave it an id
    state.turn = event.id;
    if (state.view === "chat" && !state.chat) {
      state.chat = event.id;
      history.replaceState(null, "", address());
      title(event.title, true);
    }
    return side.refresh(state.view === "chat" ? state.chat : "");
  }
  if (event.type === "fire") {  // already kept in its chat by the server
    if (state.view === "chat" && event.chat && state.chat === event.chat) { chat.show(event); seeHere(); }
    else toast(event);
    side.refresh(state.view === "chat" ? state.chat : "");
    return count(await fires.refresh());
  }
  if (NEEDS_YOU.includes(event.type) && (state.view !== "chat" || state.chat !== state.turn)) await go({ chat: state.turn });
  if (state.view === "chat" && state.chat === state.turn) chat.show(event);
  if (event.type === "cast") live.watch(event.rune);
  if (["say", "error"].includes(event.type)) {
    if (state.chat === state.turn) seeHere();
    state.working = false;
    status("ready");
    live.stop();
    side.refresh(state.view === "chat" ? state.chat : "");
  }
  record.refresh();
}

// The chat on screen has been looked at: its new answers are read, so the sidebar drops their mark.
function seeHere() {
  if (state.view !== "chat" || !state.chat) return;
  json(`/chats/${state.chat}/seen`, {}).then(() => side.refresh(state.chat));
}

function connect() {
  status("connecting");
  socket = new WebSocket(`${location.protocol === "https:" ? "wss" : "ws"}://${location.host}/chat`);
  socket.onopen = () => status("ready");
  socket.onmessage = message => {
    const event = JSON.parse(message.data);
    queue = queue.then(() => receive(event)).catch(console.error);
  };
  socket.onclose = () => {  // a closed chat approves nothing, so a running turn ends here
    state.working = false;
    status("offline");
    setTimeout(connect, 1500);
  };
}

function count(lit) {
  Object.assign($("#fire-count"), { textContent: lit, hidden: !lit });
}

function tally(connected) {
  Object.assign($("#thread-count"), { textContent: connected, hidden: !connected });
}

function toast({ name, text, chat: where }) {
  const node = $("#toasts").appendChild(el("div", "toast"));
  const body = el("div");
  body.append(el("b", "", `Signal Fire · ${name.replaceAll("_", " ")}`), el("span", "", text));
  node.append(icon("flame"), body);
  node.onclick = () => { node.remove(); go(where ? { chat: where } : { view: "fires" }); };
  setTimeout(() => node.remove(), 9000);
}

// Renaming: click the title, type, Enter keeps it, Escape does not.
const heading = $("#title");
heading.addEventListener("keydown", key => { if (key.key === "Enter" && !heading.isContentEditable) heading.click(); });
heading.onclick = () => {
  if (!heading.classList.contains("renamable") || heading.isContentEditable) return;
  const before = heading.textContent;
  heading.contentEditable = "true";
  getSelection().selectAllChildren(heading);
  heading.onkeydown = key => {
    if (key.key === "Enter") { key.preventDefault(); heading.blur(); }
    if (key.key === "Escape") { heading.textContent = before; heading.blur(); }
  };
  heading.onblur = async () => {
    heading.contentEditable = "false";
    const now = heading.textContent.trim();
    if (!now || now === before) return title(before, true);
    title(now, true);
    await json(`/chats/${state.chat}/title`, { title: now });
    side.refresh(state.chat);
  };
};

// The sidebar on a phone, the theme, and the keyboard.
function menu(open) {
  document.body.classList.toggle("menu-open", open);
  $("#scrim").hidden = !open;
}
$("#menu").onclick = () => menu(true);
$("#scrim").onclick = () => menu(false);
$("#new").onclick = () => go({ chat: "" });
for (const page in PAGES) $(`#to-${page}`).onclick = click => { click.preventDefault(); go({ view: page }); };
$("#theme").onclick = () => {
  const next = { auto: "light", light: "dark", dark: "auto" }[document.documentElement.dataset.theme] || "auto";
  document.documentElement.dataset.theme = next;
  localStorage.setItem("theme", next);
  $("#theme").title = `Theme: ${next}`;
};
addEventListener("keydown", key => {
  if ((key.metaKey || key.ctrlKey) && key.key.toLowerCase() === "k") { key.preventDefault(); go({ chat: "" }); }
  if (key.key === "Escape") { record.close(); menu(false); }
  if (key.key === "/" && !/INPUT|TEXTAREA/.test(document.activeElement.tagName) && !document.activeElement.isContentEditable) {
    key.preventDefault();
    chat.focus();
  }
});

json("/me").then(me => {
  if (me?.name) Object.assign($("#me-name"), { textContent: me.name });
  $("#avatar").textContent = (me?.name || "You")[0].toUpperCase();
});
await side.refresh();
await go(fromAddress(), false);
count((await json("/fires"))?.length || 0);
tally((await json("/threads"))?.apps?.length || 0);
connect();
