// The week: seven days side by side, whole-day events on top, the rest placed by the hour. Pressing an empty hour starts an event there.
import { clock, el } from "../dom.js";
import { at, covers, days, ends, hour, minutes, say, timed, today, weekStart } from "./dates.js";
import { chip } from "./month.js";

const TALL = 48;       // an hour's height, as --hour is in the stylesheet
const LEAST = 24;      // the fewest minutes an event is drawn as, so its name can be read
const place = { top: 7 * TALL, left: 0, day: "" };  // where the week is scrolled to: the morning, until the user moves it

export const weekDays = day => days(weekStart(day), 7);

// Events that overlap share the day's width: each takes the first free lane, and a group is as wide as its fullest moment.
function lanes(blocks) {
  let group = [], end = 0;
  const close = () => { const of = Math.max(...group.map(block => block.lane)) + 1; group.forEach(block => { block.of = of; }); group = []; end = 0; };
  for (const block of blocks.sort((a, b) => a.from - b.from || b.to - a.to)) {
    if (group.length && block.from >= end) close();
    const taken = new Set(group.filter(other => other.to > block.from).map(other => other.lane));
    for (block.lane = 0; taken.has(block.lane);) block.lane++;
    group.push(block);
    end = Math.max(end, block.to);
  }
  if (group.length) close();
  return blocks;
}

function column(on, items, { open, start }) {
  const node = el("div", "week-day"), held = items.filter(item => timed(item) && covers(item, on));
  const blocks = held.map(item => {  // only the part of it that is on this day
    const from = item.start.startsWith(on) ? minutes(item.start) : 0, to = ends(item).startsWith(on) ? minutes(ends(item)) : 1440;
    return { item, from: Math.min(from, 1440 - LEAST), to: Math.max(to, from + LEAST) };
  });
  for (const { item, from, to, lane, of } of lanes(blocks)) {
    const block = chip(item, on, open);
    Object.assign(block.style, { top: `${from / 60 * TALL}px`, height: `${(to - from) / 60 * TALL - 2}px`, left: `${lane / of * 100}%`, width: `calc(${100 / of}% - 3px)` });
    node.append(block);
  }
  node.onclick = click => {
    if (click.target === node) start(`${on} ${hour(Math.min(Math.floor(click.offsetY / TALL * 2) * 30, 1410))}`);
  };
  if (on === today()) {
    const now = el("i", "now"), date = new Date();
    now.style.top = `${(date.getHours() * 60 + date.getMinutes()) / 60 * TALL}px`;
    node.append(now);
  }
  return node;
}

export function week({ items, day, pick, open, start }) {
  const node = el("div", "week"), top = el("div", "week-top"), body = el("div", "week-body"), shown = weekDays(day), hours = el("div", "hours");
  hours.append(...Array.from({ length: 24 }, (_, at24) => el("time", "", at24 ? clock(at(`${day} ${hour(at24 * 60)}`)) : "")));
  top.append(el("span"), ...shown.map(on => {
    const head = el("div", "week-head"), name = el("button", "number", "");
    name.append(el("small", "", say(on, { weekday: "short" })), el("b", "", String(at(on).getDate())));
    Object.assign(name, { type: "button", onclick: () => pick(on), ariaLabel: say(on, { weekday: "long", day: "numeric", month: "long" }) });
    head.classList.toggle("today", on === today());
    head.classList.toggle("picked", on === day);
    head.append(name, ...items.filter(item => !timed(item) && covers(item, on)).map(item => chip(item, on, open)));
    return head;
  }));
  body.append(hours, ...shown.map(on => column(on, items, { open, start })));
  node.append(top, body);
  new ResizeObserver((_, seen) => {  // it can only be scrolled once it is on screen
    if (!node.clientHeight) return;
    seen.disconnect();
    if (place.day !== day) Object.assign(place, { day, left: top.children[shown.indexOf(day) + 1].offsetLeft - hours.offsetWidth });  // a phone shows only a few days
    node.scrollTo(place.left, place.top);
    node.onscroll = () => Object.assign(place, { top: node.scrollTop, left: node.scrollLeft });
  }).observe(node);
  return node;
}
