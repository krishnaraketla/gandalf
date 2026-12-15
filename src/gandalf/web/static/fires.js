// The Signal Fires page: every fire, when it burns next, and what came of it last time.
import { $, ago, clock, day, el, icon, json, until } from "./dom.js";

const STARTERS = ["Every morning at 8, remind me to plan my day", "Remind me in an hour to stretch", "Every 6 hours, remind me to drink water"];

function schedule({ when, once, next }) {
  if (once) return `Once · ${day(new Date(next))}, ${clock(new Date(next))}`;
  const every = when.match(/^every (\d+)([mh])$/);
  if (!every) return `Every day at ${when}`;
  const [, count, unit] = every, word = unit === "h" ? "hour" : "minute";
  return count === "1" ? `Every ${word}` : `Every ${count} ${word}s`;
}

// idea(text) opens a new chat with the words ready to send.
export function firesView({ idea }) {
  const list = $("#fires"), starters = $("#fire-starters");

  function confirmOut(row, fire, button, render) {
    const ask = el("div", "confirm");
    const yes = ask.appendChild(el("button", "danger", "Put out")), no = ask.appendChild(el("button", "ghost", "Keep"));
    button.replaceWith(ask);
    no.onclick = () => ask.replaceWith(button);
    yes.onclick = async () => { yes.disabled = true; await json(`/fires/${fire.name}/out`, {}); row.remove(); render(); };
    yes.focus();
  }

  function row(fire, render) {  // a card like a spell's: the name, what it does, when it burns next, and what came of it
    const node = el("article", "saved-card fire"), words = el("span"), next = new Date(fire.next), soon = next - Date.now() < 36e5;
    words.append(el("b", "", fire.name.replaceAll("_", " ")), el("small", "", fire.does));
    const chips = words.appendChild(el("div", "chips"));
    for (const [name, text, cls] of [["clock", schedule(fire), ""], ["spark", `Next ${until(next)}`, soon ? "soon" : ""]]) {
      chips.appendChild(el("span", `chip ${cls}`)).append(icon(name), el("span", "", text));
    }
    if (fire.last) {
      const last = words.appendChild(el("div", "last"));
      last.append(el("b", "", `Last lit ${ago(new Date(fire.last.at))}: `), fire.last.outcome);
      last.title = "Show it all";
      last.onclick = () => last.classList.toggle("full");
    }
    const out = el("button", "ghost danger", "Put out");
    out.onclick = () => confirmOut(node, fire, out, render);
    node.append(icon("flame", el("span", "tile ember")), words, out);
    return node;
  }

  function nothing() {
    return el("p", "page-empty", "No Signal Fires burning. Ask Gandalf for a reminder, or to run something on a schedule, and it appears here.");
  }

  starters.replaceChildren(...STARTERS.map(text => Object.assign(el("button", "starter", text), { type: "button", onclick: () => idea(text) })));

  return {
    async refresh() {
      const fires = (await json("/fires")) || [];
      const render = () => { list.classList.toggle("offers", list.children.length > 0); if (!list.children.length) list.append(nothing()); };
      list.replaceChildren(...fires.map(fire => row(fire, render)));
      render();
      return fires.length;
    },
  };
}
