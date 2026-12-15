// The Spells page: the requests Gandalf keeps by name (say /name in a chat to run one), a form to write a
// new one from a description, and a way to delete one. Deleting asks first, and the server refuses it while
// a Signal Fire still casts that spell.
import { $, button, el, icon, json } from "./dom.js";

// The name a spell takes when none is typed: the first few words of what it should do, as a plain name.
export const nameFrom = words => (words.toLowerCase().match(/[a-z0-9]+/g) || []).slice(0, 4).join("_");

export function spellsView() {
  const list = $("#spell-list"), write = $("#spell-new");

  function compose(refresh) {
    const form = el("form", "group compose"), words = Object.assign(el("textarea"), { rows: 3, required: true, ariaLabel: "What the spell should do",
      placeholder: "Summarize my unread mail from today, and list anything that needs a reply" });
    const name = Object.assign(el("input"), { autocomplete: "off", spellcheck: false, ariaLabel: "Name, for /name", placeholder: "Made from the first words if left blank" });
    const fail = el("p", "card-note bad"), save = el("button", "primary", "Save spell");
    fail.hidden = true;
    const what = el("label", "", "What should it do?"), called = el("label", "", "Name, for /name");
    what.append(words);
    called.append(name);
    form.append(what, called, el("div", "choices"));
    form.lastElementChild.append(fail, save);
    form.onsubmit = async submit => {
      submit.preventDefault();
      const text = words.value.trim(), called = (name.value.trim() || nameFrom(text)).toLowerCase();
      save.disabled = true;
      const reply = await fetch("/spells", { method: "POST", body: JSON.stringify({ name: called, words: text }) });
      save.disabled = false;
      if (!reply.ok) {
        fail.textContent = (await reply.json().catch(() => ({}))).error || "That did not save. Try again.";
        fail.hidden = false;
        return;
      }
      form.reset();
      fail.hidden = true;
      refresh();
    };
    words.addEventListener("input", () => { fail.hidden = true; });
    return form;
  }

  function row(spell, refresh) {
    const node = el("li", "note spell"), body = el("div"), trash = button("trash", `Delete /${spell.name}`), fail = el("p", "card-note bad");
    fail.hidden = true;
    body.append(el("code", "", `/${spell.name}`), el("span", "spell-words", spell.words));
    for (const fire of spell.fires) body.append(el("span", "chip", `Signal Fire · ${fire.replaceAll("_", " ")}`));
    body.append(fail);
    trash.onclick = () => {  // asked first, in the row itself
      const ask = el("div", "confirm"), yes = el("button", "danger", "Delete"), no = el("button", "ghost", "Keep");
      ask.append(yes, no);
      trash.replaceWith(ask);
      no.onclick = () => ask.replaceWith(trash);
      yes.onclick = async () => {
        const reply = await fetch(`/spells/${spell.name}/delete`, { method: "POST" });
        if (reply.ok) return refresh();
        fail.textContent = (await reply.json().catch(() => ({}))).error || "That did not delete. Try again.";
        fail.hidden = false;
        ask.replaceWith(trash);
      };
      yes.focus();
    };
    node.append(body, trash);
    return node;
  }

  function nothing() {
    const node = el("div", "nothing"), start = el("button", "primary", "Write one");
    start.onclick = () => { $("#spell-new textarea").focus(); };
    node.append(icon("wand"), el("h3", "", "No spells yet"),
      el("p", "", "A spell is a request you repeat. Say /name in any chat to run it, or light a Signal Fire to run it on a schedule."), start);
    return node;
  }

  async function refresh() {
    const spells = (await json("/spells")) || [];
    list.replaceChildren(...(spells.length ? [el("ul", "group")] : [nothing()]));
    list.firstElementChild?.append(...spells.map(spell => row(spell, refresh)));
  }

  write.replaceChildren(compose(refresh));
  return { refresh };
}
