// What an event is written in: its fields, and what they say.
import { el } from "../dom.js";

const REPEATS = { "": "Never", daily: "Every day", weekdays: "Every weekday", weekly: "Every week", monthly: "Every month", yearly: "Every year" };
const input = (type, value = "", more = {}) => Object.assign(el("input", "field"), { type, value, ...more });

function row(name, ...inside) {
  const node = el("div", "event-row");
  inside.forEach(field => { field.ariaLabel ||= name; });
  node.append(el("span", "", name), ...inside);
  return node;
}

function choices(item) {
  const node = el("select", "field"), own = item.repeats && !(item.repeats in REPEATS) ? { [item.repeats]: item.repeating } : {};  // a rule of its own
  node.append(...Object.entries({ ...REPEATS, ...own }).map(([value, name]) => new Option(name, value, false, value === (item.repeats || ""))));
  return node;
}

// fields(item) gives the title's field, the rows under it, fit() to show only what applies, and said() for what is written.
export function fields(item) {
  const first = item.first || item.start, last = item.last || "";
  const title = input("text", item.title, { placeholder: "New event", ariaLabel: "Title", autocomplete: "off" });
  const whole = input("checkbox", "", { checked: first.length === 10, className: "switch" });
  const from = input("date", first.slice(0, 10), { ariaLabel: "Starts on", required: true }), fromTime = input("time", first.slice(11), { ariaLabel: "Starts at" });
  const to = input("date", (last || first).slice(0, 10), { ariaLabel: "Ends on" }), toTime = input("time", last.slice(11), { ariaLabel: "Ends at" });
  const repeats = choices(item), until = input("date", item.until), untilRow = row("Until", until);
  const where = input("text", item.where, { placeholder: "Add a place", autocomplete: "off" });
  const notes = Object.assign(el("textarea", "field"), { value: item.notes || "", rows: 2, placeholder: "Add notes" });

  function fit() {  // an event never ends before the day it starts
    fromTime.hidden = toTime.hidden = whole.checked;
    if (!whole.checked) fromTime.value ||= "09:00";
    if (to.value < from.value) to.value = from.value;
    untilRow.hidden = !repeats.value;
  }

  function said() {
    const later = to.value !== from.value ? to.value : "";
    return {
      title: title.value, where: where.value, notes: notes.value, repeats: repeats.value, until: repeats.value && until.value,
      start: whole.checked ? from.value : `${from.value} ${fromTime.value}`,
      end: whole.checked || !toTime.value ? later : `${to.value} ${toTime.value}`,
    };
  }

  const rows = [row("All day", whole), row("Starts", from, fromTime), row("Ends", to, toTime), row("Repeats", repeats), untilRow, row("Where", where), row("Notes", notes)];
  return { title, rows, fit, said };
}
