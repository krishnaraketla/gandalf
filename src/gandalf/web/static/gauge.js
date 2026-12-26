// The context gauge in the top bar: how full the open chat's last call left the model's window.
import { $, dismiss, el } from "./dom.js";

const PARTS = { soul: "Soul", rules: "Rules", runes: "Runes", spells: "Spells", fires: "Signal Fires", horizon: "Horizon", chronicle: "Chronicle", talk: "Conversation", rest: "Other" };
// Longest name first, so gpt-5.4-nano is not taken for gpt-5.4. Kept in step with watch/context.py.
const WINDOWS = [["gpt-5.4-nano", 400_000], ["gpt-5.4-mini", 400_000], ["gpt-6.2-sol", 1_050_000], ["gpt-5.4", 1_050_000],
  ["claude-opus-5-5", 1_000_000], ["claude-sonnet-5-5", 1_000_000], ["claude-haiku-5-5", 1_000_000], ["claude-fable-5", 1_000_000],
  ["gemini-4-hydrogen", 1_048_576], ["gemini-2.5-pro", 1_048_576], ["deepseek-v4-pro", 1_000_000], ["deepseek-flash", 1_000_000]];
const percent = share => `${Math.round(share * 100)}%`;
const tokens = count => `${Math.round(count).toLocaleString()} tokens`;

function used(context) {  // kept answers from before a window was known still have tokens and a model
  if (typeof context?.used === "number") return context.used;
  const size = WINDOWS.find(([name]) => context?.model?.startsWith(name))?.[1];
  return size && context.tokens ? context.tokens / size : undefined;
}

// What fills the window, the largest part first, each as tokens and its share of all that was sent.
function tip({ model, tokens: sent, cost, parts = {} }, share) {
  const node = el("div", "gauge-tip"), rows = el("div", "parts"), total = Object.values(parts).reduce((sum, n) => sum + n, 0);
  const about = [model, sent && tokens(sent), cost != null && `$${+cost.toPrecision(2)} this call`].filter(Boolean).join(" · ");
  for (const [part, count] of Object.entries(parts).sort((a, b) => b[1] - a[1])) {
    if (count) rows.append(el("span", "", PARTS[part] ?? part), el("span", "", tokens(count)), el("span", "", percent(count / total)));
  }
  node.append(el("b", "", `${percent(share)} of the context window`), el("small", "", about), rows);
  return node;
}

export function gauge() {
  const node = Object.assign($("#gauge"), { tabIndex: 0, ariaExpanded: "false" });  // focusable, so the list shows without a mouse too
  const shut = () => {  // a tap elsewhere must hide it even if hover or focus would keep it up
    node.classList.remove("open");
    node.classList.add("shut");
    node.ariaExpanded = "false";
    if (document.activeElement === node) node.blur();
  };
  const open = () => {
    node.classList.remove("shut");
    node.classList.add("open");
    node.ariaExpanded = "true";
  };
  node.onpointerenter = () => node.classList.remove("shut");
  node.onclick = click => {
    if (click.target.closest(".gauge-tip")) return;  // reading the tip is not a click elsewhere
    if (node.classList.contains("open")) return shut();
    open();
  };
  dismiss(shut, target => node.contains(target));
  return {
    show(context) {  // context: the say event's context ({used, parts, ...}) or undefined to hide
      const share = used(context), wasHidden = node.hidden;
      node.hidden = typeof share !== "number";
      if (node.hidden) return;
      if (wasHidden) node.classList.remove("shut");
      node.dataset.level = share > .8 ? "full" : share > .5 ? "filling" : "";
      node.style.setProperty("--used", share);
      node.replaceChildren(el("span", "", percent(share)), tip(context, share));
    },
  };
}
