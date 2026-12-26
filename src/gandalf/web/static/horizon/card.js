// A card over the page, with buttons at its foot. It goes when it is closed, or the dark around it is pressed.
import { el } from "../dom.js";

export const press = (text, cls, run) => Object.assign(el("button", cls, text), { type: run ? "button" : "submit", onclick: run || null });

export function card(name) {
  const node = el("dialog", "event-card"), form = el("form"), foot = el("footer");
  node.setAttribute("aria-label", name);
  node.onclick = click => { if (click.target === node) node.close(); };
  node.onclose = () => node.remove();
  node.append(form);
  document.body.append(node);
  const buttons = (left, ...right) => foot.replaceChildren(...left, el("span", "bar-space"), ...right);
  return { node, form, foot, buttons, close: () => node.close() };
}
