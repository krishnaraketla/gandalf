// The message box. It grows with what is typed, keeps a draft for each chat, recalls earlier messages
// with the up arrow, and holds a message back while Gandalf works.
import { attaching } from "./attach.js";
import { $, button, el, icon } from "./dom.js";
import { found } from "./made.js";
import { slash } from "./slash.js";

const KEPT = 50;  // how many earlier messages the up arrow reaches
const TOUCH = matchMedia("(hover: none), (pointer: coarse)");  // on a phone Enter is a new line, and the button sends
const PLACE = { "": "Ask Gandalf to do something", busy: "Gandalf is working. Type to line up your next message",
  choice: "Or type your own answer", other: "Gandalf is waiting for you above" };

const plain = text => { const { text: words, things } = found(text); return words || things.map(thing => thing.name).join(", "); };  // without the marks of its files

// submit(text) sends it and says whether it went; stop() tells the server to end the running turn.
export function composer({ submit, stop }) {
  const form = $("#say"), words = $("#words"), go = $("#send"), queue = $("#queued");
  const said = JSON.parse(localStorage.getItem("said") || "[]");
  let chat = "", busy = false, waits = "", held = "", back = -1;

  const grow = () => { if (!CSS.supports("field-sizing", "content")) { words.style.height = "auto"; words.style.height = `${words.scrollHeight}px`; } };
  const keep = () => (words.value ? localStorage.setItem(`draft:${chat}`, words.value) : localStorage.removeItem(`draft:${chat}`));
  const fill = text => { words.value = text; grow(); look(); };
  const menu = slash({ words, form, fill }), files = attaching(() => look());
  const unhold = () => { fill([held, words.value].filter(Boolean).join("\n")); keep(); hold(""); };  // the held message comes back into the box
  const halt = () => { if (held) unhold(); stop(); };  // a message lined up behind a stopped turn is not sent

  function look() {  // the button stops Gandalf while he works and nothing is typed; otherwise it sends
    const stops = busy && !words.value.trim() && !files.any();
    icon(stops ? "stop" : "send", go.firstElementChild);
    Object.assign(go, { ariaLabel: stops ? "Stop Gandalf" : "Send", title: stops ? "Stop Gandalf" : "Send" });
    form.classList.toggle("busy", busy && !waits);
    words.placeholder = PLACE[waits === "choice" ? "choice" : waits ? "other" : busy ? "busy" : ""];
  }

  function hold(text) {  // it goes when Gandalf is ready; until then it can be taken back
    held = text;
    const undo = button("x", "Take it back");
    undo.onclick = () => { unhold(); words.focus(); };
    queue.replaceChildren(icon("clock"), el("span", "", `Next: ${plain(text)}`), undo);
    queue.hidden = !text;
  }
  function send(text) {
    if (!submit(text)) return hold([held, text].filter(Boolean).join("\n"));
    said.splice(0, said.length, ...[plain(text), ...said.filter(old => old !== plain(text))].slice(0, KEPT));
    localStorage.setItem("said", JSON.stringify(said));
  }

  words.addEventListener("input", () => {
    back = -1;
    grow(); keep(); look();
    menu.typed();
  });
  words.addEventListener("keydown", key => {
    if (menu.key(key)) return;
    const move = { ArrowDown: 1, ArrowUp: -1 }[key.key];
    if (key.key === "Enter" && !key.shiftKey && !key.isComposing && !TOUCH.matches) { key.preventDefault(); form.requestSubmit(); }
    if (move === -1 && (!words.value || words.value === said[back]) && said[back + 1]) { key.preventDefault(); fill(said[++back]); }
    if (move === 1 && back >= 0 && words.value === said[back]) { key.preventDefault(); fill(said[--back] ?? ""); }
  });
  form.onsubmit = sent => {
    sent.preventDefault();
    if (files.busy()) return;  // it goes once its files have
    const text = [words.value.trim(), files.take()].filter(Boolean).join("\n");
    if (!text) return busy && halt();
    send(text);
    fill("");
    keep();
    if (matchMedia("(max-width: 820px), (hover: none)").matches) words.blur();  // the keyboard leaves with the message
  };
  form.onclick = click => click.target.closest("button, textarea") || words.focus();  // a click anywhere in the box lands in the field

  return {
    open(id) {  // a message still held goes back to being the draft of the chat it was typed in
      if (held) unhold();
      chat = id;
      fill(localStorage.getItem(`draft:${chat}`) || "");
    },
    adopt(id) { chat = id; },  // a new chat was given its id
    busy(on) { busy = on; look(); if (!on && held) { const text = held; hold(""); send(text); } },
    waits(kind) { waits = kind; look(); },
    say(text) { fill(text); form.requestSubmit(); },
    draft(text) { fill(text); keep(); words.focus(); },
    quote(text) { fill(`${text.split("\n").map(line => `> ${line}`).join("\n")}\n\n${words.value}`); keep(); words.focus(); },
    focus: () => words.focus(),
    stop: halt,
  };
}
