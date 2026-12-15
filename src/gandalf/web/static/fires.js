// The Signal Fires page: every fire, when it burns next, and what came of it last time.
import { $, ago, clock, day, el, icon, json, until } from "./dom.js";

function schedule({ when, once, next }) {
  if (once) return `Once · ${day(new Date(next))}, ${clock(new Date(next))}`;
  const every = when.match(/^every (\d+)([mh])$/);
  if (!every) return `Every day at ${when}`;
  const [, count, unit] = every, word = unit === "h" ? "hour" : "minute";
  return count === "1" ? `Every ${word}` : `Every ${count} ${word}s`;
}

export function firesView({ idea }) {
  const list = $("#fires");

  function confirmOut(row, fire, button, render) {
    const ask = el("div", "confirm");
    const yes = ask.appendChild(el("button", "danger", "Put out")), no = ask.appendChild(el("button", "ghost", "Keep"));
    button.replaceWith(ask);
    no.onclick = () => ask.replaceWith(button);
    yes.onclick = async () => { yes.disabled = true; await json(`/fires/${fire.name}/out`, {}); row.remove(); render(); };
    yes.focus();
  }

  function row(fire, render) {
    const node = el("article", "fire");
    const badge = icon("flame", el("span", "badge"));
    const body = el("div");
    body.append(el("h3", "", fire.name.replaceAll("_", " ")), el("div", "does", fire.does));
    const chips = body.appendChild(el("div", "chips"));
    const next = new Date(fire.next), soon = next - Date.now() < 36e5;
    for (const [name, text, cls] of [["clock", schedule(fire), ""], ["spark", `Next ${until(next)}`, soon ? "soon" : ""]]) {
      chips.appendChild(el("span", `chip ${cls}`)).append(icon(name), el("span", "", text));
    }
    if (fire.last) {
      const last = body.appendChild(el("div", "last"));
      last.append(el("b", "", `Last lit ${ago(new Date(fire.last.at))}: `), fire.last.outcome);
      last.title = "Show it all";
      last.onclick = () => last.classList.toggle("full");
    }
    const out = el("button", "ghost danger", "Put out");
    out.onclick = () => confirmOut(node, fire, out, render);
    node.append(badge, body, out);
    return node;
  }

  function nothing() {
    const node = el("div", "nothing");
    const start = el("button", "primary", "Ask Gandalf to set one");
    start.onclick = () => idea("Every morning at 8, remind me to plan my day");
    node.append(icon("flame"), el("h3", "", "No Signal Fires burning"),
      el("p", "", "Ask Gandalf for a reminder, or to run something on a schedule, and it appears here."), start);
    return node;
  }

  return {
    async refresh() {
      const fires = (await json("/fires")) || [];
      const render = () => { if (!list.children.length) list.append(nothing()); };
      list.replaceChildren(...fires.map(fire => row(fire, render)));
      render();
      return fires.length;
    },
  };
}
