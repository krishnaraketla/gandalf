// Small helpers every view shares. Text from Gandalf, websites or the user is only ever set as
// textContent, never as HTML: the only markup written here is the page's own icons.
import { ICONS } from "./icons.js";

export const $ = selector => document.querySelector(selector);

export function el(tag, cls = "", text = "") {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (text) node.textContent = text;
  return node;
}

export function icon(name, node = el("span")) {
  node.dataset.icon = name;
  node.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS[name]}</svg>`;
  return node;
}

export const icons = (root = document) => root.querySelectorAll("[data-icon]").forEach(node => icon(node.dataset.icon, node));

// A button that is only an icon, named for those who cannot see it.
export function button(name, label, cls = "ghost icon-only") {
  const node = Object.assign(el("button", cls), { type: "button", ariaLabel: label, title: label });
  node.append(icon(name));
  return node;
}

// Whether the text reached the clipboard: a browser may keep it shut.
export const copied = text => navigator.clipboard.writeText(text).then(() => true, () => false);

// A copy button: for two seconds it shows a tick once the text is on the clipboard, or a cross if it could not go.
export function copier(text, label = "Copy") {
  const node = button("copy", label);
  node.onclick = async () => {
    icon((await copied(text())) ? "check" : "x", node.firstChild);
    setTimeout(() => icon("copy", node.firstChild), 2000);
  };
  return node;
}

// Names and values, shown whole: a cast's inputs, or exactly what an approval would do.
export function pairs(values) {
  const list = el("dl", "kv");
  for (const [name, value] of Object.entries(values || {})) {
    list.append(el("dt", "", name), el("dd", "", typeof value === "string" ? value : JSON.stringify(value)));
  }
  return list;
}

export async function json(url, body) {
  const reply = await fetch(url, body === undefined ? {} : { method: "POST", body: JSON.stringify(body) });
  return reply.ok ? reply.json() : null;
}

// A floating tip or picker goes when the pointer lands outside it, or Escape is pressed.
export function dismiss(close, inside) {
  const away = event => {
    if (event.type === "keydown") {
      if (event.key === "Escape") close();
      return;
    }
    if (!inside(event.target)) close();
  };
  addEventListener("pointerdown", away);
  addEventListener("keydown", away);
}

// Changes the page inside a view transition where the browser has them, so what moves is seen to move.
// The promise is kept once the change is made, so whatever comes next finds the page as it now is.
export function moved(change) {
  if (!document.startViewTransition || document.hidden || matchMedia("(prefers-reduced-motion: reduce)").matches) return Promise.resolve(change());
  const moving = document.startViewTransition(change);
  moving.ready.catch(() => {});  // skipped (the tab was hidden, or another began): the change is still made
  return moving.updateCallbackDone;
}

// Times, said the way a person would.
const startOfDay = date => new Date(date.getFullYear(), date.getMonth(), date.getDate());
export const clock = date => date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
export function day(date) {
  const days = Math.round((startOfDay(date) - startOfDay(new Date())) / 864e5);
  if (days === 0) return "today";
  if (days === 1) return "tomorrow";
  if (days === -1) return "yesterday";
  return date.toLocaleDateString([], { weekday: "short", day: "numeric", month: "short" });
}
export function ago(date) {
  const minutes = Math.round((Date.now() - date) / 6e4);
  if (minutes < 1) return "just now";
  if (minutes < 60) return `${minutes} min ago`;
  if (minutes < 24 * 60) return `${Math.round(minutes / 60)} h ago`;
  return `${day(date)}, ${clock(date)}`;
}
export function until(date) {
  const minutes = Math.round((date - Date.now()) / 6e4);
  if (minutes <= 0) return "any moment";
  if (minutes < 60) return `in ${minutes} min`;
  if (minutes < 24 * 60) return `in ${Math.round(minutes / 60)} h`;
  return `${day(date)}, ${clock(date)}`;
}
