// The page's frame: the sidebar's folding, the theme, the keyboard, and the commands the palette lists.
import { $, icon } from "./dom.js";
import { keyboard } from "./keyboard.js";
import { palette } from "./palette.js";

const THEMES = { light: { icon: "sun", turn: "dark", paper: "#f5f5f7" }, dark: { icon: "moon", turn: "light", paper: "#161617" } };

// does: what the commands do, by name. chats(): the chats the palette can open.
export function chrome({ does, chats }) {
  const root = document.documentElement, phone = matchMedia("(max-width: 820px)");

  function menu(open) {  // on a phone the sidebar slides over the page
    document.body.classList.toggle("menu-open", open);
    $("#scrim").hidden = !open;
  }
  function fold() {  // on a wide screen it folds away, and stays so
    if (phone.matches) return menu(!document.body.classList.contains("menu-open"));
    root.dataset.side = root.dataset.side === "closed" ? "open" : "closed";
    localStorage.setItem("side", root.dataset.side);
  }
  function theme(turn) {  // light or dark: the system's until the button is pressed, then what was picked
    if (turn) localStorage.setItem("theme", root.dataset.theme = THEMES[root.dataset.theme].turn);
    const now = THEMES[root.dataset.theme];
    icon(now.icon, $("#theme").firstElementChild);
    $("#theme").title = `Switch to ${now.turn}`;
    for (const meta of document.querySelectorAll('meta[name="theme-color"]')) meta.content = now.paper;  // the browser's own bars follow
  }
  theme();

  keyboard();

  const commands = palette({ chats, go: does.go, actions: [
    { icon: "plus", label: "New chat", keys: "⌘⇧O", run: does.fresh },
    { icon: "flame", label: "Signal Fires", run: () => does.go({ view: "fires" }) },
    { icon: "link", label: "Mithril threads", run: () => does.go({ view: "threads" }) },
    { icon: "wand", label: "Spells", run: () => does.go({ view: "spells" }) },
    { icon: "lock", label: "Strong Box", run: () => does.go({ view: "strongbox" }) },
    { icon: "calendar", label: "Horizon", run: () => does.go({ view: "horizon" }) },
    { icon: "memory", label: "Chronicle", run: () => does.go({ view: "chronicle" }) },
    { icon: "scroll", label: "Seeing-stone Record", run: does.record },
    { icon: "stop", label: "Stop Gandalf", run: does.stop, when: does.working },
    { icon: "copy", label: "Copy this chat as Markdown", run: does.copy, when: does.chatting },
    { icon: "pencil", label: "Rename this chat", run: does.rename, when: does.chatting },
    { icon: "bell", label: "Notifications on or off", run: () => $("#notify").click() },
    { icon: "moon", label: "Light or dark", run: () => theme(true) },
    { icon: "sidebar", label: "Show or hide the sidebar", keys: "⌘B", run: fold },
  ] });

  $("#menu").onclick = fold;
  $("#fold-side").onclick = fold;
  $("#scrim").onclick = () => menu(false);
  $("#new").onclick = does.fresh;
  $("#new-here").onclick = does.fresh;
  $("#find").onclick = () => { menu(false); commands.toggle(); };
  $("#theme").onclick = () => theme(true);
  addEventListener("keydown", key => {
    const held = key.metaKey || key.ctrlKey, letter = key.key.toLowerCase(), typing = document.activeElement.matches("input, textarea, [contenteditable=true]");
    if (held && letter === "k") { key.preventDefault(); commands.toggle(); }
    if (held && key.shiftKey && letter === "o") { key.preventDefault(); does.fresh(); }
    if (held && letter === "b") { key.preventDefault(); fold(); }
    if (key.key === "Escape") { does.record(false); menu(false); }
    if (key.key === "/" && !typing) { key.preventDefault(); does.focus(); }
    if (key.key === "?" && !typing) commands.toggle();
  });
  return { menu };
}
