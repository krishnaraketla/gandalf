// The Mithril threads page: every app Gandalf is connected to, and the threads he was born with.
import { $, ago, button, el, icon, json } from "./dom.js";

// The app's favicon: each address is tried in turn, and the generic icon shows only when none loads. A program has none.
function logo(sources, tile = el("span", "tile")) {
  const [src, ...rest] = sources;
  if (!src) return icon("link", tile);
  const picture = tile.appendChild(el("img", "logo"));
  picture.alt = "";
  picture.onerror = () => { picture.remove(); logo(rest, tile); };
  picture.src = src;
  return tile;
}

function how({ api, program, sign_in, keys }) {
  const kind = api ? "API" : program ? "Program on this Mac" : "Hosted MCP";
  return [kind, sign_in && "Signed in", keys && `${keys} key${keys > 1 ? "s" : ""} in the Strong Box`].filter(Boolean);
}

function confirmCut(row, thread, button) {
  const ask = el("div", "confirm");
  const yes = ask.appendChild(el("button", "danger", "Cut it")), no = ask.appendChild(el("button", "ghost", "Keep"));
  button.replaceWith(ask);
  no.onclick = () => ask.replaceWith(button);
  yes.onclick = async () => {
    yes.disabled = true;
    if (!(await json(`/threads/${encodeURIComponent(thread.name)}/cut`, {}))) return ask.replaceWith(button);
    row.remove();
    if (!$("#threads").children.length) show($("#threads"), []);
  };
  yes.focus();
}

// A connected app is a card like a suggestion: its logo, its name and where it is, and what it does. Cut asks first.
function connected(thread) {
  const node = el("article", "offer offer-card thread"), body = el("span");
  body.append(el("b", "", thread.name), el("small", "", thread.where));
  const asking = thread.tools.filter(tool => !tool.reads).length;
  const facts = [...how(thread), `${thread.tools.length} runes · ${asking} ask first`, thread.since && `Connected ${ago(new Date(thread.since))}`];
  body.append(el("small", "meta", facts.filter(Boolean).join(" · ")));
  if (thread.tools.length) {
    const runes = body.appendChild(el("details", "runes"));
    runes.append(el("summary", "", "Show runes"));
    const list = runes.appendChild(el("ul"));
    for (const tool of thread.tools) list.appendChild(el("li", tool.reads ? "" : "asks", tool.name)).title = tool.reads ? "Reads freely" : "Asks first";
  }
  const cut = button("trash", "Cut");
  cut.onclick = () => confirmCut(node, thread, cut);
  node.append(logo(thread.logo), body, cut);
  return node;
}

function born({ name, runes }) {
  const node = el("div", "born");
  node.append(el("b", "", name), el("span", "", runes.join(" · ")));
  return node;
}

function suggestion(item, connect) {
  const node = Object.assign(el("button", "offer"), { type: "button", onclick: () => connect(`Connect my ${item.name}.`) }), words = el("span");
  words.append(el("b", "", item.name), el("small", "", item.about));
  node.append(logo(item.logo), words, icon("plus"));
  return node;
}

function nothing() {
  const node = el("div", "nothing");
  node.append(icon("link", el("span", "tile")), el("h3", "", "No apps connected"),
    el("p", "", "Ask Gandalf to connect an app, such as \"connect my Gmail\", and it appears here."));
  return node;
}

function show(list, apps) {
  list.classList.toggle("offers", apps.length > 0);
  list.replaceChildren(...(apps.length ? apps.map(connected) : [nothing()]));
}

// connect(text) opens a new chat with the request ready to send.
export function threadsView(connect) {
  return {
    async refresh() {
      const { apps = [], suggested = [], native = [] } = (await json("/threads")) || {};
      show($("#threads"), apps);
      $("#suggested").replaceChildren(...suggested.map(item => suggestion(item, connect)));
      $("#suggested").previousElementSibling.hidden = !suggested.length;
      $("#suggested").hidden = !suggested.length;
      $("#native").replaceChildren(...native.map(born));
      return apps.length;
    },
  };
}
