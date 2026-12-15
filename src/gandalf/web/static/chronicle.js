// The Chronicle page: what Gandalf remembers, scroll by scroll, and a way to have him forget a note.
import { $, button, el, icon, json } from "./dom.js";

const NOTE = /^(\d{4}-\d{2}-\d{2})( \(unconfirmed[^)]*\))?: (.*)$/;  // when it was written, whether it is in doubt, the note

export function chronicleView({ idea }) {
  const list = $("#chronicle");

  function note(scroll, line, refresh) {
    const [, date = "", doubt, text = line] = line.match(NOTE) || [], row = el("li", "note"), forget = button("trash", "Forget this");
    const words = el("div");
    words.append(el("span", "", text), el("time", "", date && new Date(`${date}T12:00`).toLocaleDateString([], { day: "numeric", month: "short", year: "numeric" })));
    if (doubt) words.append(el("span", "chip warn", "unconfirmed"));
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
    const scrolls = ((await json("/chronicle")) || []).filter(scroll => scroll.notes.length);
    list.replaceChildren(...scrolls.map(scroll => {
      const part = el("section", "scroll"), notes = el("ul", "group");
      notes.append(...scroll.notes.map(line => note(scroll.name, line, refresh)));
      part.append(el("h3", "sub", scroll.name === "user" ? "About you" : scroll.name), notes);
      return part;
    }));
    if (!scrolls.length) list.append(nothing());
  }
  return { refresh };
}
