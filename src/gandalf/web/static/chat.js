// The chat on screen: a kept chat shown again, then what happens live. Each message of the user's opens
// an exchange: their words, Gandalf's turn (what he does on the way), any card that needs them, his answer.
import { $, button, clock, copier, dismiss, el, icon, json, moved } from "./dom.js";
import { approval, choice, handover, keyhole } from "./cards.js";
import { desk } from "./signin.js";
import { found, gallery } from "./made.js";
import { markdown } from "./markdown.js";
import { reveal } from "./reveal.js";
import { scroller } from "./scroll.js";
import { turn } from "./turn.js";
import { welcome } from "./welcome.js";
import { widget } from "./widgets.js";

const REACTIONS = ["👍", "❤️", "😂", "😮", "🙏", "🔥", "👎"];  // the same as the server's

// send(message) reaches the server; needs(kind) tells the page which card waits ("" for none); say(text) sends a message;
// live is the live view, which a hand-over card opens.
export function chatView({ send, needs, say, live }) {
  const talk = $("#talk"), view = $("#chat-view"), scroll = scroller($("#transcript"), $("#latest"));
  let exchange = null, work = null, card = null, signIn = null, began = 0, last = "";
  let made = [], shownLater = [];  // what this turn made and showed, set under its answer when it comes

  const put = node => (exchange || talk).appendChild(node);
  const to = event => message => send({ ...message, card: event.card });  // an answer names the card it answers
  const stamp = at => el("time", "", clock(at ? new Date(at) : new Date()));
  const markRead = receipt => receipt && Object.assign(receipt, { className: "receipt", ariaLabel: "Read" });
  const mine = id => talk.querySelector(`.msg.user[data-id="${id}"]`);
  const opened = () => new URLSearchParams(location.search).get("chat");  // the page keeps the open chat's id in its address
  const mark = (thumbs, score) => thumbs?.querySelectorAll("button").forEach(thumb => { thumb.ariaPressed = String(+thumb.dataset.score === score); });

  function working(live) {  // Gandalf's turn in this exchange, begun if it has not been
    if (!work) work = turn({ live, began: began || (live ? Date.now() : 0) }), put(work.node);
    return work;
  }
  function finish(at, stopped, answering) {  // answering: the answer follows, and what the turn made goes under it
    card?.over();
    work?.finish(at, stopped);
    work = card = null;
    if (!answering) after();  // a turn that ended with no answer still shows what it made
  }
  function after(node) {  // what the turn made, then its widgets, under the answer (or where the turn ended)
    const things = [...(made.length ? [gallery(made)] : []), ...shownLater];
    made = [], shownLater = [];
    if (!things.length) return;
    if (node) node.querySelector(".theirs").before(...things);
    else things.forEach(put);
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

  // A reaction of the user's on one of Gandalf's answers: one at a time, and the same one again takes it back.
  function reacting(node, id) {
    const pick = button("smile", "React"), row = el("div", "react-pick");
    row.hidden = true;
    for (const emoji of REACTIONS) {
      const choice = Object.assign(el("button", "", emoji), { type: "button", ariaLabel: `React ${emoji}` });
      choice.onclick = () => {
        const now = node.dataset.reacted === emoji ? "" : emoji;
        send({ react: now, to: id, chat: opened() });
        reacted(node, now);
        row.hidden = true;
      };
      row.append(choice);
    }
    pick.onclick = () => { row.hidden = !row.hidden; };
    dismiss(() => { row.hidden = true; }, target => row.contains(target) || pick.contains(target));
    return [pick, row];
  }
  function reacted(node, emoji) {
    if (!node) return;
    node.dataset.reacted = emoji;
    node.querySelector(".theirs").replaceChildren(...(emoji ? [el("span", "reaction", emoji)] : []));
  }

  function answer(body, event, live, failed) {
    const node = put(el("article", `msg gandalf${failed ? " error" : ""}`)), tools = el("footer", "tools"), again = last;
    if (event.id) node.dataset.id = event.id;
    tools.append(copier(() => event.text, "Copy the answer"), ...(event.trace ? [thumbs(event.trace)] : []),
      ...(event.id ? reacting(node, event.id) : []), stamp(event.at));
    if (failed) tools.prepend(Object.assign(button("retry", "Try again"), { onclick: () => say(again) }));
    node.append(body, el("div", "reactions theirs"), tools);
    after(node);
    if (live && !failed) reveal(body);
  }
  function notice(iconName, title, text, at, live) {  // something told to the user outside a turn's answer
    const node = talk.appendChild(el("div", "msg notice")), body = el("div"), said = found(text);
    body.append(el("b", "", title), markdown(said.text));
    if (said.things.length) body.append(gallery(said.things));
    node.append(icon(iconName), body, stamp(at));
    if (live && scroll.near()) scroll.show(node);
  }

  const shown = {
    user(event, live) {  // a dot until Gandalf takes it in, then a tick; his reactions sit on its corner
      finish();
      exchange = talk.appendChild(el("section", "exchange"));
      began = event.at ? Date.parse(event.at) : Date.now();
      last = event.text;
      const node = put(el("div", "msg user")), meta = el("div", "meta"), said = found(event.text);
      node.dataset.id = event.id;
      meta.append(stamp(event.at), Object.assign(el("span", "receipt unread"), { ariaLabel: "Not read yet" }));
      node.append(...(said.text ? [el("div", "bubble", said.text)] : []), ...(said.things.length ? [gallery(said.things)] : []), el("div", "reactions"), meta);
      if (live) { working(true); scroll.anchor(exchange); }
    },
    read: event => markRead(mine(event.of)?.querySelector(".receipt")),
    react: event => mine(event.of)?.querySelector(".reactions").append(el("span", "reaction", event.emoji)),
    cast: (event, live) => working(live).cast(event),
    result(event, live) {
      const said = found(event.text);
      made.push(...said.things);
      working(live).result({ ...event, text: said.text || event.text });
    },
    shown(event, live) {  // a widget: under the answer when it comes in a turn, at once when it comes from elsewhere
      const node = widget(event, say);
      if (work) shownLater.push(node);
      else { put(node); if (live && scroll.near()) scroll.show(node); }
    },
    reacted: event => reacted(talk.querySelector(`.msg.gandalf[data-id="${event.of}"]`), event.emoji),
    done: (event, live) => notice(event.name.startsWith("Companion") ? "people" : "terminal", event.name, event.text, event.at, live),
    remembered: (event, live) => working(live).note("memory", `Remembered in the ${event.scroll ?? "user"} scroll`, event.text),
    kept: (event, live) => working(live).note("book", event.text),
    grew: (event, live) => working(live).note("spark", "Added to his soul", event.text),
    say(event, live) {
      working(live);
      const said = found(event.text);
      made.push(...said.things);
      if (event.next_steps) {  // more work remains: show the words, keep the turn open
        working(live).note("spark", said.text || event.text);
        return;
      }
      finish(event.at, false, true);
      answer(markdown(said.text), event, live);
    },
    error(event, live) { working(live); finish(event.at, false, true); answer(el("div", "", event.text), event, live, true); },
    stopped(event, live) { working(live); finish(event.at, true); },
    rated: event => mark(talk.querySelector(`.thumbs[data-trace="${event.trace}"]`), event.score),  // a thumb kept from before
    fire: (event, live) => notice("flame", `Signal Fire · ${event.name.replaceAll("_", " ")}`, event.text, event.at, live),  // whenever it burns
    approval: event => asks("approval", "Waiting for your approval", approval(put, to(event), event.text, answered)),  // cards keep their place in time
    keyhole: event => asks("keyhole", "Waiting at the Keyhole", keyhole(put, send, event, answered)),
    choice: event => asks("choice", "Waiting for your answer", choice(put, to(event), event, answered)),
    handover: event => asks("handover", "The browser is yours", handover(put, event, answered, live)),
    signin: event => asks("signin", "Waiting for you to sign in", signIn.signin(event)),
    signing: event => signIn.signing(event),
    signed: () => signIn.signed(),
  };

  return {
    // running: Gandalf is at work in this chat right now, so its last exchange is shown as live.
    open(events, { name, running }) {
      talk.replaceChildren();
      exchange = work = card = null;
      began = 0;
      made = [], shownLater = [];
      signIn = desk({ put, send, done: answered });
      view.classList.toggle("fresh", !events.length);
      if (!events.length) return welcome(talk, name);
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
        if (fresh) { view.classList.remove("fresh"); talk.replaceChildren(); }
        shown[event.type]?.(event, true);
      };
      return fresh ? moved(draw) : draw();
    },
    answer: text => card?.answer?.(text),  // what is typed in the message box answers a waiting question
    drop: () => finish(undefined, true),   // the connection went: a closed chat approves nothing
  };
}
