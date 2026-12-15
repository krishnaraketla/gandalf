// The sign-in card. What is typed goes straight to Gandalf's Strong Box, the sign-in itself happens in
// the user's own browser tab, and the same card reopens for editing whenever a try fails.
import { el, icon } from "./dom.js";
import { card } from "./cards.js";

const host = url => { try { return new URL(url).host; } catch { return "the sign-in page"; } };

export function desk({ put, send, done }) {
  let open = null;

  function build(app, fields) {
    const made = card(put, "Sign in", "link", `${app} asks you to sign in`);
    const typed = Object.keys(fields).length ? "What you type here goes to the Strong Box." : "You do that on its own page.";
    const trust = el("p", "trust"), note = el("p", "card-note");
    trust.append(icon("shield"), el("span", "", `${typed} Gandalf never sees it.`));
    const link = Object.assign(el("a", "to-desk"), { target: "_blank", rel: "noopener", hidden: true });
    const form = el("form", "desk");
    const boxes = Object.entries(fields).map(([name, what]) => form.appendChild(el("label", "", what)).appendChild(
      Object.assign(el("input"), { name, type: name.includes("secret") ? "password" : "text", autocomplete: "off", spellcheck: false, required: true })));
    const go = el("button", "primary", "Sign in");
    const edit = Object.assign(el("button", "", "Edit details"), { type: "button" });
    const stop = Object.assign(el("button", "ghost", "Cancel"), { type: "button" });
    form.appendChild(el("div", "choices")).append(go, edit, stop);
    made.body.append(trust, note, link, form);
    Object.assign(made, { app, note, link, tab: null, waiting: false });
    made.editable = on => {
      boxes.forEach(box => { box.disabled = !on; });
      go.hidden = !on;
      edit.hidden = on || !boxes.length;
      made.waiting = !on;
    };
    form.onsubmit = async submit => {
      submit.preventDefault();
      made.tab = window.open("about:blank");  // opened on the click itself, so the browser allows it
      made.editable(false);
      note.textContent = "Opening the sign-in page.";
      await fetch("/signin", { method: "POST", body: JSON.stringify({ app, values: Object.fromEntries(boxes.map(box => [box.name, box.value])) }) });
    };
    edit.onclick = () => send({ signing: "edit" });
    stop.onclick = () => send(made.waiting ? { signing: false } : { signin: false });
    return made;
  }

  const close = (yes, outcome) => {
    if (!open) return;
    open.settle(yes, outcome);
    open = null;
    done();
  };

  return {
    signin({ app, fields, problem }) {  // asked for the details: the first time, or again after a failed try
      if (!open || open.app !== app) open = build(app, fields);
      open.editable(true);
      open.link.hidden = true;
      Object.assign(open.note, { textContent: problem, className: `card-note${problem ? " bad" : ""}` });
      return open;
    },
    signing({ url }) {  // the user is on their way to the desk
      const opened = open.tab && !open.tab.closed;
      if (opened) open.tab.location = url;
      Object.assign(open.link, { href: url, hidden: false, textContent: `Open ${host(url)}` });
      Object.assign(open.note, { className: "card-note", textContent: `${opened ? "Finish signing in in the tab that opened." : "Your browser kept the new tab from opening: use the link below."} This card updates when you are done.` });
    },
    signed: () => close(true, "Signed in"),
    over: () => close(false, "Not signed in"),  // the turn moved on without a sign-in
  };
}
