// Gandalf's page: one connection, a sidebar of chats, and the views: a chat, the Signal Fires, the mithril
// threads or the Chronicle. The open view lives in the address (?chat=ID or ?view=NAME); the # is kept for the personal link's key.
import "./enter.js";
import "./orb.js";
import * as sounds from "./sounds.js";
import { $, copied, dismiss, el, icons, json, moved } from "./dom.js";
import { attention } from "./attention.js";
import { chatView } from "./chat.js";
import { chrome } from "./chrome.js";
import { chronicleView } from "./chronicle.js";
import { horizonView } from "./horizon.js";
import { composer } from "./composer.js";
import { firesView } from "./fires.js";
import { gauge } from "./gauge.js";
import { liveView } from "./live.js";
import { quoting } from "./quote.js";
import { recordDrawer } from "./record.js";
import { renaming } from "./rename.js";
import { sidebar } from "./sidebar.js";
import { spellsView } from "./spells.js";
import { strongboxView } from "./strongbox.js";
import { threadsView } from "./threads.js";
import { watchView } from "./watch.js";

icons();
// turn: the chat a running turn belongs to. waits: the kind of card that waits on the user there. cards: its events, to show it again.
const state = { view: "chat", chat: "", turn: "", working: false, waits: "", cards: [], name: "", mood: "", lighting: false };
const PAGES = { fires: "Signal Fires", threads: "Mithril threads", spells: "Spells", strongbox: "Strong Box", horizon: "Horizon", chronicle: "Chronicle", watch: "Watch" };
const STATUS = { ready: "Ready", working: "Working", needs: "Needs you", offline: "Reconnecting", connecting: "Connecting" };
const FORGE = "save_spell";  // the rune that saves a spell: Gandalf forges it
const SIGNAL = "fires.light";  // the rune that lights a Signal Fire: once it is approved, he kindles the flame
const CARDS = { approval: "Gandalf needs your approval", choice: "Gandalf has a question", keyhole: "Gandalf needs a key", signin: "Gandalf needs you to sign in",
  handover: "Gandalf hands you the browser" };
let socket, queue = Promise.resolve();

const send = message => socket?.readyState === WebSocket.OPEN && socket.send(JSON.stringify(message));
const here = () => state.view === "chat" && state.chat === state.turn;  // the open chat is the one Gandalf is working in
const startChat = text => go({ chat: "" }).then(() => box.draft(text));  // a new chat with the request ready to send
const notice = attention();
const box = composer({ submit, stop: () => send({ stop: true }) });
const live = liveView();
const chat = chatView({ send, live, say: text => box.say(text), needs: kind => { state.waits = kind; if (!kind) state.cards = []; if (kind) sounds.play("needs"); look(); } });
const side = sidebar({ go, gone: () => go({ chat: "" }) });
const pages = { fires: firesView({ idea: startChat }), threads: threadsView(startChat), spells: spellsView(), strongbox: strongboxView(), horizon: horizonView({ idea: startChat, badge: due => count("horizon", due) }), chronicle: chronicleView({ idea: startChat }), watch: watchView() };
const record = recordDrawer(), meter = gauge();
const frame = chrome({ chats: side.all, does: {
  go, fresh: () => go({ chat: "" }), focus: box.focus, stop: box.stop, copy, rename: renameHere,
  working: () => state.working, chatting: () => state.view === "chat" && Boolean(state.chat),
  record: open => (open === false ? record.close() : record.toggle()),
} });
quoting(box.quote);

// The header's status, the message box and the sidebar all say the same thing about Gandalf.
function look(now = !state.working ? "ready" : state.waits ? "needs" : "working") {
  Object.assign($("#status"), { textContent: STATUS[now], title: STATUS[now] }).dataset.state = now;
  $("#status").setAttribute("aria-label", STATUS[now]);
  side.mark(state.working ? state.turn : "", state.waits ? "needs" : "working");
  box.waits(here() ? state.waits : "");
  box.busy(state.working);
  const pic = $("#mood");
  pic.dataset.state = state.working && !state.waits ? state.mood || "working" : "idle";  // at rest while idle or waiting on the user
  const typing = $("#title").isContentEditable;  // a chat's title shows in the bar only while it is being renamed
  pic.hidden = state.view !== "chat" || typing;
  $("#title").hidden = state.view === "chat" && !typing;  // in a chat, Gandalf stands in the middle of the top bar instead
}

// The palette renames the open chat: its title shows in the bar while it is typed, and hides again once kept.
function renameHere() {
  if (state.view !== "chat" || !state.chat) return;
  $("#title").hidden = false;
  $("#title").click();  // rename.js starts the edit
  $("#title").focus();
  look();
}

// A spell being cast shows on Gandalf for the length of its animation, then he is back to working.
function casting(mood = "casting", ms = 1800) {
  Object.assign(state, { mood });
  look();
  setTimeout(() => { if (state.mood === mood) { state.mood = "working"; look(); } }, ms);
}

function submit(text) {  // what the message box sends: the answer to a waiting question, or the next message
  if (state.waits === "choice" && here()) return chat.answer(text), true;
  if (state.working || socket?.readyState !== WebSocket.OPEN) return false;
  Object.assign(state, { turn: state.chat, working: true, mood: "thinking" });
  look();
  send({ text, chat: state.chat });
  sounds.play("send");
  return true;
}

const address = () => (state.view === "space" && state.space ? `/?space=${encodeURIComponent(state.space)}`
  : PAGES[state.view] ? `/?view=${state.view}` : state.chat ? `/?chat=${state.chat}` : "/");
function fromAddress() {
  const asked = new URLSearchParams(location.search);
  if (asked.get("space")) return { view: "space", space: asked.get("space") };
  return PAGES[asked.get("view")] ? { view: asked.get("view") } : { chat: asked.get("chat") || "" };
}

function showSpace(name) {
  const frame = $("#space-frame");
  frame.title = `The space ${name.replaceAll("_", " ")}`;
  frame.src = `/spaces/${encodeURIComponent(name)}/`;
}

function title(text, renamable) {
  const heading = Object.assign($("#title"), { textContent: text, title: renamable ? "Click to rename" : "", tabIndex: renamable ? 0 : -1 });
  heading.classList.toggle("renamable", renamable);
}
renaming($("#title"), async (now, changed) => {
  title(now, true);
  look();  // the title hides again now that it is kept
  if (changed) { await json(`/chats/${state.chat}/title`, { title: now }); side.refresh(state.chat); }
});

async function go(where, remember = true, shift = moved) {
  Object.assign(state, { view: where.view || "chat", chat: where.chat || "", space: where.space || "" });
  if (remember) history.pushState(null, "", address());
  frame.menu(false);
  live.hide();
  if (state.view === "space") await side.refresh();
  const page = pages[state.view], space = state.view === "space" && side.space(state.space) ? state.space : "";
  if (state.view === "space" && !space) {  // a space that is not there
    Object.assign(state, { view: "chat", space: "" });
    history.replaceState(null, "", address());
  }
  const events = !page && !space && state.chat ? await json(`/chats/${state.chat}`) : [];
  if (page) count(state.view, await page.refresh());
  if (!page && !space && !events) {  // a chat that is not there (any more)
    state.chat = "";
    history.replaceState(null, "", address());
  }
  await shift(() => {
    $("#chat-view").hidden = Boolean(page || space);
    $("#space-view").hidden = !space;
    for (const name in PAGES) {
      $(`#${name}-view`).hidden = state.view !== name;
      $(`#to-${name}`).classList.toggle("on", state.view === name);
    }
    side.render(page || space ? "" : state.chat, space);
    title(space ? space.replaceAll("_", " ") : page ? PAGES[state.view] : state.chat ? side.title(state.chat) || "Chat" : "New chat",
      !page && !space && Boolean(state.chat));
    if (space) showSpace(space);
    else if (!page) chat.open(events || [], { name: state.name, running: state.working && here() });
    meter.show(page || space ? undefined : (events || []).findLast(event => event.type === "say" && !event.next_steps)?.context);
    $("#new-here").hidden = !PAGES[state.view];
  });
  if (page || space) return look();
  box.open(state.chat);
  for (const card of here() ? state.cards : []) await chat.show(card);  // a card that still waits is shown again
  look();
  seeHere();
  if (matchMedia("(min-width: 821px)").matches) box.focus();
}
addEventListener("popstate", () => go(fromAddress(), false));

async function receive(event) {
  if (event.type === "retitled") {  // a model has named the chat from its first message
    if (state.view === "chat" && state.chat === event.chat) title(event.title, true);
    return side.refresh(state.view === "chat" ? state.chat : "");
  }
  if (event.type === "chat") {  // the first message of a new chat gave it an id
    state.turn = event.id;
    if (state.view === "chat" && !state.chat) {
      state.chat = event.id;
      history.replaceState(null, "", address());
      title(event.title, true);
      box.adopt(event.id);
    }
    return side.refresh(state.view === "chat" ? state.chat : "");
  }
  if (event.type === "fire" || event.type === "done") {  // a fire, a companion or a background job: already kept in its chat by the server
    const name = event.type === "fire" ? `Signal Fire · ${event.name.replaceAll("_", " ")}` : event.name;
    if (state.view === "chat" && event.chat && state.chat === event.chat) { await chat.show(event); seeHere(); }
    else notice.toast({ title: name, text: event.text, run: () => go(event.chat ? { chat: event.chat } : { view: "fires" }) });
    notice.flag(name, event.text, true);  // the server already pushed this, if a phone asked
    side.refresh();
    return event.type === "fire" && count("fires", await pages.fires.refresh());
  }
  if (event.type === "shown" && !here()) return;  // a widget for a chat that is not open: it is kept there
  if (event.type in CARDS) state.cards = [event];
  if (event.type === "signing") state.cards.push(event);
  if (event.type in CARDS && !here()) await go({ chat: state.turn });  // which shows the card
  else if (here()) await chat.show(event);
  if (event.type in CARDS) notice.flag(CARDS[event.type], event.text);
  if (event.type === "cast") {
    live.watch(event.rune);
    if (event.rune === FORGE) casting("forging", 2400);
    else if (event.rune === SIGNAL) state.lighting = true;  // no cast animation: he waits for the approval first
    else casting();
  }
  if (event.type === "result" && state.lighting) {  // the rune has returned: he kindles only if it was approved and lit
    state.lighting = false;
    if (event.ok) casting("signal", 2800);
  }
  if (event.type === "result") await pages.horizon.refresh();  // a rune may have written to the Chronicle or lit a fire
  if (event.type === "say" && !event.next_steps && here()) meter.show(event.context);
  if ((event.type === "say" && !event.next_steps) || ["error", "stopped"].includes(event.type)) {
    if (here()) seeHere();
    Object.assign(state, { working: false, waits: "", cards: [] });
    live.stop();
    side.refresh();
    if (event.type !== "stopped") {
      notice.flag(event.type === "say" ? "Gandalf has answered" : "Gandalf ran into a problem", event.text);
      sounds.play(event.type === "say" ? "done" : "error");
    }
    look();
  }
  record.refresh();
}

// The chat on screen has been looked at: its new answers are read, so the sidebar drops their mark.
function seeHere() {
  if (state.view !== "chat" || !state.chat) return;
  json(`/chats/${state.chat}/seen`, {}).then(() => side.refresh(state.chat));
}

function connect() {
  look("connecting");
  socket = new WebSocket(`${location.protocol === "https:" ? "wss" : "ws"}://${location.host}/chat`);
  socket.onopen = () => look();
  socket.onmessage = message => {
    const event = JSON.parse(message.data);
    queue = queue.then(() => receive(event)).catch(console.error);
  };
  socket.onclose = () => {  // a closed chat approves nothing, so a running turn ends here
    if (state.working && here()) chat.drop();
    Object.assign(state, { working: false, waits: "", cards: [] });
    look("offline");
    setTimeout(connect, 1500);
  };
}

function count(page, number) {
  if ($(`#${page}-count`)) Object.assign($(`#${page}-count`), { textContent: number, hidden: !number });
}

async function copy() {
  const events = (state.chat && (await json(`/chats/${state.chat}`))) || [];
  const said = events.filter(event => ["user", "say"].includes(event.type)).map(event => `**${event.type === "user" ? "You" : "Gandalf"}:** ${event.text}`);
  const went = await copied(said.join("\n\n"));
  notice.toast({ icon: "copy", title: went ? "Copied" : "Not copied", text: went ? `${said.length} messages, as Markdown.` : "Your browser kept the clipboard shut." });
}

function usageTip() {  // the name in the sidebar opens this week's and this month's share of the budget
  const who = $("#who"), tip = $("#usage");
  const share = (spent, limit) => (limit ? Math.min(Math.max(spent / limit, spent > 0 ? 0.02 : 0), 1) : 0);
  const percent = (spent, limit) => {
    if (!limit) return "–";
    const part = spent / limit * 100;
    return part > 0 && part < 1 ? "<1%" : `${Math.round(part)}%`;
  };
  const row = (label, spent, limit) => {
    const line = el("div", "usage-row"), meter = el("span", "usage-meter");
    meter.style.setProperty("--share", share(spent, limit));
    meter.classList.toggle("over", limit && spent > limit);
    line.append(el("span", "", label), el("b", "", percent(spent, limit)), meter);
    return line;
  };
  const close = () => { tip.hidden = true; who.setAttribute("aria-expanded", "false"); };
  tip.onclick = click => click.stopPropagation();  // reading the tip is not a click elsewhere
  who.onclick = async click => {
    click.stopPropagation();
    if (!tip.hidden) return close();
    const found = await json("/watch"), spend = found?.spend || {};
    const week = spend.week ?? (found?.daily || []).slice(-7).reduce((sum, day) => sum + (day.cost || 0), 0);
    const weekLimit = spend.week_budget ?? (spend.budget || 0) * 7 / 30;
    tip.replaceChildren(el("b", "", "Usage"), row("This week", week, weekLimit), row("This month", spend.month || 0, spend.budget || 0));
    tip.hidden = false;
    who.setAttribute("aria-expanded", "true");
  };
  dismiss(close, target => who.contains(target));
}

state.name = (await json("/me"))?.name || "Krishna";
$("#me-name").textContent = state.name;
$("#avatar").textContent = state.name[0].toUpperCase();
usageTip();
await side.refresh();
await go(fromAddress(), false, change => change());  // the first view just appears
count("fires", (await json("/fires"))?.length || 0);
await pages.horizon.refresh();
count("threads", (await json("/threads"))?.apps?.length || 0);
count("watch", await pages.watch.refresh());
connect();
