// The chat on screen: a kept chat shown again, then what happens live. What Gandalf did on the way
// to an answer is gathered into one quiet group per turn; cards that need the user stand out.
import { $, el, icon } from "./dom.js";
import { approval, card, choice, keyhole } from "./cards.js";
import { desk } from "./signin.js";
import { markdown } from "./markdown.js";

const IDEAS = [
  ["bell", "Remind me to buy flowers after work"],
  ["memory", "Remember that I finish work at 17:30"],
  ["link", "Which of my apps can you connect to?"],
  ["spark", "What can you do for me?"],
];

export function chatView({ send, say }) {
  const talk = $("#talk"), transcript = $("#transcript"), words = $("#words"), form = $("#say");
  let steps = null, signIn = null;

  const put = node => { talk.append(node); transcript.scrollTop = transcript.scrollHeight; return node; };

  function gandalf(body, cls = "") {
    const node = el("div", `msg gandalf ${cls}`);
    node.append(Object.assign(el("img"), { src: "/static/mark.svg", alt: "" }), body);
    return put(node);
  }

  // One group per turn: live while Gandalf works, then folded into "3 steps".
  function group(live) {
    if (steps) return steps;
    steps = put(el("details", `steps${live ? " working" : ""}`));
    const summary = steps.appendChild(el("summary"));
    summary.append(icon("spark"), el("span", "what", "Thinking"));
    steps.appendChild(el("ol"));
    return steps;
  }
  function step(iconName, live, ...parts) {
    const item = el("li", "step");
    const body = el("div");
    body.append(...parts);
    item.append(icon(iconName), body);
    group(live).querySelector("ol").append(item);
    if (live) steps.querySelector(".what").textContent = `Working · ${parts[0].textContent}`;
    return item;
  }
  function close() {
    if (!steps) return;
    const done = steps.querySelectorAll(".step").length;
    if (done) {
      steps.classList.remove("working");
      steps.querySelector(".what").textContent = `${done} step${done === 1 ? "" : "s"}`;
    } else steps.remove();
    steps = null;
  }

  const markRead = receipt => Object.assign(receipt, { className: "receipt", textContent: "", ariaLabel: "Read" });

  const shown = {
    user: event => {  // red until Gandalf reads it, then a quiet tick; his reactions sit under it
      close();
      const node = put(el("div", "msg user"));
      node.dataset.id = event.id;
      const receipt = Object.assign(el("span", "receipt unread"), { ariaLabel: "Not read yet" });  // a dot until Gandalf takes it in, then a tick
      node.append(el("div", "text", event.text), receipt, el("div", "reactions"));
    },
    read: event => {
      const receipt = talk.querySelector(`.msg.user[data-id="${event.of}"] .receipt`);
      if (receipt) markRead(receipt);
    },
    react: event => {
      const reactions = talk.querySelector(`.msg.user[data-id="${event.of}"] .reactions`);
      if (reactions) reactions.append(el("span", "reaction", event.emoji));
    },
    cast: (event, live) => {
      const args = Object.entries(event.inputs || {}).map(([key, value]) => `${key}=${typeof value === "string" ? value : JSON.stringify(value)}`).join("  ");
      step("rune", live, el("code", "", event.rune), el("div", "args", args));
    },
    result: (event, live) => {
      const last = steps?.querySelector(".step:last-child") || step("rune", live, el("code", "", "result"));
      if (!event.ok) last.classList.add("failed");
      last.lastChild.append(el("pre", "", event.text));
      const kept = event.text.match(/shots\/(\d{8}-\d{6}-\d{6}\.jpg)/);  // a screenshot the browser kept: show it under its step
      if (kept) last.lastChild.append(Object.assign(el("img", "shot"), { src: `/shots/${kept[1]}`, alt: "A screenshot Gandalf's browser took" }));
    },
    remembered: (event, live) => step("memory", live, el("span", "", `Remembered in the ${event.scroll ?? "user"} scroll`), el("div", "args", event.text)),
    kept: (event, live) => step("book", live, el("span", "", event.text)),
    grew: (event, live) => step("spark", live, el("span", "", "Added to his soul"), el("div", "args", event.text)),
    say: event => { close(); gandalf(markdown(event.text)); },
    error: event => { close(); gandalf(el("div", "", event.text), "error"); },
    fire: event => {
      close();
      const node = put(el("div", "msg notice"));
      const body = el("div");
      body.append(el("b", "", `Signal Fire · ${event.name}`), el("span", "", event.text));
      node.append(icon("flame"), body);
    },
    approval: event => { close(); approval(put, send, event.text); },  // cards keep their place in time
    keyhole: event => { close(); keyhole(put, send, event); },
    choice: event => { close(); choice(put, send, event); },
    signin: event => { close(); signIn.signin(event); },
    signing: event => signIn.signing(event),
    signed: event => signIn.signed(event),
  };

  function welcome() {
    const node = put(el("div", "welcome"));
    node.append(Object.assign(el("img"), { src: "/static/mark.svg", alt: "" }), el("h2", "", "What shall we do?"),
      el("p", "", "Gandalf works in your apps, remembers what matters, and asks before he changes anything."));
    const ideas = node.appendChild(el("div", "ideas"));
    for (const [name, text] of IDEAS) {
      const button = ideas.appendChild(el("button"));
      button.type = "button";
      button.append(icon(name), el("span", "", text));
      button.onclick = () => { words.value = text; form.requestSubmit(); };
    }
  }

  // The composer: Enter sends, Shift+Enter is a new line, and it grows with what is typed.
  const grow = () => { words.style.height = "auto"; words.style.height = `${words.scrollHeight}px`; };
  words.addEventListener("input", grow);
  words.addEventListener("keydown", key => {
    if (key.key === "Enter" && !key.shiftKey && !key.isComposing) { key.preventDefault(); form.requestSubmit(); }
  });
  form.onsubmit = submit => {
    submit.preventDefault();
    if (words.value.trim() && say(words.value.trim())) { words.value = ""; grow(); }
  };

  return {
    open(events) {
      talk.replaceChildren();
      steps = null;
      signIn = desk({ el, socket: { send: data => send(JSON.parse(data)) },
        add: (_, text) => { const node = card(put, "Sign in", "link"); node.append(el("div", "ask", text)); return node; } });
      if (!events.length) return welcome();
      for (const event of events) shown[event.type]?.(event, false);
      // A message with something after it was read, even in a chat kept before receipts existed.
      for (const node of talk.querySelectorAll(".msg.user")) if (node.nextElementSibling) markRead(node.querySelector(".receipt"));
      close();
    },
    show(event) {
      if (!event.type.startsWith("sign")) signIn.over();
      talk.querySelector(".welcome")?.remove();
      shown[event.type]?.(event, true);
      if (event.type === "user") group(true);  // "Thinking" until the first step or the answer
    },
    focus: () => words.focus(),
    say: text => { words.value = text; form.requestSubmit(); },
    draft: text => { words.value = text; grow(); words.focus(); },  // put a message in the box, for the person to send
  };
}
