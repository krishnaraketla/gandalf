// The month: six weeks of days, each with the first few things on it. On a phone a day shows only dots.
import { clock, el } from "../dom.js";
import { at, covers, days, say, timed, today, weekStart } from "./dates.js";

const FIT = 3;  // how many names a day has room for

export const monthDays = day => days(weekStart(`${day.slice(0, 7)}-01`), 42);

export function chip(item, on, open) {  // on is the day it is drawn on, not always the day it starts. An event is pressed to open it; a Signal Fire is only shown
  const node = el(item.kind === "fire" ? "span" : "button", `event ${item.kind}`), time = timed(item) && item.start.startsWith(on) ? clock(at(item.start)) : "";
  node.classList.toggle("whole", !timed(item));
  node.classList.toggle("done", Boolean(item.done));
  node.classList.toggle("doubt", Boolean(item.unconfirmed));
  node.title = [time, item.title, item.unconfirmed && "(unconfirmed)"].filter(Boolean).join(" ");
  node.append(el("time", "", time), el("span", "", item.title));
  if (item.kind === "event") Object.assign(node, { type: "button", onclick: click => { click.stopPropagation(); open(item); } });
  return node;
}

export function month({ items, day, pick, open }) {
  const grid = el("div", "month"), shown = monthDays(day);
  grid.append(...shown.slice(0, 7).map(on => el("b", "weekday", say(on, { weekday: "short" }))));
  for (const on of shown) {
    const cell = el("div", "month-day"), number = el("button", "number", String(at(on).getDate())), held = items.filter(item => covers(item, on));
    cell.classList.toggle("other", on.slice(0, 7) !== day.slice(0, 7));
    cell.classList.toggle("today", on === today());
    cell.classList.toggle("picked", on === day);
    cell.onclick = () => pick(on);  // which the number in it does too, for the keyboard
    Object.assign(number, { type: "button", ariaLabel: `${say(on, { weekday: "long", day: "numeric", month: "long" })}, ${held.length || "no"} event${held.length === 1 ? "" : "s"}` });
    number.setAttribute("aria-pressed", on === day);
    const room = held.length > FIT ? FIT - 1 : FIT;  // the last line then says how many more there are
    cell.append(number, ...held.slice(0, room).map(item => chip(item, on, open)));
    if (held.length > room) cell.append(el("small", "", `${held.length - room} more`));
    grid.append(cell);
  }
  return grid;
}
