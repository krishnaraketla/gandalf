// One turn of Gandalf's work: his mark, alive while he works, what he is doing in plain words, and each
// step on a rail under it. When the answer comes it folds into one line: "Worked for 12s · 4 steps".
import { el, icon, pairs } from "./dom.js";
import { describe } from "./runes.js";

const MUSING = ["Thinking", "Reading the runes", "Consulting the Grimoire", "Weighing the next move"];
const SHOT = /shots\/(\d{8}-\d{6}-\d{6}\.jpg)/;  // a screenshot the browser kept: shown under its step
const when = at => (at ? Date.parse(at) : Date.now());
export const lasted = ms => (ms < 60e3 ? `${Math.max(1, Math.round(ms / 1e3))}s` : `${Math.floor(ms / 60e3)}m ${Math.round((ms % 60e3) / 1e3)}s`);

// live: Gandalf is working now. began: when the user's message was sent, if that is known.
export function turn({ live, began }) {
  const node = el("section", "turn");
  const head = node.appendChild(Object.assign(el("button", "turn-head"), { type: "button", ariaExpanded: "false" }));
  const label = el("span", "turn-label", live ? MUSING[0] : ""), time = el("span", "turn-time");
  head.append(icon("star", el("span", "mark")), label, time, icon("chevron"));
  const fold = node.appendChild(Object.assign(el("div", "fold"), { inert: true }));
  const list = fold.appendChild(el("div")).appendChild(el("ol", "steps"));
  let steps = 0, failed = 0, current = null, musing = live, touched = false, ticks = 0;
  node.dataset.state = live ? "working" : "done";

  const open = wide => { head.ariaExpanded = String(wide); fold.inert = !wide; };
  head.onclick = () => { if (steps) { touched = true; open(fold.inert); } };

  function now(text) {  // what he is doing, cross-faded
    if (!live || label.textContent === text) return;
    label.classList.add("swap");
    setTimeout(() => { if (node.dataset.state !== "done") label.textContent = text; label.classList.remove("swap"); }, 160);
  }
  const timer = live && setInterval(() => {
    if (++ticks > 1) time.textContent = lasted(Date.now() - began);
    if (musing && ticks % 3 === 0) now(MUSING[(ticks / 3) % MUSING.length]);
  }, 1000);

  function add(iconName, text, status, ...details) {
    const item = list.appendChild(el("li", "step"));
    const more = item.appendChild(el("details"));
    more.appendChild(el("summary")).append(icon(iconName), el("span", "step-words", text), el("span", "step-time"));
    more.append(...details);
    item.dataset.status = status;
    steps++;
    node.classList.add("stepped");
    return item;
  }

  return {
    node,
    cast({ rune, inputs, at }) {
      const said = describe(rune, inputs);
      current = add(said.icon, said.text, "active", el("code", "step-rune", rune), pairs(inputs));
      current.since = when(at);
      musing = false;
      now(said.text);
    },
    result({ ok, text, at }) {
      const item = current || add("rune", "Result", "active");
      const took = when(at) - (item.since ?? when(at)), kept = text.match(SHOT);
      item.dataset.status = ok ? "done" : "failed";
      failed += !ok;
      if (took >= 1000) item.querySelector(".step-time").textContent = lasted(took);
      item.firstChild.append(el("pre", "step-out", text));
      if (kept) item.firstChild.append(Object.assign(el("img", "shot"), { src: `/shots/${kept[1]}`, alt: "A screenshot Gandalf's browser took", loading: "lazy" }));
      current = null;
      musing = live;
      now(MUSING[0]);
    },
    note: (iconName, text, detail) => add(iconName, text, "done", el("p", "step-note", detail)),
    waits(on) {  // a card is up: he waits for the user, or (with nothing) works on
      node.dataset.state = on ? "waiting" : "working";
      musing = !on && !current;
      now(on || MUSING[0]);
    },
    finish(at, stopped) {
      clearInterval(timer);
      list.querySelector('[data-status="active"]')?.setAttribute("data-status", stopped ? "failed" : "done");
      const took = began && (live || at) ? lasted(when(at) - began) : "", count = `${steps} step${steps === 1 ? "" : "s"}${failed ? `, ${failed} failed` : ""}`;
      const done = stopped ? "Stopped after" : steps ? "Worked for" : "Thought for";
      label.classList.remove("swap");
      label.textContent = [took ? `${done} ${took}` : stopped ? "Stopped" : "", steps ? count : ""].filter(Boolean).join(" · ") || "Gandalf";
      time.textContent = "";
      node.dataset.state = "done";
      if (!touched) open(false);
    },
    open,
  };
}
