// The card an event is written and changed on. A repeating event is changed on every day it is held, and can be deleted on one alone.
import { el } from "../dom.js";
import { card, press } from "./card.js";
import { fields } from "./fields.js";

async function post(url, body) {  // what went wrong, or nothing
  const reply = await fetch(url, { method: "POST", body: JSON.stringify(body) }).catch(() => null);
  return reply?.ok ? "" : (await reply?.json().catch(() => null))?.error || "Not saved. Try again.";
}

const notes = item => [
  item.unconfirmed && "Gandalf added this after reading something from outside. Confirm it if it is right.",
  item.repeats && "This event repeats. A change here changes every one.",
  item.zone && `Its times are on the clock of ${item.zone.split("/").at(-1).replaceAll("_", " ")}.`,
].filter(Boolean).map(text => el("p", "event-note", text));

// edit(item, changed): item is an event from the page, or only { start } for a new one. changed() runs once something was kept.
export function edit(item, changed) {
  const { node, form, foot, buttons, close } = card(item.id ? "Edit event" : "New event"), { title, rows, fit, said } = fields(item), problem = el("p", "event-problem");
  problem.setAttribute("role", "alert");

  async function keep(url, body) {
    problem.textContent = await post(url, body);
    if (problem.textContent) return;
    close();
    changed();
  }

  const remove = (text, day) => press(text, "danger", () => keep(`/horizon/${item.id}/cancel`, { day }));
  const sure = () => buttons(item.repeats ? [remove("Delete this day", item.on), remove("Delete every one", "")] : [remove("Delete it", "")], press("Keep", "ghost", usual));
  const usual = () => buttons(item.id ? [press("Delete", "danger ghost", sure)] : [], press("Cancel", "ghost", close), press(item.unconfirmed ? "Confirm" : "Save", "primary"));

  form.append(title, ...notes(item), ...rows, problem, foot);
  form.oninput = fit;
  form.onsubmit = submit => { submit.preventDefault(); keep(item.id ? `/horizon/${item.id}` : "/horizon", said()); };
  fit();
  usual();
  node.showModal();
  if (item.id) node.focus();  // an event is opened to be read as often as to be changed
}
