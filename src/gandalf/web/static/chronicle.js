// The Chronicle page: what Gandalf remembers, scroll by scroll, and a way to have him forget a note.
import { $, button, el, icon, json } from "./dom.js";

const NOTE = /^(\d{4}-\d{2}-\d{2})( \(unconfirmed[^)]*\))?: (.*)$/;  // when it was written, whether it is in doubt, the note
const DONE = " (done)";  // the mark a note gets when it is ticked done on the Horizon
// Every home has these four scrolls, shown even while they are empty.
const STANDARD = { user: "About you", today: "Today", soon: "Soon", ahead: "Ahead" };

export function chronicleView({ idea }) {
  const list = $("#chronicle");

  function note(scroll, line, refresh) {
    const [, date = "", doubt, rest = line] = line.match(NOTE) || [], row = el("li", "note"), forget = button("trash", "Forget this");
    const done = rest.endsWith(DONE), text = done ? rest.slice(0, -DONE.length) : rest;  // a note marked done on the Horizon
    const words = el("div");
    words.append(el("span", "", text), el("time", "", date && new Date(`${date}T12:00`).toLocaleDateString([], { day: "numeric", month: "short", year: "numeric" })));
    if (doubt) words.append(el("span", "chip warn", "unconfirmed"));
    if (done) words.append(el("span", "chip", "done"));
    forget.onclick = () => {  // asked first, in the row itself
      const ask = el("div", "confirm"), yes = el("button", "danger", "Forget"), no = el("button", "ghost", "Keep");
      ask.append(yes, no);
      forget.replaceWith(ask);
      no.onclick = () => ask.replaceWith(forget);
      yes.onclick = async () => { await json(`/chronicle/${scroll}/forget`, { note: line }); refresh(); };
      yes.focus();
    };
    row.append(words, forget);
    return row;
  }

  function nothing() {
    const node = el("div", "nothing"), start = el("button", "primary", "Tell Gandalf something to remember");
    start.onclick = () => idea("Remember that ");
    node.append(icon("memory"), el("h3", "", "Nothing remembered yet"),
      el("p", "", "Gandalf writes down lasting facts as you talk, and reads them in every chat."), start);
    return node;
  }

  async function refresh() {
    const scrolls = (await json("/chronicle")) || [], shown = scrolls.filter(scroll => scroll.notes.length || scroll.name in STANDARD);
    const rank = scroll => Object.keys(STANDARD).indexOf(scroll.name) + 1 || 99;  // the standard scrolls first, in their order
    shown.sort((a, b) => rank(a) - rank(b));
    list.replaceChildren(...shown.map(scroll => {
      const part = el("section", "scroll"), notes = el("ul", "group");
      if (scroll.notes.length) notes.append(...scroll.notes.map(line => note(scroll.name, line, refresh)));
      else notes.append(el("li", "note empty", "Nothing yet"));
      part.append(el("h3", "sub", STANDARD[scroll.name] ?? scroll.name), notes);
      return part;
    }));
    if (!scrolls.some(scroll => scroll.notes.length)) list.append(nothing());
  }
  return { refresh };
}
