// The card an event is written and changed on. A repeating event is changed on every day it is held, and can be deleted on one alone.
import { el } from "../dom.js";

const REPEATS = { "": "Never", daily: "Every day", weekdays: "Every weekday", weekly: "Every week", monthly: "Every month", yearly: "Every year" };

async function post(url, body) {  // what went wrong, or nothing
  const reply = await fetch(url, { method: "POST", body: JSON.stringify(body) }).catch(() => null);
  return reply?.ok ? "" : (await reply?.json().catch(() => null))?.error || "Not saved. Try again.";
}

const input = (type, value = "", more = {}) => Object.assign(el("input", "field"), { type, value, ...more });

function field(name, ...inside) {
  const row = el("div", "event-row"), label = el("span", "", name);
  inside.forEach(node => { node.ariaLabel ||= name; });
  row.append(label, ...inside);
  return row;
}

// edit(item, changed): item is an event from the page, or only { start } for a new one. changed() runs once something was kept.
export function edit(item, changed) {
  const card = el("dialog", "event-card"), form = el("form"), first = item.first || item.start, last = item.last || "";
  const title = input("text", item.title, { placeholder: "New event", ariaLabel: "Title", autocomplete: "off" });
  const whole = input("checkbox", "", { checked: first.length === 10, className: "switch" });
  const from = input("date", first.slice(0, 10), { ariaLabel: "Starts on", required: true }), fromTime = input("time", first.slice(11), { ariaLabel: "Starts at" });
  const to = input("date", (last || first).slice(0, 10), { ariaLabel: "Ends on" }), toTime = input("time", last.slice(11), { ariaLabel: "Ends at" });
  const repeats = el("select", "field"), until = input("date", item.until, { ariaLabel: "Repeats until" });
  repeats.append(...Object.entries(REPEATS).map(([value, name]) => new Option(name, value, false, value === (item.repeats || ""))));
  const where = input("text", item.where, { placeholder: "Add a place", autocomplete: "off" });
  const notes = Object.assign(el("textarea", "field"), { value: item.notes || "", rows: 2, placeholder: "Add notes" });
  const untilRow = field("Until", until), problem = el("p", "event-problem"), foot = el("footer");
  problem.setAttribute("role", "alert");

  function fit() {  // only what applies is shown, and an event never ends before the day it starts
    fromTime.hidden = toTime.hidden = whole.checked;
    if (!whole.checked) fromTime.value ||= "09:00";
    if (to.value < from.value) to.value = from.value;
    untilRow.hidden = !repeats.value;
  }

  function said() {
    const start = whole.checked ? from.value : `${from.value} ${fromTime.value}`, later = to.value !== from.value ? to.value : "";
    const end = whole.checked ? later : toTime.value ? `${to.value} ${toTime.value}` : later;
    return { title: title.value, start, end, where: where.value, notes: notes.value, repeats: repeats.value, until: repeats.value ? until.value : "" };
  }

  async function keep(url, body) {
    problem.textContent = await post(url, body);
    if (problem.textContent) return;
    card.close();
    changed();
  }

  const press = (text, cls, run) => Object.assign(el("button", cls, text), { type: run ? "button" : "submit", onclick: run || null });
  const cancel = day => () => keep(`/horizon/${item.id}/cancel`, { day });
  const remove = press("Delete", "danger ghost", () => foot.replaceChildren(  // asked first, where the button was
    ...(item.repeats ? [press("Delete this day", "danger", cancel(item.on)), press("Delete every one", "danger", cancel(""))] : [press("Delete it", "danger", cancel(""))]),
    el("span", "bar-space"), press("Keep", "ghost", buttons)));
  function buttons() {
    foot.replaceChildren(...(item.id ? [remove] : []), el("span", "bar-space"), press("Cancel", "ghost", () => card.close()), press(item.unconfirmed ? "Confirm" : "Save", "primary"));
  }

  form.append(title);
  if (item.unconfirmed) form.append(el("p", "event-note", "Gandalf added this after reading something from outside. Confirm it if it is right."));
  if (item.repeats) form.append(el("p", "event-note", "This event repeats. A change here changes every one."));
  form.append(field("All day", whole), field("Starts", from, fromTime), field("Ends", to, toTime), field("Repeats", repeats), untilRow, field("Where", where), field("Notes", notes), problem, foot);
  form.oninput = fit;
  form.onsubmit = submit => { submit.preventDefault(); keep(item.id ? `/horizon/${item.id}` : "/horizon", said()); };
  card.onclick = click => { if (click.target === card) card.close(); };  // the dark around it
  card.onclose = () => card.remove();
  card.setAttribute("aria-label", item.id ? "Edit event" : "New event");
  card.append(form);
  document.body.append(card);
  fit();
  buttons();
  card.showModal();
  if (item.id) card.focus();  // an event is opened to be read as often as to be changed
}
