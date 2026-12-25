// The message box. It grows with what is typed, keeps a draft for each chat, recalls earlier messages
// with the up arrow, offers the saved spells after a "/", and holds a message back while Gandalf works.
import { $, button, dismiss, el, icon, json } from "./dom.js";

const KEPT = 50;  // how many earlier messages the up arrow reaches
const TOUCH = matchMedia("(hover: none), (pointer: coarse)");  // on a phone Enter is a new line, and the button sends
const PLACE = { "": "Ask Gandalf to do something", busy: "Gandalf is working. Type to line up your next message",
  choice: "Or type your own answer", other: "Gandalf is waiting for you above" };

// submit(text) sends it and says whether it went; stop() tells the server to end the running turn.
export function composer({ submit, stop }) {
  const form = $("#say"), words = $("#words"), go = $("#send"), queue = $("#queued"), menu = $("#slash");
  const said = JSON.parse(localStorage.getItem("said") || "[]");
  let chat = "", busy = false, waits = "", held = "", back = -1, spells = [], at = 0;

  const grow = () => { if (!CSS.supports("field-sizing", "content")) { words.style.height = "auto"; words.style.height = `${words.scrollHeight}px`; } };
  const keep = () => (words.value ? localStorage.setItem(`draft:${chat}`, words.value) : localStorage.removeItem(`draft:${chat}`));
  const fill = text => { words.value = text; grow(); look(); };
  const unhold = () => { fill([held, words.value].filter(Boolean).join("\n")); keep(); hold(""); };  // the held message comes back into the box
  const halt = () => { if (held) unhold(); stop(); };  // a message lined up behind a stopped turn is not sent

  function look() {  // the button stops Gandalf while he works and nothing is typed; otherwise it sends
    const stops = busy && !words.value.trim();
    icon(stops ? "stop" : "send", go.firstElementChild);
    Object.assign(go, { ariaLabel: stops ? "Stop Gandalf" : "Send", title: stops ? "Stop Gandalf" : "Send" });
    form.classList.toggle("busy", busy && !waits);
    words.placeholder = PLACE[waits === "choice" ? "choice" : waits ? "other" : busy ? "busy" : ""];
  }

  function hold(text) {  // it goes when Gandalf is ready; until then it can be taken back
    held = text;
    const undo = button("x", "Take it back");
    undo.onclick = () => { unhold(); words.focus(); };
    queue.replaceChildren(icon("clock"), el("span", "", `Next: ${text}`), undo);
    queue.hidden = !text;
  }
  function send(text) {
    if (!submit(text)) return hold([held, text].filter(Boolean).join("\n"));
    localStorage.setItem("said", JSON.stringify([text, ...said.filter(old => old !== text)].slice(0, KEPT)));
    said.splice(0, said.length, ...JSON.parse(localStorage.getItem("said")));
  }

  // The spells, offered while what is typed is a "/" and part of a name.
  function offer() {
    const asked = words.value.match(/^\/([\w-]*)$/), found = asked ? spells.filter(spell => spell.name.includes(asked[1])) : [];
    menu.hidden = !asked;
    at = Math.min(at, Math.max(found.length - 1, 0));
    menu.replaceChildren(...found.map((spell, index) => {
      const row = Object.assign(el("button", "option"), { type: "button", role: "option", ariaSelected: String(index === at) });
      row.append(el("code", "", `/${spell.name}`), el("span", "", spell.words));
      row.onmousedown = press => { press.preventDefault(); menu.hidden = true; words.value === `/${spell.name}` ? form.requestSubmit() : fill(`/${spell.name}`); };
      return row;
    }));
    if (asked && !found.length) menu.append(el("p", "empty", spells.length ? "No spell by that name." : "No spells yet. Ask Gandalf to forge one, then cast it with /name."));
  }

  words.addEventListener("input", async () => {
    back = -1;
    grow(); keep(); look();
    if (words.value === "/") spells = (await json("/spells")) || [];
    offer();
  });
  words.addEventListener("blur", () => { menu.hidden = true; });
  dismiss(() => { menu.hidden = true; }, target => menu.contains(target) || words.contains(target) || $("#spells").contains(target));
  words.addEventListener("keydown", key => {
    const rows = menu.hidden ? [] : [...menu.querySelectorAll("button")], move = { ArrowDown: 1, ArrowUp: -1 }[key.key];
    if (rows.length && move) { key.preventDefault(); at = (at + move + rows.length) % rows.length; return offer(); }
    if (rows.length && ["Enter", "Tab"].includes(key.key)) { key.preventDefault(); return rows[at].onmousedown(key); }
    if (key.key === "Escape" && !menu.hidden) { key.stopPropagation(); menu.hidden = true; }
    if (key.key === "Enter" && !key.shiftKey && !key.isComposing && !TOUCH.matches) { key.preventDefault(); form.requestSubmit(); }
    if (move === -1 && (!words.value || words.value === said[back]) && said[back + 1]) { key.preventDefault(); fill(said[++back]); }
    if (move === 1 && back >= 0 && words.value === said[back]) { key.preventDefault(); fill(said[--back] ?? ""); }
  });
  form.onsubmit = sent => {
    sent.preventDefault();
    const text = words.value.trim();
    if (!text) return busy && halt();
    send(text);
    fill("");
    keep();
    if (matchMedia("(max-width: 820px), (hover: none)").matches) words.blur();  // the keyboard leaves with the message
  };
  $("#spells").onclick = () => { fill("/"); words.focus(); words.dispatchEvent(new Event("input")); };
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
