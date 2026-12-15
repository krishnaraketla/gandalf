// The Strong Box page: every secret the box keeps, by the app it belongs to. Only the names are listed. A value is
// never shown here, sent to the mind or the chat, or written to the Record.
import { $, el, json } from "./dom.js";

export function strongboxView() {
  const list = $("#strongbox-list");

  function nothing() {
    return el("p", "empty", "Nothing is kept in the Strong Box yet. A secret appears here once an app or site has been given one.");
  }

  function row(app, names) {
    const node = el("li", "note vault"), body = el("div");
    body.append(el("code", "", app));
    for (const name of names) body.append(el("span", "chip", name));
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
