// The sign-in card. What is typed goes straight to Gandalf's Strongbox, the sign-in itself happens in
// the user's own browser tab, and the same card reopens for editing whenever a try fails.
export function desk({ add, el, socket }) {
  let card = null;

  function build(app, fields) {
    const typed = Object.keys(fields).length ? " What you type here goes to the Strongbox." : " You do that on its own page.";
    const item = add("approval", `${app} asks you to sign in.${typed} Gandalf never sees it.`);
    const note = item.appendChild(el("strong", "", ""));
    const link = item.appendChild(Object.assign(el("a", "", "Open the sign-in page"), { target: "_blank", rel: "noopener", hidden: true }));
    const form = item.appendChild(el("form", "desk", ""));
    const inputs = Object.entries(fields).map(([name, what]) => form.appendChild(el("label", "", what)).appendChild(
      Object.assign(el("input", "", ""), { name, type: name.includes("secret") ? "password" : "text", autocomplete: "off", required: true })));
    const go = el("button", "yes", "Sign in");
    const edit = Object.assign(el("button", "", "Edit details"), { type: "button" });
    const stop = Object.assign(el("button", "no", "Cancel"), { type: "button" });
    form.appendChild(el("div", "choices", "")).append(go, edit, stop);
    const made = { app, item, note, link, form, tab: null, waiting: false };
    made.editable = on => {
      inputs.forEach(input => { input.disabled = !on; });
      go.hidden = !on;
      edit.hidden = on || !inputs.length;
      made.waiting = !on;
    };
    form.onsubmit = async submit => {
      submit.preventDefault();
      made.tab = window.open("about:blank");  // opened on the click itself, so the browser allows it
      made.editable(false);
      note.textContent = "Opening the sign-in page.";
      const values = Object.fromEntries(inputs.map(input => [input.name, input.value]));
      await fetch("/signin", { method: "POST", body: JSON.stringify({ app, values }) });
    };
    edit.onclick = () => socket.send(JSON.stringify({ signing: "edit" }));
    stop.onclick = () => socket.send(JSON.stringify(made.waiting ? { signing: false } : { signin: false }));
    return made;
  }

  const close = outcome => {
    if (!card) return;
    card.form.remove();
    card.link.hidden = true;
    card.note.textContent = outcome;
    card = null;
  };

  return {
    signin({ app, fields, problem }) {  // asked for the details: the first time, or again after a failed try
      if (!card || card.app !== app) card = build(app, fields);
      card.editable(true);
      card.link.hidden = true;
      card.note.textContent = problem;
      card.item.scrollIntoView({ block: "end" });
    },
    signing({ url }) {  // the user is on their way to the desk
      const opened = card.tab && !card.tab.closed;
      if (opened) card.tab.location = url;
      Object.assign(card.link, { href: url, hidden: false });
      card.note.textContent = `${opened ? "Finish signing in in the tab that opened." : "Your browser kept the new tab from opening: use the link below."} This card updates when you are done.`;
    },
    signed: () => close("Signed in"),
    over: () => close("Not signed in"),  // the turn moved on without a sign-in
  };
}
