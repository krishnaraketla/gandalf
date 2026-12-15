// The Spells page, kept plain: a line to write a request Gandalf keeps by name, then the ones saved.
// Say /name in a chat to run one. Deleting asks first, and the server refuses it while a Signal Fire still casts it.
import { $, button, el, icon, json } from "./dom.js";

// The name a spell takes when none is typed: the first few words of what it should do, as a plain name.
export const nameFrom = words => (words.toLowerCase().match(/[a-z0-9]+/g) || []).slice(0, 4).join("_");

export function spellsView() {
  const list = $("#spell-list"), write = $("#spell-new");

  function compose(refresh) {
    const form = el("form", "spell-form");
    const words = Object.assign(el("textarea"), { rows: 1, required: true, ariaLabel: "What the spell should do", placeholder: "What should it do?" });
    const name = Object.assign(el("input"), { autocomplete: "off", spellcheck: false, ariaLabel: "Name", placeholder: "name" });
    const fail = el("p", "card-note bad"), save = el("button", "ghost", "Save");
    fail.hidden = true;
    form.append(words, el("div", "spell-row"));
    form.lastElementChild.append(name, fail, save);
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

  function row(spell, refresh) {  // a card like the suggested connections, with the request and the delete
    const node = el("div", "saved-card"), words = el("span"), trash = button("trash", `Delete /${spell.name}`), fail = el("p", "card-note bad");
    fail.hidden = true;
    words.append(el("b", "", `/${spell.name}`), el("small", "", spell.words));
    for (const fire of spell.fires) words.append(el("small", "", `Signal Fire ${fire.replaceAll("_", " ")}`));
    words.append(fail);
    trash.onclick = () => {  // asked first, in the card itself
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
    node.append(icon("wand", el("span", "tile")), words, trash);
    return node;
  }

  function nothing() {
    return el("p", "page-empty", "No spells yet. Ask Gandalf to forge one.");
  }

  async function refresh() {
    const spells = (await json("/spells")) || [];
    list.replaceChildren(...(spells.length ? [el("div", "offers")] : [nothing()]));
    list.firstElementChild?.append(...spells.map(spell => row(spell, refresh)));
  }

  write.replaceChildren(compose(refresh));
  return { refresh };
}
