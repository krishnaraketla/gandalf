// The Mithril threads page: every app Gandalf is connected to, and the threads he was born with.
import { $, ago, el, icon, json } from "./dom.js";

// The app's favicon: each address is tried in turn, and the generic icon shows only when none loads. A program has none.
function logo(sources, badge = el("span", "badge")) {
  const [src, ...rest] = sources;
  if (!src) return icon("link", badge);
  const picture = badge.appendChild(el("img", "logo"));
  picture.alt = "";
  picture.onerror = () => { picture.remove(); logo(rest, badge); };
  picture.src = src;
  return badge;
}

function how({ api, program, sign_in, keys }) {
  const kind = api ? "API" : program ? "Program on this Mac" : "Hosted MCP";
  return [kind, sign_in && "Signed in", keys && `${keys} key${keys > 1 ? "s" : ""} in the Strongbox`].filter(Boolean);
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
    if (!$("#threads").children.length) $("#threads").replaceChildren(nothing());
  };
  yes.focus();
}

function app(thread) {
  const node = el("article", "fire thread");
  const body = el("div");
  body.append(el("h3", "", thread.name), el("div", "does", thread.where));
  const chips = body.appendChild(el("div", "chips"));
  const asking = thread.tools.filter(tool => !tool.reads).length;
  for (const text of [...how(thread), `${thread.tools.length} runes · ${asking} ask first`, thread.since && `Connected ${ago(new Date(thread.since))}`]) {
    if (text) chips.appendChild(el("span", "chip", text));
  }
  if (thread.tools.length) {
    const tools = body.appendChild(el("details", "tools"));
    tools.append(el("summary", "", "Show runes"));
    const list = tools.appendChild(el("ul"));
    for (const tool of thread.tools) list.appendChild(el("li", tool.reads ? "" : "asks", tool.name)).title = tool.reads ? "Reads freely" : "Asks first";
  }
  const cut = el("button", "ghost danger", "Cut");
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
  const node = el("article", "fire thread");
  const body = el("div");
  body.append(el("h3", "", item.name), el("div", "does", item.about));
  const start = el("button", "", "Connect");
  start.onclick = () => connect(`Connect my ${item.name}.`);
  node.append(logo(item.logo), body, start);
  return node;
}

function nothing() {
  const node = el("div", "nothing");
  node.append(icon("link"), el("h3", "", "No apps connected"),
    el("p", "", "Ask Gandalf to connect an app, such as \"connect my Gmail\", and it appears here."));
  return node;
}

export function threadsView(connect) {
  return {
    async refresh() {
      const { apps = [], suggested = [], native = [] } = (await json("/threads")) || {};
      $("#threads").replaceChildren(...(apps.length ? apps.map(app) : [nothing()]));
      $("#suggested").replaceChildren(...suggested.map(item => suggestion(item, connect)));
      $("#suggested").previousElementSibling.hidden = !suggested.length;
      $("#suggested").hidden = !suggested.length;
      $("#native").replaceChildren(...native.map(born));
      return apps.length;
    },
  };
}
