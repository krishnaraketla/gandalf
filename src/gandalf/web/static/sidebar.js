// The sidebar: every chat, newest first, grouped by when it was last used. A chat's dot says whether
// Gandalf is at work in it, waits on the user there, or has said something not yet read.
import { $, button, el, json } from "./dom.js";

const GROUPS = [["Today", 1], ["Yesterday", 2], ["Previous 7 days", 8], ["Previous 30 days", 31], ["Older", Infinity]];

function groupOf(at) {
  const midnight = new Date().setHours(0, 0, 0, 0);
  const days = Math.floor((midnight - new Date(at)) / 864e5) + 1;
  return GROUPS.find(([, within]) => days < within)[0];
}

// go(where) opens a chat; gone() is called when the open chat has been deleted.
export function sidebar({ go, gone }) {
  const list = $("#chats");
  let chats = [], current = "", busy = {};  // busy: the chat Gandalf is in, and whether he works or waits there

  function row(chat) {
    const link = Object.assign(el("a", chat.id === current ? "chat on" : "chat"), { href: `/?chat=${chat.id}`, title: chat.title });
    const trash = button("trash", "Delete this chat");
    link.dataset.state = busy.chat === chat.id ? busy.state : chat.unread ? "unread" : "";
    link.append(el("span", "", chat.title), el("i", "dot"), trash);
    link.onclick = click => { click.preventDefault(); go({ chat: chat.id }); };
    trash.onclick = click => {  // asked first, in the row itself
      click.preventDefault();
      click.stopPropagation();
      const ask = el("div", "chat asking"), yes = el("button", "danger", "Delete"), no = el("button", "ghost", "Keep");
      ask.append(el("span", "", "Delete this chat?"), yes, no);
      link.replaceWith(ask);
      no.onclick = () => render();
      yes.onclick = async () => {
        await json(`/chats/${chat.id}/delete`, {});
        localStorage.removeItem(`draft:${chat.id}`);
        if (chat.id === current) gone();
        refresh();
      };
      yes.focus();
    };
    return link;
  }

  function render(now = current) {
    current = now;
    list.replaceChildren();
    if (!chats.length) return list.append(el("div", "empty", "Your chats will appear here."));
    let heading = "";
    for (const chat of chats) {
      if (groupOf(chat.at) !== heading) list.append(el("h3", "", heading = groupOf(chat.at)));
      list.append(row(chat));
    }
  }
  async function refresh(now = current) {
    chats = (await json("/chats")) || [];
    render(now);
  }

  return {
    refresh, render,
    mark(chat, state) { if (busy.chat !== chat || busy.state !== state) { busy = { chat, state }; render(); } },
    title: id => chats.find(chat => chat.id === id)?.title,
    all: () => chats,
  };
}
