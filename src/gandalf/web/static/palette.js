// The command palette (⌘K): every page, action and chat from one box. What is typed filters them by
// name, and also finds the chats where it was said.
import { $, el, icon, json } from "./dom.js";

// How well the letters of a query are found in a text, in order: starts of words and runs count for more. 0 is no match.
function match(query, text) {
  const wanted = query.toLowerCase().replace(/\s+/g, ""), low = text.toLowerCase();
  let score = 0, from = 0, run = 0;
  for (const letter of wanted) {
    const at = low.indexOf(letter, from);
    if (at < 0) return 0;
    run = at === from && from > 0 ? run + 1 : 0;
    score += 1 + run * 2 + (at === 0 || /[\s\-_/]/.test(low[at - 1]) ? 4 : 0) - Math.min(at - from, 4) * 0.25;
    from = at + 1;
  }
  return Math.max(score, 0.01);
}

// actions: [{ icon, label, keys, run, when }], each listed while its when() holds. chats(): the chats in the sidebar. go(where) opens one.
export function palette({ actions, chats, go }) {
  const dialog = $("#palette"), box = $("#palette-box"), list = $("#palette-list");
  let rows = [], at = 0, asked = 0, timer = 0;

  const chosen = index => {
    at = index;
    rows.forEach((row, i) => { row.ariaSelected = String(i === at); });
    rows[at]?.scrollIntoView({ block: "nearest" });
  };
  const asChat = chat => ({ id: chat.id, icon: "scroll", label: chat.title, about: chat.said?.replace(/\*\*|`/g, ""), run: () => go({ chat: chat.id }) });  // what was said, without its Markdown marks
  const can = () => actions.filter(action => !action.when || action.when());

  function draw(sections) {
    rows = [];
    list.replaceChildren();
    for (const [title, items] of sections) {
      if (items.length && title) list.append(el("h3", "", title));
      for (const item of items) {
        const row = list.appendChild(Object.assign(el("button", "option"), { type: "button", role: "option" })), words = el("span");
        words.append(el("b", "", item.label), el("small", "", item.about));
        row.append(icon(item.icon), words, el("kbd", "", item.keys));
        row.onclick = () => { dialog.close(); item.run(); };
        row.onpointermove = () => at !== rows.indexOf(row) && chosen(rows.indexOf(row));
        rows.push(row);
      }
    }
    if (!rows.length) list.append(el("p", "empty", "Nothing by that name."));
    chosen(0);
  }

  function filter() {
    const query = box.value.trim(), mine = ++asked;
    clearTimeout(timer);
    if (!query) return draw([["Actions", can()], ["Recent chats", chats().slice(0, 6).map(asChat)]]);
    const named = [...can(), ...chats().map(asChat)].map(item => [match(query, item.label), item])
      .filter(([score]) => score).sort((a, b) => b[0] - a[0]).slice(0, 8).map(([, item]) => item);
    draw([["", named]]);
    timer = setTimeout(async () => {  // then the chats where it was said, once the typing pauses
      const said = ((await json("/search", { words: query })) || []).filter(chat => !named.some(item => item.id === chat.id));
      if (mine === asked && said.length) draw([["", named], ["Said in chats", said.map(asChat)]]);
    }, 180);
  }

  box.oninput = filter;
  box.onkeydown = key => {
    const move = { ArrowDown: 1, ArrowUp: -1 }[key.key];
    if (move && rows.length) { key.preventDefault(); chosen((at + move + rows.length) % rows.length); }
    if (key.key === "Enter") { key.preventDefault(); rows[at]?.click(); }
  };
  dialog.onclick = click => { if (click.target === dialog) dialog.close(); };  // a click outside closes it

  return {
    toggle() {
      if (dialog.open) return dialog.close();
      box.value = "";
      dialog.showModal();
      filter();
    },
  };
}
