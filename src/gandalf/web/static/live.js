// The live view: a fresh picture of the browser Gandalf drives. On a wide screen it opens beside
// the chat when he starts working in one; on a narrow screen the eye in the header opens it.
// The user can take his browser over: their clicks, scrolls and keys go to it, and he waits until they hand it back.
import { $, json } from "./dom.js";

const KEYS = new Set(["Enter", "Backspace", "Tab", "Escape", "Delete", "Home", "End", "PageUp", "PageDown",
  "ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight"]);

export function liveView() {
  const frame = $("#live"), picture = $("#view"), name = $("#live-app"), eye = $("#open-live");
  const takeBtn = $("#live-take"), giveBtn = $("#live-give"), backBtn = $("#live-back");
  const wide = matchMedia("(min-width: 1181px)");
  let app = "", closed = false, timer = 0, held = false, given = null, wheel = 0;

  function show(open) {
    frame.hidden = !open;
    $("#main").classList.toggle("live-on", open);
  }
  const refresh = () => { if (app) picture.src = `/view/${app}?${Date.now()}`; };
  const every = ms => { clearInterval(timer); timer = setInterval(refresh, ms); };
  const act = doing => json(`/view/${app}/act`, doing);
  picture.onload = () => { eye.hidden = false; if (!closed && wide.matches) show(true); };
  picture.onerror = () => { app = ""; eye.hidden = true; show(false); };  // that app has no browser to show
  $("#live-close").onclick = () => { closed = true; show(false); };
  eye.onclick = () => { closed = !frame.hidden; show(frame.hidden); };

  function hold(on) {  // the user's hands are on the browser, or not
    held = on;
    frame.classList.toggle("held", on);
    takeBtn.hidden = on || app !== "browser";
    giveBtn.hidden = backBtn.hidden = !on;
    picture.tabIndex = on ? 0 : -1;
    if (on) { picture.focus(); every(350); } else if (app) every(900);
  }
  const share = event => {  // where on the picture, as a share of its width and height
    const box = picture.getBoundingClientRect();
    return { x: (event.clientX - box.left) / box.width, y: (event.clientY - box.top) / box.height };
  };
  picture.onclick = async event => { if (held) { picture.focus(); await act({ do: "click", ...share(event) }); refresh(); } };
  picture.onwheel = event => {
    if (!held) return;
    event.preventDefault();
    wheel += event.deltaY;
    clearTimeout(picture.wheeling);
    picture.wheeling = setTimeout(() => { act({ do: "scroll", dy: wheel, ...share(event) }); wheel = 0; }, 80);
  };
  picture.onkeydown = event => {
    if (!held) return;
    const chord = [event.metaKey && "Meta", event.ctrlKey && "Control", event.altKey && "Alt"].filter(Boolean);
    if (event.key.length === 1 && !chord.length) act({ do: "type", text: event.key });
    else if (KEYS.has(event.key) || (chord.length && event.key.length === 1 && event.key !== "v")) {
      act({ do: "key", key: [...chord, event.shiftKey && event.key.length > 1 ? "Shift" : "", event.key].filter(Boolean).join("+") });
    } else return;
    event.preventDefault();
  };
  picture.onpaste = event => { if (held) { event.preventDefault(); act({ do: "type", text: event.clipboardData.getData("text") }); } };
  backBtn.onclick = () => act({ do: "back" });

  const live = {
    watch(rune) {
      const wanted = rune.split(".")[0];
      if (wanted !== app) closed = false;
      app = wanted;
      name.textContent = `Live · ${app}`;
      frame.classList.add("on");
      takeBtn.hidden = held || app !== "browser";
      refresh();
      every(held ? 350 : 900);
    },
    async take() {
      if (app !== "browser") live.watch("browser");
      closed = false;
      show(true);
      if ((await act({ do: "take" }))?.held) hold(true);
    },
    async give() {
      await act({ do: "give" });
      hold(false);
      given?.();
      given = null;
    },
    onGive(callback) { given = callback; },
    stop() { if (!held) clearInterval(timer); frame.classList.remove("on"); refresh(); },  // the last picture stays until the next turn
    hide() { if (held) return; clearInterval(timer); app = ""; eye.hidden = true; takeBtn.hidden = true; show(false); },
  };
  takeBtn.onclick = live.take;
  giveBtn.onclick = live.give;
  return live;
}
