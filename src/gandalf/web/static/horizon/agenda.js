// The picked day, as a list: an event with a tick to mark it done, or a Signal Fire with its flame.
import { el, icon } from "../dom.js";
import { covers, say, when } from "./dates.js";

export function agenda({ items, day, open, mark, start }) {
  const part = el("section", "agenda"), held = items.filter(item => covers(item, day)), cards = el("div", "offers");
  const head = el("header", "agenda-head"), add = el("button", "ghost", "Add to this day");
  add.prepend(icon("plus"));
  Object.assign(add, { type: "button", onclick: () => start(day) });
  head.append(el("h3", "sub", say(day, { weekday: "long", day: "numeric", month: "long" })), add);
  cards.append(...held.map(item => (item.kind === "fire" ? fire(item) : row(item, open, mark))));
  part.append(head, held.length ? cards : el("p", "page-empty", "Nothing on this day."));
  return part;
}

function words(item, more) {
  const node = el(item.kind === "fire" ? "span" : "button", "agenda-words");
  node.append(el("b", "", item.title), el("small", "", more));
  return node;
}

function fire(item) {
  const node = el("article", "offer agenda-item");
  node.append(icon("flame", el("span", "tile ember")), words(item, `Signal Fire, ${when(item)}`));
  return node;
}

function row(item, open, mark) {
  const node = el("article", "offer agenda-item"), tick = el("button", "tick"), label = item.done ? "Not done after all" : "Mark done";
  const said = words(item, [when(item), item.where, item.repeating && `repeats ${item.repeating}`].filter(Boolean).join(" · "));
  node.classList.toggle("done", item.done);
  Object.assign(tick, { type: "button", title: label, ariaLabel: `${label}: ${item.title}`, onclick: () => { tick.disabled = true; mark(item); } });
  tick.setAttribute("aria-pressed", item.done);
  if (item.done) tick.append(icon("check"));
  Object.assign(said, { type: "button", onclick: () => open(item) });
  if (item.unconfirmed) said.append(el("span", "chip warn", "unconfirmed"));
  node.append(tick, said);
  return node;
}
