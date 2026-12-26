// The saved spells, offered while what is typed in the message box is a "/" and part of a name.
import { $, dismiss, el, json } from "./dom.js";

// typed() looks again after a change; key(event) says whether the menu took the key.
export function slash({ words, form, fill }) {
  const menu = $("#slash"), close = () => { menu.hidden = true; };
  let spells = [], at = 0;

  function row(spell, index) {
    const node = Object.assign(el("button", "option"), { type: "button", role: "option", ariaSelected: String(index === at) });
    node.append(el("code", "", `/${spell.name}`), el("span", "", spell.words));
    node.onmousedown = press => { press.preventDefault(); close(); words.value === `/${spell.name}` ? form.requestSubmit() : fill(`/${spell.name}`); };
    return node;
  }

  function offer() {
    const asked = words.value.match(/^\/([\w-]*)$/), found = asked ? spells.filter(spell => spell.name.includes(asked[1])) : [];
    menu.hidden = !asked;
    at = Math.min(at, Math.max(found.length - 1, 0));
    menu.replaceChildren(...found.map(row));
    if (asked && !found.length) menu.append(el("p", "empty", spells.length ? "No spell by that name." : "No spells yet. Ask Gandalf to forge one, then cast it with /name."));
  }

  async function typed() {
    if (words.value === "/") spells = (await json("/spells")) || [];
    offer();
  }

  function key(event) {
    const rows = menu.hidden ? [] : [...menu.querySelectorAll("button")], move = { ArrowDown: 1, ArrowUp: -1 }[event.key];
    if (event.key === "Escape" && !menu.hidden) return event.stopPropagation(), close(), true;
    if (!rows.length || !(move || ["Enter", "Tab"].includes(event.key))) return false;
    event.preventDefault();
    if (move) at = (at + move + rows.length) % rows.length, offer();
    else rows[at].onmousedown(event);
    return true;
  }

  words.addEventListener("blur", close);
  dismiss(close, target => menu.contains(target) || words.contains(target) || $("#spells").contains(target));
  $("#spells").onclick = () => { fill("/"); words.focus(); words.dispatchEvent(new Event("input")); };
  return { typed, key };
}
