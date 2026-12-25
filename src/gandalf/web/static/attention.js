// Reaching the user. While the page is not in front, a notification says what waits, once they
// have allowed it. A toast is for news from elsewhere while they are here. The tab stays named Gandalf.
// On a home-screen app the notice comes through the service worker, and a Signal Fire can push one
// even when Gandalf is closed.
import { $, el, icon, json } from "./dom.js";

const bytes = text => {
  const raw = text.replaceAll("-", "+").replaceAll("_", "/");
  return Uint8Array.from(atob(raw + "=".repeat((4 - raw.length % 4) % 4)), c => c.charCodeAt(0));
};

export function attention() {
  const bell = $("#notify"), toasts = $("#toasts");
  const can = "Notification" in window;
  const pushes = can && "serviceWorker" in navigator && "PushManager" in window;
  document.title = "Gandalf";
  if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js").catch(() => {});

  const on = () => can && Notification.permission === "granted" && localStorage.getItem("notify") === "on";
  const look = () => {
    const lit = on();
    bell.hidden = !can;
    bell.ariaPressed = String(lit);
    bell.title = lit ? "Notifications are on" : "Notifications are off";
    bell.setAttribute("aria-label", bell.title);
    icon(lit ? "bell" : "bell-off", bell.querySelector("[data-icon]"));
    bell.querySelector(".notify-state").textContent = lit ? "On" : "Off";
  };
  function toast({ icon: name = "flame", title: heading, text, run }) {
    const node = toasts.appendChild(el("button", "toast")), body = el("span");
    body.append(el("b", "", heading), el("span", "", text));
    node.append(icon(name), body);
    const leave = () => { node.classList.add("out"); setTimeout(() => node.remove(), 200); };
    node.onclick = () => { leave(); run?.(); };
    setTimeout(leave, 9000);
  }
  async function arm() {
    if (!pushes) return false;
    const key = (await json("/push"))?.key;
    if (!key) return false;
    const ready = await navigator.serviceWorker.ready;
    const sub = await ready.pushManager.getSubscription()
      || await ready.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: bytes(key) });
    return Boolean(await json("/push", sub.toJSON()));
  }
  async function disarm() {
    if (!pushes) return;
    const sub = await (await navigator.serviceWorker.ready).pushManager.getSubscription();
    if (!sub) return;
    await json("/push", { endpoint: sub.endpoint, off: true });
    await sub.unsubscribe();
  }
  async function show(what, text) {
    const note = { body: text.slice(0, 180), tag: "gandalf", icon: "/static/avatar.png" };
    if ("serviceWorker" in navigator) {
      try { return await (await navigator.serviceWorker.ready).showNotification(what, note); } catch { /* a tab can still use Notification */ }
    }
    const local = new Notification(what, note);
    local.onclick = () => { window.focus(); local.close(); };
  }

  bell.onclick = async () => {
    if (on()) {
      localStorage.setItem("notify", "off");
      await disarm();
      return look();
    }
    const granted = (await Notification.requestPermission()) === "granted";
    let armed = false;
    if (granted) {
      try { armed = await arm(); } catch { armed = false; }
    }
    localStorage.setItem("notify", granted ? "on" : "off");
    look();
    if (!granted && Notification.permission === "denied") toast({ icon: "bell", title: "Notifications are blocked", text: "Allow them for this page in your browser's settings." });
    else if (granted && pushes && !armed) toast({ icon: "bell", title: "Notifications are on for this page", text: "A Signal Fire can reach this phone only after the home-screen app is allowed to push." });
  };
  look();
  if (on()) arm().catch(() => {});

  return {
    toast,
    pushing: pushes,
    // Something waits for the user, or is done. It is only said when they are looking elsewhere.
    // A fire is pushed by the server, so the page does not also raise it.
    flag(what, text = "", pushed = false) {
      if (!document.hidden) return;
      if (!on()) return;
      if (pushed && pushes) return;
      show(what, text);
    },
  };
}
