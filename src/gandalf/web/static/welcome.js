// An empty chat: Gandalf and a greeting, nothing more. The message box stands right under them.
import { el } from "./dom.js";

export function welcome(talk, name) {
  const hour = new Date().getHours(), part = hour >= 5 && hour < 12 ? "morning" : hour >= 12 && hour < 18 ? "afternoon" : "evening";
  const node = el("div", "welcome");
  node.append(el("gandalf-orb", "portrait"), el("h2", "", `Good ${part}${name ? `, ${name}` : ""}.`));
  talk.replaceChildren(node);
}
