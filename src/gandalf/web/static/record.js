// The Seeing-stone Record, in a drawer: the latest of everything Gandalf did, newest first.
import { $, el, json, pairs } from "./dom.js";

const KINDS = {
  All: () => true,
  Casts: entry => entry.event.includes("cast"),
  Asked: entry => "approved" in entry,
  Fires: entry => entry.event.includes("fire"),
};

export function recordDrawer() {
  const drawer = $("#record-drawer"), list = $("#record"), kinds = $("#record-kinds");
  let kind = "All";

  async function refresh() {
    if (drawer.hidden) return;
    const entries = ((await json("/record")) || []).filter(KINDS[kind]).reverse();
    list.replaceChildren(...entries.map(({ at, event, ...details }) => {
      const item = el("li"), head = item.appendChild(el("header"));
      head.append(el("b", "", event.replaceAll("_", " ")), el("time", "", new Date(at).toLocaleTimeString()));
      if ("approved" in details) head.append(el("span", `chip ${details.approved ? "ok" : "bad"}`, details.approved ? "approved" : "refused"));
      item.append(pairs(Object.fromEntries(Object.entries(details).filter(([, value]) => value !== ""))));  // what was left empty says nothing
      item.onclick = () => item.classList.toggle("full");  // long values are cut short until asked for
      return item;
    }));
    if (!entries.length) list.append(el("li", "empty", "Nothing here yet."));
  }

  kinds.replaceChildren(...Object.keys(KINDS).map(name => {
    const pick = Object.assign(el("button", "chip", name), { type: "button", ariaPressed: String(name === kind) });
    pick.onclick = () => { kind = name; for (const other of kinds.children) other.ariaPressed = String(other === pick); refresh(); };
    return pick;
  }));
  const show = open => { drawer.hidden = !open; refresh(); };
  $("#open-record").onclick = () => show(drawer.hidden);
  $("#close-record").onclick = () => show(false);
  return { refresh, close: () => show(false), toggle: () => show(drawer.hidden) };
}
