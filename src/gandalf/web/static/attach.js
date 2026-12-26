// Files for Gandalf: picked, dropped on the chat, or pasted. Each is uploaded at once and waits over the message box;
// the message then names it as [file: path], the mark made.js shows as the file itself.
import { $, button, el, icon } from "./dom.js";

async function upload(file) {  // { path }, or { error }
  const reply = await fetch(`/upload?name=${encodeURIComponent(file.name)}`, { method: "POST", body: file }).catch(() => null);
  return await reply?.json().catch(() => null) || { error: "Not uploaded." };
}

// changed() runs when a file is added or taken away. busy() is true while one is on its way; take() gives the marks and empties the tray.
export function attaching(changed) {
  const tray = $("#attached"), pick = $("#files"), view = $("#chat-view"), held = () => [...tray.children];

  async function add(file) {
    const chip = el("span", "attached loading"), name = el("span", "", file.name), drop = button("x", `Remove ${file.name}`);
    drop.onclick = () => { chip.remove(); changed(); };
    chip.append(icon("file"), name, drop);
    tray.append(chip);
    changed();
    const { path, error } = await upload(file);
    chip.classList.remove("loading");
    if (path) chip.dataset.path = path;
    else chip.classList.add("failed"), name.textContent = `${file.name}: ${error}`;
    changed();
  }
  const addAll = files => [...files].forEach(add);

  $("#attach").onclick = () => pick.click();
  pick.onchange = () => { addAll(pick.files); pick.value = ""; };
  $("#words").addEventListener("paste", paste => { if (paste.clipboardData.files.length) { paste.preventDefault(); addAll(paste.clipboardData.files); } });
  view.ondragover = drag => { if (drag.dataTransfer.types.includes("Files")) { drag.preventDefault(); view.classList.add("dropping"); } };
  view.ondragleave = drag => view.contains(drag.relatedTarget) || view.classList.remove("dropping");
  view.ondrop = drop => { drop.preventDefault(); view.classList.remove("dropping"); addAll(drop.dataTransfer.files); };

  return {
    any: () => held().some(chip => !chip.classList.contains("failed")),
    busy: () => held().some(chip => chip.classList.contains("loading")),
    take() {
      const marks = held().filter(chip => chip.dataset.path).map(chip => `[file: ${chip.dataset.path}]`);
      tray.replaceChildren();
      return marks.join("\n");
    },
  };
}
