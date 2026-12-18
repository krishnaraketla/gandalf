// Cards that wait for the user: an approval, a question, and the Keyhole where a secret is typed.
// Each stands open until it is answered, then folds into one line that says what was decided.
import { $, button, el, icon, pairs } from "./dom.js";

// The shell every card shares. settle(yes, said) folds it into its receipt; over() does so unanswered.
export function card(put, name, iconName, title) {
  const node = Object.assign(el("section", "card"), { role: "group", ariaLabel: name });
  const top = node.appendChild(el("div", "fold")), body = top.appendChild(el("div")).appendChild(el("div", "card-body"));
  const words = el("div");
  words.append(el("small", "eyebrow", name), el("h3", "ask", title));
  body.appendChild(el("header", "card-head")).append(icon(iconName, el("span", "tile")), words);
  const foot = node.appendChild(Object.assign(el("div", "fold receipt"), { inert: true }));
  const receipt = foot.appendChild(el("div")).appendChild(Object.assign(el("p"), { role: "status" }));
  put(node);
  const made = {
    node, body,
    settle(yes, said) {
      if (node.dataset.state) return;
      receipt.append(icon(yes ? "check" : "x"), el("span", "", title), el("b", "", said));
      node.dataset.state = yes ? "yes" : "no";
      top.inert = true;
      foot.inert = false;
      if (node.contains(document.activeElement)) $("#words").focus();
    },
    over: () => made.settle(false, "Not answered"),
    focus: target => { if (!$("#words").value) target.focus({ preventScroll: true }); },  // never from under someone typing
  };
  return made;
}

// A button that says which key presses it.
function keyed(label, key, cls = "") {
  const node = Object.assign(el("button", cls, label), { type: "button" });
  node.append(el("kbd", "", key));
  return node;
}

function inputs(line) {  // "thread.rune {…}": the rune, and its inputs as names and values
  const cast = line.match(/^([\w.-]+) (\{.*\})$/s);
  try { return cast && [cast[1], JSON.parse(cast[2])]; } catch { return null; }
}

// The first line is what is asked. Under it is exactly what would be done: a rune and its inputs, or plain lines.
export function approval(put, send, text, done) {
  const [ask, ...lines] = text.split("\n");
  const made = card(put, "Needs your approval", "shield", ask), cast = lines.length === 1 && inputs(lines[0]);
  if (cast) made.body.append(el("code", "step-rune", cast[0]), pairs(cast[1]));
  else if (lines.length) made.body.append(el("pre", "exact", lines.map(line => line.replace(/^ {2}/, "")).join("\n")));
  const yes = keyed("Approve", "↵", "primary"), no = keyed("Refuse", "esc");
  made.body.appendChild(el("div", "choices")).append(yes, no);
  const answer = approved => { send({ approved }); made.settle(approved, approved ? "Approved" : "Refused"); done(); };
  yes.onclick = () => answer(true);
  no.onclick = () => answer(false);
  made.node.onkeydown = key => { if (key.key === "Escape") { key.stopPropagation(); answer(false); } };
  made.focus(yes);
  return made;
}

// A question with choices: click or tap one, press its number, or type an answer of one's own in the message box.
export function choice(put, send, { text, options }, done) {
  const made = card(put, "Gandalf asks", "question", text);
  const list = made.body.appendChild(Object.assign(el("div", "options"), { role: "radiogroup", ariaLabel: text }));
  const answer = said => { send({ chosen: said }); made.settle(Boolean(said), said || "Skipped"); done(); };
  const rows = options.map((option, at) => {
    const row = list.appendChild(Object.assign(el("button", "option"), { type: "button", role: "radio" }));
    row.append(el("kbd", "", String(at + 1)), el("span", "", option), icon("check"));
    row.onclick = () => answer(option);
    return row;
  });
  const skip = Object.assign(el("button", "ghost", "Skip"), { type: "button", onclick: () => answer("") });
  made.body.appendChild(el("div", "choices")).append(el("span", "card-hint", "Choose one, or type your own answer below."), skip);
  made.node.onkeydown = key => {
    const at = rows.indexOf(document.activeElement), step = { ArrowDown: 1, ArrowUp: -1 }[key.key];
    if (key.key === "Escape") { key.stopPropagation(); answer(""); }
    else if (step) { key.preventDefault(); rows[(at + step + rows.length) % rows.length].focus(); }
    else if (rows[key.key - 1] && !key.metaKey && !key.ctrlKey) { key.preventDefault(); rows[key.key - 1].click(); }
  };
  if (rows[0]) made.focus(rows[0]);
  return { ...made, answer };
}

// Gandalf hands the user his browser: they take it in the live view, do what only they should, and hand it back.
export function handover(put, { text, url }, done, live) {
  const made = card(put, "The browser is yours", "hand", text);
  const where = el("p", "card-note", `On ${url}`);
  const take = keyed("Take the browser", "↵", "primary"), back = Object.assign(el("button", "", "Hand it back"), { type: "button" });
  made.body.append(where, el("p", "trust", "Click and type in the live view. Gandalf waits, and sees nothing you type."));
  made.body.appendChild(el("div", "choices")).append(take, back);
  const given = () => { made.settle(true, "Handed back"); done(); };
  take.onclick = async () => { await live.take(); take.hidden = true; back.classList.add("primary"); back.focus(); };
  back.onclick = () => live.give();
  live.onGive(given);  // handed back from the live view, or from here: either way the card is done
  made.focus(take);
  return made;
}

// What is typed here goes straight to the Strong Box, never into the chat.
// A secret's field: a password box with a peek, so what is typed is never shown unless asked for.
export function secretForm(app, name, label) {
  const form = el("form", "secret");
  const field = Object.assign(el("input"), { type: "password", autocomplete: "off", spellcheck: false, autocapitalize: "off", required: true, ariaLabel: `${app} ${name}` });
  const peek = button("eye", "Show what is typed"), cancel = Object.assign(el("button", "", "Cancel"), { type: "button" });
  peek.onclick = () => { field.type = field.type === "password" ? "text" : "password"; peek.ariaPressed = String(field.type === "text"); };
  form.append(field, peek, el("button", "primary", label), cancel);
  return { form, field, cancel };
}

export function keyhole(put, send, { app, name, text }, done) {
  const made = card(put, "The Keyhole", "lock", `${app} needs your ${name}`);
  const trust = el("p", "trust"), note = el("p", "card-note", text);
  trust.append(icon("shield"), el("span", "", "It goes straight to the Strong Box. Gandalf never sees it."));
  const { form, field, cancel } = secretForm(app, name, "Unlock");
  made.body.append(note, form, trust);
  form.onsubmit = async submit => {
    submit.preventDefault();
    field.type = "password";
    const reply = await fetch("/keyhole", { method: "POST", body: JSON.stringify({ app, name, secret: field.value }) });
    if (!reply.ok) return Object.assign(note, { textContent: "That did not reach the Strong Box. Try again.", className: "card-note bad" });
    made.settle(true, "Entered");
    done();
  };
  cancel.onclick = () => { send({ keyhole: false }); made.settle(false, "Not entered"); done(); };
  made.focus(field);
  return made;
}
