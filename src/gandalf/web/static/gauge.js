// The context gauge in the top bar: how full the open chat's last call left the model's window.
import { $, el } from "./dom.js";

const PARTS = { soul: "Soul", rules: "Rules", runes: "Runes", spells: "Spells", fires: "Signal Fires", chronicle: "Chronicle", talk: "Conversation", rest: "Other" };
const percent = share => `${Math.round(share * 100)}%`;
const tokens = count => `${Math.round(count).toLocaleString()} tokens`;

// What fills the window, the largest part first, each as tokens and its share of all that was sent.
function tip({ model, tokens: sent, cost, parts = {} }, used) {
  const node = el("div", "gauge-tip"), rows = el("div", "parts"), total = Object.values(parts).reduce((sum, n) => sum + n, 0);
  const about = [model, sent && tokens(sent), cost != null && `$${+cost.toPrecision(2)} this call`].filter(Boolean).join(" · ");
  for (const [part, count] of Object.entries(parts).sort((a, b) => b[1] - a[1])) {
    if (count) rows.append(el("span", "", PARTS[part] ?? part), el("span", "", tokens(count)), el("span", "", percent(count / total)));
  }
  node.append(el("b", "", `${percent(used)} of the context window`), el("small", "", about), rows);
  return node;
}

export function gauge() {
  const node = Object.assign($("#gauge"), { tabIndex: 0 });  // focusable, so the list shows without a mouse too
  return {
    show(context) {  // context: the say event's context ({used, parts, ...}) or undefined to hide
      node.hidden = typeof context?.used !== "number";
      if (node.hidden) return;
      node.dataset.level = context.used > .8 ? "full" : context.used > .5 ? "filling" : "";
      node.style.setProperty("--used", context.used);
      node.replaceChildren(el("span", "", percent(context.used)), tip(context, context.used));
    },
  };
}
