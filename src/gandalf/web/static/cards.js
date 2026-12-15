// Cards that wait for the user: an approval, and the Keyhole where a secret is typed.
import { el, icon } from "./dom.js";

export function card(put, label, iconName) {
  const node = el("div", "card");
  const top = node.appendChild(el("div", "label"));
  top.append(icon(iconName), el("span", "", label));
  return put(node);
}

function answered(node, yes, text) {
  node.querySelectorAll(".choices").forEach(row => row.remove());
  const mark = node.appendChild(el("span", `answered ${yes ? "yes" : "no"}`));
  mark.append(icon(yes ? "check" : "x"), el("span", "", text));
}

// The question's first line is what is asked; the lines under it are the exact details.
export function approval(put, send, text) {
  const [ask, ...details] = text.split("\n");
  const node = card(put, "Needs your approval", "alert");
  node.append(el("div", "ask", ask));
  if (details.length) node.append(el("pre", "", details.map(line => line.replace(/^ {2}/, "")).join("\n")));
  const choices = node.appendChild(el("div", "choices"));
  const yes = choices.appendChild(el("button", "yes", "Approve")), no = choices.appendChild(el("button", "", "Refuse"));
  const answer = approved => () => { send({ approved }); answered(node, approved, approved ? "Approved" : "Refused"); };
  yes.onclick = answer(true);
  no.onclick = answer(false);
  yes.focus({ preventScroll: true });
}

// What is typed here goes straight to the Strongbox, never into the chat.
export function keyhole(put, send, { app, name, text }) {
  const node = card(put, "The Keyhole", "key");
  node.append(el("div", "ask", `${app} needs your ${name}`), el("strong", "", `${text}. It goes to the Strongbox; Gandalf never sees it.`));
  const form = node.appendChild(el("form", "choices"));
  const field = Object.assign(el("input"), { type: "password", autocomplete: "off", ariaLabel: `${app} ${name}` });
  const cancel = Object.assign(el("button", "", "Cancel"), { type: "button" });
  form.append(field, el("button", "yes", "Unlock"), cancel);
  form.onsubmit = async submit => {
    submit.preventDefault();
    await fetch("/keyhole", { method: "POST", body: JSON.stringify({ app, name, secret: field.value }) });
    answered(node, true, "Entered");
  };
  cancel.onclick = () => { send({ keyhole: false }); answered(node, false, "Not entered"); };
  field.focus();
}

// A question with choices. The user may pick one, or type their own answer.
export function choice(put, send, { text, options }) {
  const node = card(put, "Gandalf asks", "spark");
  node.append(el("div", "ask", text));
  const choices = node.appendChild(el("div", "choices"));
  const pick = answer => { send({ chosen: answer }); answered(node, true, answer); };
  for (const option of options) {
    const button = choices.appendChild(el("button", "", option));
    button.onclick = () => pick(option);
  }
  const form = node.appendChild(el("form", "choices"));
  const own = Object.assign(el("input"), { placeholder: "Or say something else", ariaLabel: "Your own answer" });
  form.append(own, el("button", "", "Send"));
  form.onsubmit = submit => { submit.preventDefault(); if (own.value.trim()) { form.remove(); pick(own.value.trim()); } };
}
