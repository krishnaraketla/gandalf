// Feedback sounds: a whoosh when a message is sent, a soft chime when Gandalf has answered, taps when he waits on you,
// a low tone when a turn fails. The small button beside the theme turns them off, and the choice is kept.
const FILES = { send: "send.wav", done: "done.wav", needs: "needs.wav", error: "error.wav" };
const clips = Object.fromEntries(Object.entries(FILES).map(([name, file]) => [name, new Audio(`/static/sounds/${file}`)]));
let on = localStorage.getItem("sounds") !== "off";

export function play(name) {
  if (!on) return;
  clips[name].currentTime = 0;
  clips[name].play().catch(() => {});  // a browser may refuse before the first press on the page: then it stays quiet
}

const button = document.querySelector("#sounds");
function show() {
  button.setAttribute("aria-pressed", String(on));
  button.title = on ? "Turn the sounds off" : "Turn the sounds on";
  button.setAttribute("aria-label", button.title);
}
button.addEventListener("click", () => {
  on = !on;
  localStorage.setItem("sounds", on ? "on" : "off");
  show();
});
show();
