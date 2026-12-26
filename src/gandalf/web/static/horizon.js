// The Horizon page: Gandalf's calendar, by the month or by the week, with the picked day's list under it.
// The user and Gandalf write on the same calendar. Signal Fires are shown on it, and set on their own page.
import { $, button, el, icon, json } from "./dom.js";
import { agenda } from "./horizon/agenda.js";
import { plus, say, today } from "./horizon/dates.js";
import { edit } from "./horizon/editor.js";
import { month, monthDays } from "./horizon/month.js";
import { transfer } from "./horizon/transfer.js";
import { week, weekDays } from "./horizon/week.js";

const SHOWS = { month: monthDays, week: weekDays };

// badge(number) shows how many things are still to do today or tomorrow.
export function horizonView({ badge }) {
  const page = $("#horizon"), bar = el("div", "horizon-bar"), name = el("h3"), body = el("div");
  let mode = localStorage.getItem("horizon") in SHOWS ? localStorage.getItem("horizon") : "month", day = today(), asked = 0;

  const pressed = (text, run) => Object.assign(el("button", "", text), { type: "button", onclick: run });
  const go = to => { day = to; return refresh(); };
  const step = by => () => go(mode === "week" ? plus(day, 7 * by) : turned(by));
  const open = item => edit(item, refresh), start = when => edit({ start: when }, refresh);
  const mark = async item => { await json(`/horizon/${item.id}/done`, { day: item.on, done: !item.done }); await refresh(); };

  function turned(by) {  // the first of another month, or today when it is in it
    const date = new Date(Number(day.slice(0, 4)), Number(day.slice(5, 7)) - 1 + by, 1, 12), first = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}-01`;
    return today().startsWith(first.slice(0, 7)) ? today() : first;
  }

  const modes = el("div", "segments"), back = button("chevron", "Earlier"), on = button("chevron", "Later"), add = pressed("New event", () => start(day));
  back.onclick = step(-1);
  on.onclick = step(1);
  back.classList.add("earlier");
  on.classList.add("later");
  add.className = "primary";
  add.prepend(icon("plus"));
  modes.append(...Object.keys(SHOWS).map(kind => pressed(kind, () => { localStorage.setItem("horizon", mode = kind); refresh(); })));
  bar.append(name, back, pressed("Today", () => go(today())), on, el("span", "bar-space"), modes, add);
  page.append(bar, body, transfer(refresh));

  async function refresh() {
    const shown = SHOWS[mode](day), turn = ++asked, tomorrow = plus(today(), 1);
    const [items, near] = (await Promise.all([[shown[0], shown.at(-1)], [today(), tomorrow]].map(([first, last]) => json(`/horizon?start=${first}&end=${last}`)))).map(found => found || []);
    const due = near.filter(item => !item.done).length;
    badge(due);
    if (turn !== asked) return due;  // another day was asked for meanwhile
    name.textContent = say(day, { month: "long", year: "numeric" });
    [...modes.children].forEach(part => part.setAttribute("aria-pressed", part.textContent === mode));
    const does = { items, day, pick: go, open, start, mark };
    body.replaceChildren((mode === "week" ? week : month)(does), agenda(does));
    return due;
  }

  return { refresh };
}
