// The sidebar: every chat, newest first, grouped by when it was last used.
import { $, el } from "./dom.js";

const GROUPS = [["Today", 1], ["Yesterday", 2], ["Previous 7 days", 8], ["Previous 30 days", 31], ["Older", Infinity]];

function groupOf(at) {
  const midnight = new Date().setHours(0, 0, 0, 0);
  const days = Math.floor((midnight - new Date(at)) / 864e5) + 1;
  return GROUPS.find(([, within]) => days < within)[0];
}

export function sidebar({ go }) {
  const list = $("#chats");
  let chats = [];

  function render(current) {
    list.replaceChildren();
    if (!chats.length) return list.append(el("div", "empty", "Your chats will appear here."));
    let heading = "";
    for (const chat of chats) {
      if (groupOf(chat.at) !== heading) list.append(el("h3", "", heading = groupOf(chat.at)));
      const link = list.appendChild(Object.assign(el("a", chat.id === current ? "on" : ""), { href: `/?chat=${chat.id}`, title: chat.title }));
      if (chat.unread) link.classList.add("unread");
      link.append(el("span", "", chat.title), el("i", "unread-dot"));
      link.onclick = click => { click.preventDefault(); go({ chat: chat.id }); };
    }
  }

  return {
    async refresh(current) {
      chats = await (await fetch("/chats")).json();
      render(current);
    },
    render,
    title: id => chats.find(chat => chat.id === id)?.title,
  };
}
