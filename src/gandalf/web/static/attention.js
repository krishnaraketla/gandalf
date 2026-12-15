// Reaching the user. While the page is not in front, the tab's title says what waits and, once they
// have allowed it, so does a notification. A toast is for news from elsewhere while they are here.
import { $, el, icon } from "./dom.js";

export function attention() {
  const bell = $("#notify"), toasts = $("#toasts"), can = "Notification" in window;
  let title = document.title, waiting = "";

  const on = () => can && Notification.permission === "granted" && localStorage.getItem("notify") === "on";
  const paint = () => { document.title = waiting && document.hidden ? `● ${waiting}` : title; };
  const look = () => { bell.hidden = !can; bell.ariaPressed = String(on()); bell.title = on() ? "Notifications are on" : "Notify me when Gandalf needs me"; };
  document.addEventListener("visibilitychange", () => { if (!document.hidden) waiting = ""; paint(); });

  function toast({ icon: name = "flame", title: heading, text, run }) {
    const node = toasts.appendChild(el("button", "toast")), body = el("span");
    body.append(el("b", "", heading), el("span", "", text));
    node.append(icon(name), body);
    const leave = () => { node.classList.add("out"); setTimeout(() => node.remove(), 200); };
    node.onclick = () => { leave(); run?.(); };
    setTimeout(leave, 9000);
  }

  bell.onclick = async () => {
    const wanted = !on() && (await Notification.requestPermission()) === "granted";
    localStorage.setItem("notify", wanted ? "on" : "off");
    look();
    if (!wanted && Notification.permission === "denied") toast({ icon: "bell", title: "Notifications are blocked", text: "Allow them for this page in your browser's settings." });
  };
  look();

  return {
    toast,
    title(text) { title = text; paint(); },
    // Something waits for the user, or is done. It is only said when they are looking elsewhere.
    flag(what, text = "") {
      if (!document.hidden) return;
      waiting = what;
      paint();
      if (!on()) return;
      const note = new Notification(what, { body: text.slice(0, 180), tag: "gandalf", icon: "/static/mark.svg" });
      note.onclick = () => { window.focus(); note.close(); };
    },
  };
}
