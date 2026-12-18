// The board: every style of avatar in each state and at its two small sizes, and the colours on offer for what is pressed.
import { ACCENTS, wear } from "./accents.js";
import { ORBS, STATES, STYLES, avatar } from "./avatar.js";

const root = document.documentElement, $ = query => document.querySelector(query);
const el = (tag, cls = "", text = "") => Object.assign(document.createElement(tag), { className: cls, textContent: text });
const put = (node, ...kids) => (node.append(...kids), node);
const shown = (kid, label) => put(el("figure"), kid, el("figcaption", "", label));
const press = (group, value) => { for (const button of group.children) button.ariaPressed = String(button.value === value); };

const card = kind => ({ id, name, says }, index) => {
  const tiles = Object.entries(STATES).map(([state, label]) => shown(avatar(id, state), label));
  const sizes = [[40, "Top bar"], [26, "Sidebar"]].map(([size, label]) => shown(avatar(id, "still", size), label));
  const go = Object.assign(el("button", "", "Try it in the app"), { onclick: () => { localStorage.setItem("avatar", id); location.assign("/"); } });
  const head = put(el("header"), put(el("div", "name"), el("small", "", `${kind} ${index + 1}`), el("h2", "", name), el("p", "", says)), put(el("div", "sizes"), ...sizes), go);
  return put(el("section", "style"), head, put(el("div", "tiles"), ...tiles));
};

function theme(next) {
  root.dataset.theme = next;
  localStorage.setItem("theme", next);
  press($(".themes"), next);
}
function accent(id) {
  wear(id);
  localStorage.setItem("accent", id);
  press($(".swatches"), id);
}
function swatch([id, { name, says, fill }]) {
  const button = put(Object.assign(el("button"), { value: id, onclick: () => accent(id) }), el("i"), put(el("span"), el("b", "", name), el("small", "", says)));
  button.style.setProperty("--dot", fill.includes(",") ? `light-dark(${fill})` : fill);
  return button;
}

$("#orbs").append(...ORBS.map(card("Orb")));
$("#styles").append(...STYLES.map(card("Style")));
$(".swatches").append(...Object.entries(ACCENTS).map(swatch));
for (const button of $(".themes").children) button.onclick = () => theme(button.value);
theme(root.dataset.theme);
accent(localStorage.getItem("accent") in ACCENTS ? localStorage.getItem("accent") : "graphite");

// Only what is on screen moves
const watch = new IntersectionObserver(seen => { for (const { target, isIntersecting } of seen) target.classList.toggle("seen", isIntersecting); }, { rootMargin: "120px" });
for (const node of document.querySelectorAll(".style")) watch.observe(node);
