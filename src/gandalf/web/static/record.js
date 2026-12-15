// The Seeing-stone Record, in a drawer: the latest of everything Gandalf did, newest first.
import { $, el, json } from "./dom.js";

export function recordDrawer() {
  const drawer = $("#record-drawer"), list = $("#record");

  async function refresh() {
    if (drawer.hidden) return;
    const entries = (await json("/record")) || [];
    list.replaceChildren(...entries.reverse().map(({ at, event, ...details }) => {
      const item = el("li");
      item.append(el("time", "", new Date(at).toLocaleTimeString()), el("b", "", event), el("span", "", JSON.stringify(details)));
      return item;
    }));
  }

  $("#open-record").onclick = () => { drawer.hidden = !drawer.hidden; refresh(); };
  $("#close-record").onclick = () => { drawer.hidden = true; };
  return { refresh, close: () => { drawer.hidden = true; } };
}
