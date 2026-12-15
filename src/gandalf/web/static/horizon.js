// The Horizon page: what is coming up, from the Chronicle's today, soon and ahead scrolls and the Signal Fires still to burn,
// grouped by the day each falls on. A tick marks a note done: it leaves this page and stays in its scroll.
import { $, clock, day, el, icon, json } from "./dom.js";

const SCROLL = { today: "Today", soon: "Soon", ahead: "Ahead" };

const iso = date => `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}-${String(date.getDate()).padStart(2, "0")}`;

// idea(text) opens a new chat with the words ready to send. badge(number) shows how many fall today or tomorrow.
export function horizonView({ idea, badge }) {
  const list = $("#horizon"), starters = $("#horizon-starters");
  const next = new Date();
  next.setDate(next.getDate() + 1);
  const today = iso(new Date()), tomorrow = iso(next);

  function label(on) {
    if (on === today) return "Today";
    if (on === tomorrow) return "Tomorrow";
    return day(new Date(`${on}T12:00`));
  }

  function row(item) {  // a card like a spell's: a note with a tick to mark it done, or a fire with its flame
    const node = el("article", "offer offer-card horizon-item"), words = el("span", "", "");
    words.append(el("b", "", item.text));
    if (item.kind === "fire") {
      words.append(el("small", "", `Signal Fire · ${clock(new Date(item.at))}`));
      node.append(icon("flame", el("span", "tile ember")), words);
      return node;
    }
    words.append(el("small", "", SCROLL[item.scroll] || item.scroll));
    if (item.unconfirmed) words.append(el("span", "chip warn", "unconfirmed"));
    const tick = el("button", "tick");
    Object.assign(tick, { type: "button", title: "Mark done" });
    tick.setAttribute("aria-label", "Mark done");
    tick.onclick = async () => { tick.disabled = true; await json(`/horizon/${item.scroll}/done`, { line: item.line }); await refresh(); };
    node.append(tick, words);
    return node;
  }

  function group(on, items) {
    const part = el("section", "horizon-day"), cards = el("div", "offers");
    cards.append(...items.map(row));
    part.append(el("h3", "sub", label(on)), cards);
    return part;
  }

  function nothing() {
    return el("p", "page-empty", "Nothing coming up. Tell Gandalf about an event or a task, and it appears here.");
  }

  starters.replaceChildren(Object.assign(el("button", "starter", "Remember something coming up"), {
    type: "button", onclick: () => idea("Remember that I have an event coming up on "),
  }));

  async function refresh() {
    const items = (await json("/horizon")) || [];
    const days = [...new Set(items.map(item => item.on))];
    list.replaceChildren(...(items.length ? days.map(on => group(on, items.filter(item => item.on === on))) : [nothing()]));
    const due = items.filter(item => item.on === today || item.on === tomorrow).length;
    badge(due);
    return due;
  }

  return { refresh };
}
