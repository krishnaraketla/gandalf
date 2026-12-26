// Calendars in and out, as the .ics files Google, Apple and Outlook share. What a file holds is shown before it is brought in.
import { el, icon } from "../dom.js";
import { card, press } from "./card.js";

async function send(file, look = "") {
  const reply = await fetch(`/horizon/import${look}`, { method: "POST", body: file }).catch(() => null);
  return await reply?.json().catch(() => null) || { error: "Could not read it. Try again." };
}

async function ask(file, changed) {
  const { node, form, foot, buttons, close } = card("Import a calendar"), said = el("p", "", "Reading the file…");
  const show = (text, ...right) => { said.textContent = text[0].toUpperCase() + text.slice(1); buttons([], ...right); };

  async function bring() {
    show("Bringing it in…");
    const { error, new: added, changed: updated } = await send(file);
    show(error || `${added} added, ${updated} updated.`, press("Done", "ghost", close));
    if (!error) changed();
  }

  said.setAttribute("role", "status");
  form.append(el("h3", "sub", file.name), said, foot);
  node.showModal();
  const { error, holds, events } = await send(file, "?look");
  show(error || holds, press("Cancel", "ghost", close), ...(events ? [press("Import", "primary", bring)] : []));
}

// transfer(changed): the two buttons. changed() runs once a calendar was brought in.
export function transfer(changed) {
  const row = el("div", "horizon-files"), pick = Object.assign(el("input"), { type: "file", accept: ".ics,.zip,text/calendar", hidden: true });
  const bring = press("Import a calendar", "ghost", () => pick.click()), save = press("Export", "ghost", () => { location.href = "/horizon/export"; });
  bring.prepend(icon("open"));
  save.prepend(icon("download"));
  pick.onchange = () => { if (pick.files[0]) ask(pick.files[0], changed); pick.value = ""; };
  row.append(bring, save, pick);
  return row;
}
