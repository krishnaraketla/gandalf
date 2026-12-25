// Feedback sounds: a whoosh when a message is sent, a soft chime when Gandalf has answered, taps when he waits on you,
// a low tone when a turn fails. The small button beside the theme turns them off, and the choice is kept.
// Playback goes through Web Audio, mixed with whatever else is playing, so a send never pauses another app's music.
const FILES = { send: "send.wav", done: "done.wav", needs: "needs.wav", error: "error.wav" };
const buffers = {};
let on = localStorage.getItem("sounds") !== "off";
let ctx;

function mix() {  // iOS otherwise treats a sound as a takeover of the audio session
  try { if (navigator.audioSession) navigator.audioSession.type = "ambient"; } catch { /* older browsers have no session */ }
}
mix();

async function ready() {
  mix();
  ctx ??= new AudioContext();
  if (ctx.state === "suspended") await ctx.resume();
  await Promise.all(Object.entries(FILES).map(async ([name, file]) => {
    if (buffers[name]) return;
    const data = await fetch(`/static/sounds/${file}`).then(reply => reply.arrayBuffer());
    buffers[name] = await ctx.decodeAudioData(data.slice(0));
  }));
}

export async function play(name) {
  if (!on) return;
  try {
    await ready();
    const source = ctx.createBufferSource();
    source.buffer = buffers[name];
    source.connect(ctx.destination);
    source.start();
  } catch { /* a browser may refuse before the first press on the page: then it stays quiet */ }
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
