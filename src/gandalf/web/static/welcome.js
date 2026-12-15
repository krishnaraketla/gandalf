// An empty chat: a greeting, and things to try that Gandalf can really do here: the saved spells first,
// then the connected apps, then a few that need nothing.
import { el, icon, json } from "./dom.js";

const ALWAYS = [
  ["bell", "Remind me to buy flowers after work"],
  ["memory", "Remember that I finish work at 17:30"],
  ["link", "Which of my apps can you connect to?"],
  ["spark", "What can you do for me?"],
];

export async function welcome(talk, ideas, { name, say }) {
  const hour = new Date().getHours(), part = hour >= 5 && hour < 12 ? "morning" : hour >= 12 && hour < 18 ? "afternoon" : "evening";
  const node = el("div", "welcome");
  node.append(Object.assign(el("img", "portrait"), { src: "/static/gandalf.png", alt: "Gandalf" }), el("h2", "", `Good ${part}${name ? `, ${name}` : ""}.`),
    el("p", "", "Gandalf works in your apps, remembers what matters, and asks before he changes anything."));
  talk.replaceChildren(node);
  ideas.replaceChildren();
  const [spells, threads] = await Promise.all([json("/spells"), json("/threads")]);
  if (!node.isConnected) return;  // the chat has moved on
  const found = [
    ...(spells || []).slice(0, 2).map(spell => ["wand", `/${spell.name}`, spell.words]),
    ...(threads?.apps || []).slice(0, 2).map(app => ["link", `What can you do with my ${app.name}?`]),
    ...ALWAYS,
  ].slice(0, 4);
  ideas.replaceChildren(...found.map(([iconName, text, about]) => {
    const idea = Object.assign(el("button", "idea"), { type: "button", onclick: () => say(text) });
    idea.append(icon(iconName), el("span", "", text), el("small", "", about));
    return idea;
  }));
}
