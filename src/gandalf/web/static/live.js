// The live view: a fresh picture of the browser Gandalf drives. On a wide screen it opens beside
// the chat when he starts working in one; on a narrow screen the eye in the header opens it.
import { $ } from "./dom.js";

export function liveView() {
  const frame = $("#live"), picture = $("#view"), name = $("#live-app"), eye = $("#open-live");
  const wide = matchMedia("(min-width: 1181px)");
  let app = "", closed = false, timer = 0;

  function show(open) {
    frame.hidden = !open;
    $("#main").classList.toggle("live-on", open);
  }
  const refresh = () => { if (app) picture.src = `/view/${app}?${Date.now()}`; };
  picture.onload = () => { eye.hidden = false; if (!closed && wide.matches) show(true); };
  picture.onerror = () => { app = ""; eye.hidden = true; show(false); };  // that app has no browser to show
  $("#live-close").onclick = () => { closed = true; show(false); };
  eye.onclick = () => { closed = !frame.hidden; show(frame.hidden); };

  return {
    watch(rune) {
      const wanted = rune.split(".")[0];
      if (wanted !== app) closed = false;
      app = wanted;
      name.textContent = `Live · ${app}`;
      frame.classList.add("on");
      refresh();
      clearInterval(timer);
      timer = setInterval(refresh, 900);
    },
    stop() { clearInterval(timer); frame.classList.remove("on"); refresh(); },  // the last picture stays until the next turn
    hide() { clearInterval(timer); app = ""; eye.hidden = true; show(false); },
  };
}
