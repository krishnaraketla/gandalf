// The sidebar: every chat, newest first, grouped by when it was last used. A chat's dot says whether
// Gandalf is at work in it, waits on the user there, or has said something not yet read. Spaces sit
// above the chats, in a section that folds.
import { $, button, el, icon, json } from "./dom.js";

const GROUPS = [["Today", 1], ["Yesterday", 2], ["Previous 7 days", 8], ["Previous 30 days", 31], ["Older", Infinity]];
const SPACE = /^[a-z][a-z0-9_]{0,40}$/;

function groupOf(at) {
  const midnight = new Date().setHours(0, 0, 0, 0);
  const days = Math.floor((midnight - new Date(at)) / 864e5) + 1;
  return GROUPS.find(([, within]) => days < within)[0];
}

const titled = name => name.replaceAll("_", " ");

// go(where) opens a chat or a space; gone() is called when the open chat has been deleted.
export function sidebar({ go, gone }) {
  const list = $("#chats"), spacesBox = $("#spaces");
  let chats = [], current = "", busy = {};  // busy: the chat Gandalf is in, and whether he works or waits there
  let spaces = [], openSpace = "", folded = localStorage.getItem("spaces") !== "open";

  function row(chat) {
    const link = Object.assign(el("a", chat.id === current ? "chat on" : "chat"), { href: `/?chat=${chat.id}`, title: chat.title });
    const pin = button("pin", chat.pinned ? "Unpin this chat" : "Pin this chat"), trash = button("trash", "Delete this chat");
    pin.setAttribute("aria-pressed", String(Boolean(chat.pinned)));
    link.dataset.state = busy.chat === chat.id ? busy.state : chat.unread ? "unread" : "";
    link.append(el("span", "", chat.title), el("i", "dot"), pin, trash);
    link.onclick = click => { click.preventDefault(); go({ chat: chat.id }); };
    pin.onclick = click => {  // the chat moves to the Pinned section, or back to its day
      click.preventDefault();
      click.stopPropagation();
      json(`/chats/${chat.id}/pin`, { on: !chat.pinned }).then(() => refresh());
    };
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

  function renderSpaces(now = openSpace) {
    openSpace = now;
    spacesBox.replaceChildren();
    const head = Object.assign(el("button", "spaces-head"), { type: "button", ariaExpanded: String(!folded) });
    head.append(icon("app"), el("span", "", "Spaces"), icon("chevron"));
    head.onclick = () => {
      folded = !folded;
      localStorage.setItem("spaces", folded ? "closed" : "open");
      renderSpaces();
    };
    spacesBox.append(head);
    if (folded) return;
    const body = el("div", "spaces-list");
    if (!spaces.length) body.append(el("div", "empty", "No spaces yet."));
    for (const name of spaces) {
      const link = Object.assign(el("a", name === openSpace ? "chat on" : "chat"), { href: `/?space=${name}`, title: titled(name) });
      link.append(icon("app"), el("span", "", titled(name)));
      link.onclick = click => { click.preventDefault(); go({ view: "space", space: name }); };
      body.append(link);
    }
    spacesBox.append(body);
  }

  function render(now = current, space = openSpace) {
    current = now;
    list.replaceChildren();
    renderSpaces(space);
    if (!chats.length) return list.append(el("div", "empty", "Your chats will appear here."));
    const pinned = chats.filter(chat => chat.pinned), days = chats.filter(chat => !chat.pinned);
    if (pinned.length) {  // the section is there only while a chat is pinned
      list.append(el("h3", "", "Pinned"));
      for (const chat of pinned) list.append(row(chat));
    }
    let heading = "";
    for (const chat of days) {
      if (groupOf(chat.at) !== heading) list.append(el("h3", "", heading = groupOf(chat.at)));
      list.append(row(chat));
    }
  }
  async function refresh(now = current) {
    chats = (await json("/chats")) || [];
    spaces = ((await json("/spaces")) || []).filter(name => SPACE.test(name));
    render(now);
  }

  return {
    refresh, render,
    mark(chat, state) { if (busy.chat !== chat || busy.state !== state) { busy = { chat, state }; render(); } },
    title: id => chats.find(chat => chat.id === id)?.title,
    all: () => chats,
    space: name => spaces.includes(name),
  };
}
