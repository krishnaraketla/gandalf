// The chat on screen: a kept chat shown again, then what happens live. Each message of the user's opens
// an exchange: their words, Gandalf's turn (what he does on the way), any card that needs them, his answer.
import { $, button, clock, copier, el, icon, json, moved } from "./dom.js";
import { approval, choice, keyhole } from "./cards.js";
import { desk } from "./signin.js";
import { markdown } from "./markdown.js";
import { reveal } from "./reveal.js";
import { scroller } from "./scroll.js";
import { turn } from "./turn.js";
import { welcome } from "./welcome.js";

// send(message) reaches the server; needs(kind) tells the page which card waits ("" for none); say(text) sends a message.
export function chatView({ send, needs, say }) {
  const talk = $("#talk"), view = $("#chat-view"), ideas = $("#ideas"), scroll = scroller($("#transcript"), $("#latest"));
  let exchange = null, work = null, card = null, signIn = null, began = 0, last = "";

  const put = node => (exchange || talk).appendChild(node);
  const stamp = at => el("time", "", clock(at ? new Date(at) : new Date()));
  const markRead = receipt => receipt && Object.assign(receipt, { className: "receipt", ariaLabel: "Read" });
  const mine = id => talk.querySelector(`.msg.user[data-id="${id}"]`);
  const opened = () => new URLSearchParams(location.search).get("chat");  // the page keeps the open chat's id in its address
  const mark = (thumbs, score) => thumbs?.querySelectorAll("button").forEach(thumb => { thumb.ariaPressed = String(+thumb.dataset.score === score); });

  function working(live) {  // Gandalf's turn in this exchange, begun if it has not been
    if (!work) work = turn({ live, began: began || (live ? Date.now() : 0) }), put(work.node);
    return work;
  }
  function finish(at, stopped) {
    card?.over();
    work?.finish(at, stopped);
    work = card = null;
  }
  function asks(kind, waitingFor, made) {  // a card is up: the turn waits on the user, and the page says so
    card = made;
    work?.waits(waitingFor);
    needs(kind);
    scroll.show(made.node);
  }
  const answered = () => { card = null; work?.waits(""); needs(""); };

  function thumbs(trace) {  // up or down on an answer; the chosen one clicked again takes it back
    const node = el("span", "thumbs");
    node.dataset.trace = trace;
    for (const [score, label] of [[1, "Good answer"], [-1, "Not a good answer"]]) {
      const thumb = Object.assign(button("thumb", label), { ariaPressed: "false" });
      thumb.dataset.score = score;
      thumb.onclick = async () => {
        const now = thumb.ariaPressed === "true" ? 0 : score;
        if (await json("/feedback", { chat: opened(), trace, score: now })) mark(node, now);
      };
      node.append(thumb);
    }
    return node;
  }

  function answer(body, event, live, failed) {
    const node = put(el("article", `msg gandalf${failed ? " error" : ""}`)), tools = el("footer", "tools"), again = last;
    tools.append(copier(() => event.text, "Copy the answer"), ...(event.trace ? [thumbs(event.trace)] : []), stamp(event.at));
    if (failed) tools.prepend(Object.assign(button("retry", "Try again"), { onclick: () => say(again) }));
    node.append(body, tools);
    if (live && !failed) reveal(body);
  }

  const shown = {
    user(event, live) {  // a dot until Gandalf takes it in, then a tick; his reactions sit on its corner
      finish();
      exchange = talk.appendChild(el("section", "exchange"));
      began = event.at ? Date.parse(event.at) : Date.now();
      last = event.text;
      const node = put(el("div", "msg user")), meta = el("div", "meta");
      node.dataset.id = event.id;
      meta.append(stamp(event.at), Object.assign(el("span", "receipt unread"), { ariaLabel: "Not read yet" }));
      node.append(el("div", "bubble", event.text), el("div", "reactions"), meta);
      if (live) { working(true); scroll.anchor(exchange); }
    },
    read: event => markRead(mine(event.of)?.querySelector(".receipt")),
    react: event => mine(event.of)?.querySelector(".reactions").append(el("span", "reaction", event.emoji)),
    cast: (event, live) => working(live).cast(event),
    result: (event, live) => working(live).result(event),
    remembered: (event, live) => working(live).note("memory", `Remembered in the ${event.scroll ?? "user"} scroll`, event.text),
    kept: (event, live) => working(live).note("book", event.text),
    grew: (event, live) => working(live).note("spark", "Added to his soul", event.text),
    say(event, live) { working(live); finish(event.at); answer(markdown(event.text), event, live); },
    error(event, live) { working(live); finish(event.at); answer(el("div", "", event.text), event, live, true); },
    stopped(event, live) { working(live); finish(event.at, true); },
    rated: event => mark(talk.querySelector(`.thumbs[data-trace="${event.trace}"]`), event.score),  // a thumb kept from before
    fire(event, live) {  // a Signal Fire reports into the chat it was lit from, whenever it burns
      const node = talk.appendChild(el("div", "msg notice")), body = el("div");
      body.append(el("b", "", `Signal Fire · ${event.name.replaceAll("_", " ")}`), el("span", "", event.text));
      node.append(icon("flame"), body, stamp(event.at));
      if (live && scroll.near()) scroll.show(node);
    },
    approval: event => asks("approval", "Waiting for your approval", approval(put, send, event.text, answered)),  // cards keep their place in time
    keyhole: event => asks("keyhole", "Waiting at the Keyhole", keyhole(put, send, event, answered)),
    choice: event => asks("choice", "Waiting for your answer", choice(put, send, event, answered)),
    signin: event => asks("signin", "Waiting for you to sign in", signIn.signin(event)),
    signing: event => signIn.signing(event),
    signed: () => signIn.signed(),
  };

  return {
    // running: Gandalf is at work in this chat right now, so its last exchange is shown as live.
    open(events, { name, running }) {
      talk.replaceChildren();
      ideas.replaceChildren();
      exchange = work = card = null;
      began = 0;
      signIn = desk({ put, send, done: answered });
      view.classList.toggle("fresh", !events.length);
      if (!events.length) return welcome(talk, ideas, { name, say });
      const from = running ? events.findLastIndex(event => event.type === "user") : events.length;
      events.forEach((event, at) => shown[event.type]?.(event, at >= from));
      // A message with something after it was read, even in a chat kept before receipts existed.
      for (const node of talk.querySelectorAll(".msg.user")) if (node.nextElementSibling) markRead(node.querySelector(".receipt"));
      if (!running) finish();
      scroll.end();
    },
    show(event) {  // kept once the page shows it, so what comes next finds it there
      const fresh = view.classList.contains("fresh");
      if (!event.type.startsWith("sign")) signIn.over();
      const draw = () => {
        if (fresh) { view.classList.remove("fresh"); talk.replaceChildren(); ideas.replaceChildren(); }
        shown[event.type]?.(event, true);
      };
      return fresh ? moved(draw) : draw();
    },
    answer: text => card?.answer?.(text),  // what is typed in the message box answers a waiting question
    drop: () => finish(undefined, true),   // the connection went: a closed chat approves nothing
  };
}
