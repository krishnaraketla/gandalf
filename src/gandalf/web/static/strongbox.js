// The Strong Box page: every secret the box keeps, by the app it belongs to. Only the names are listed. A value is
// never shown here, sent to the mind or the chat, or written to the Record. A key's keyhole opens a field in its place
// to type a new value, which goes straight into the box.
import { secretForm } from "./cards.js";
import { $, button, el, json } from "./dom.js";

export function strongboxView() {
  const list = $("#strongbox-list");

  function nothing() {
    return el("p", "empty", "Nothing is kept in the Strong Box yet. A secret appears here once an app or site has been given one.");
  }

  // A key's name and its keyhole. The keyhole swaps the name for a field to type the new value, and back once it is kept.
  function key(app, name) {
    const line = el("span", "key"), lock = button("lock", `Change ${app} ${name}`);
    line.append(el("span", "chip", name), lock);
    lock.onclick = () => {
      const { form, field, cancel } = secretForm(app, name, "Keep");
      const note = el("p", "card-note", `The new ${name}. It goes straight to the Strong Box. Gandalf never sees it.`), edit = el("div", "key-edit");
      const close = () => edit.replaceWith(line);
      edit.append(form, note);
      cancel.onclick = close;
      form.onsubmit = async submit => {
        submit.preventDefault();
        field.type = "password";
        const reply = await fetch(`/strongbox/${encodeURIComponent(app)}/${encodeURIComponent(name)}`, { method: "POST", body: JSON.stringify({ secret: field.value }) });
        if (!reply.ok) {
          note.textContent = "That did not reach the Strong Box. Try again.";
          note.className = "card-note bad";
          return;
        }
        field.value = "";
        close();
      };
      line.replaceWith(edit);
      field.focus();
    };
    return line;
  }

  function row(app, names) {
    const node = el("li", "note vault"), body = el("div");
    body.append(el("code", "", app));
    for (const name of names) body.append(key(app, name));
    node.append(body);
    return node;
  }

  async function refresh() {
    const kept = (await json("/strongbox")) || [];
    const apps = Object.entries(Object.groupBy(kept, ({ app }) => app));
    list.replaceChildren(...(apps.length ? [el("ul", "group")] : [nothing()]));
    list.firstElementChild?.append(...apps.map(([app, items]) => row(app, items.map(item => item.name))));
  }

  return { refresh };
}
