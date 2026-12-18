// Gandalf's avatar, drawn instead of photographed. avatar(style, state, size) is one small element; its data-state
// picks the animation, and the states are the six the page already has for him. Each style's motion is in styles/.
import orbFire from "./orbs/orb-fire/draw.js";

export const STATES = { idle: "Idle", thinking: "Thinking", working: "Working", casting: "Casting", forging: "Forging", signal: "Signal fire" };
export const STYLES = [
  { id: "ball", name: "Magic ball", says: "A crystal ball in one line weight, with a star living inside it." },
  { id: "light", name: "Staff light", says: "A glowing ball of warm light, like the tip of his staff." },
  { id: "stone", name: "Seeing-stone", says: "Dark glass with light moving inside it." },
  { id: "spell", name: "Spell circle", says: "A spell that is always turning: a ring, runes and a star." },
  { id: "wave", name: "Voice", says: "Five bars that breathe, think and speak." },
  { id: "ring", name: "Ring of light", says: "One band of gold, turning in space." },
  { id: "star", name: "Star", says: "The star in the app's own icon, grown into a character." },
  { id: "hat", name: "The hat", says: "Gandalf himself in a few lines: a hat, a beard and two eyes." },
];

// The Seeing-stone made real: a ball of clear glass with real fire inside, drawn by Nano Banana 3 and set moving.
// An orb draws all of its states itself: its pictures are in orbs/ID/, its motion in styles/ID.css.
export const ORBS = [orbFire];

// Eight runes, each a few straight strokes, in a box ten high around 0,0.
const RUNES = ["M0-5V5M0-5L4-1", "M-3-5L3 5M3-5L-3 5", "M0-5V5M-3.5-1.5L0-5L3.5-1.5", "M0-5L3.5 0L0 5L-3.5 0Z",
  "M-2.5-5V5M-2.5-5L3-1.5L-2.5 2", "M0 5V-1M-3.5-5L0-1L3.5-5", "M-3-5L3-1.5L-3 1.5L3 5", "M-3-5V5M3-5V5M-3-2L3 2"];
const round = number => Math.round(number * 100) / 100;
const runes = (cls, x, y, radius, size = 1) => `<g class="${cls}" style="transform-origin:${x}px ${y}px">${RUNES.map((d, i) =>
  `<path pathLength="1" style="--i:${i}" transform="rotate(${i * 45} ${x} ${y}) translate(${x} ${y - radius}) scale(${size})" d="${d}"/>`).join("")}</g>`;

// A four-pointed star around x,y with arms of the given length.
function star(x, y, arm, cls) {
  const pinch = arm * 0.17, to = (dx, dy) => `${round(x + dx)} ${round(y + dy)}`;
  return `<path class="${cls}" d="M${to(0, -arm)}Q${to(pinch, -pinch)} ${to(arm, 0)}Q${to(pinch, pinch)} ${to(0, arm)}Q${to(-pinch, pinch)} ${to(-arm, 0)}Q${to(-pinch, -pinch)} ${to(0, -arm)}Z"/>`;
}

// What every style shares, over its own drawing: a burst and rays for a spell cast, a ring of runes for a spell
// saved, a flame and embers for a fire lit. Each is placed in the 100-wide box: x, y, then its radius or its size.
function effects({ burst: [bx, by, br] = [50, 50, 30], runes: [rx, ry, rr, rs] = [50, 50, 43, 1], flame: [fx, fy, fs] = [50, 62, 1] }) {
  const rays = Array.from({ length: 8 }, (_, i) => {
    const turn = (i + 0.5) * Math.PI / 4, point = far => `${round(bx + far * Math.sin(turn))} ${round(by - far * Math.cos(turn))}`;
    return `<path pathLength="1" d="M${point(br * 0.7)}L${point(br * 1.3)}"/>`;
  }).join("");
  return `<svg class="fx" viewBox="0 0 100 100" aria-hidden="true">
    <circle class="burst" cx="${bx}" cy="${by}" r="${br}"/><g class="rays">${rays}</g>${runes("runes", rx, ry, rr, rs)}
    <g transform="translate(${fx} ${fy}) scale(${fs})">
      <g class="flame"><path class="lick" d="M0 0C-11 0-13-9-8-16C-6-11-3-11-3-15C-3-22 0-27 4-32C3-25 12-19 12-9C12-3 7 0 0 0Z"/><path class="heart" d="M0-2C-5-2-6-6-3-10C-1-7 1-8 2-13C4-9 6-7 6-5C6-3 3-2 0-2Z"/></g>
      <circle class="ember" style="--i:0" cx="-6" cy="-30" r="1.3"/><circle class="ember" style="--i:1" cx="3" cy="-37" r="1.1"/><circle class="ember" style="--i:2" cx="9" cy="-28" r="1.3"/>
    </g>
  </svg>`;
}

const DRAWN = {
  ball: () => `<svg viewBox="0 0 100 100" aria-hidden="true"><g class="body">
      <path class="stand" d="M32.5 65.6L28.2 83.2Q27.5 86.5 31 86.5H69Q72.5 86.5 71.8 83.2L67.5 65.6"/>
      <circle class="glass" cx="50" cy="41" r="30"/><path class="shine" d="M29.3 33.5A22 22 0 0 1 40.7 21.1"/>
      <path class="mist" pathLength="1" d="M35 45C38 33 53 29 61 37C67 44 60 54 51 51C45 49 46 41 53 42"/>
      <circle class="sweep" cx="50" cy="41" r="30" pathLength="1"/><g class="orbit">${star(50, 41, 10, "spark lit")}</g>
    </g></svg>${effects({ burst: [50, 41, 30], runes: [50, 41, 19.5, 0.62], flame: [50, 58, 0.95] })}`,
  light: () => `<i class="halo"></i><i class="wave"></i><i class="wave two"></i><b class="orb"></b>
    <span class="motes"><i style="--i:0"></i><i style="--i:1"></i><i style="--i:2"></i></span>${effects({ burst: [50, 50, 24], runes: [50, 50, 38, 0.9], flame: [50, 50, 1] })}`,
  stone: () => `<i class="shadow"></i><b class="globe"><i class="mist a"></i><i class="mist b"></i><i class="mist c"></i><i class="core"></i><i class="flash"></i></b>
    <i class="rim"></i><i class="spec"></i>${effects({ burst: [50, 47, 38], runes: [50, 47, 25, 0.8], flame: [50, 66, 1.15] })}`,
  spell: () => `<svg viewBox="0 0 100 100" aria-hidden="true"><g class="all">
      <circle class="outer" cx="50" cy="50" r="42"/><circle class="sweep" cx="50" cy="50" r="42" pathLength="1"/>
      ${runes("marks", 50, 50, 32, 0.74)}<circle class="mid" cx="50" cy="50" r="22"/>
      <path class="knot" d="M50 28L72 50L50 72L28 50Z"/>${star(50, 50, 9, "core lit")}
    </g></svg>${effects({ burst: [50, 50, 42], flame: [50, 62, 0.9] })}`,
  wave: () => `<span class="bars">${[0, 1, 2, 3, 4].map(i => `<i style="--i:${i};--d:${Math.abs(i - 2)}"></i>`).join("")}</span>${effects({ burst: [50, 50, 34], runes: [50, 50, 44, 0.9], flame: [50, 40, 0.8] })}`,
  ring: () => `<span class="tilt"><i class="band"></i></span>${effects({ burst: [50, 50, 38], flame: [50, 65, 1.15] })}`,
  star: () => `<svg viewBox="0 0 100 100" aria-hidden="true"><g class="turn">${star(50, 50, 36, "big ink")}</g><g class="orbit">${star(79, 23, 7, "little lit")}</g></svg>
    ${effects({ burst: [50, 50, 30], runes: [50, 50, 44, 0.9], flame: [50, 76, 1.75] })}`,
  hat: () => `<svg viewBox="0 0 100 100" aria-hidden="true"><g class="head">
      <path class="cone" d="M30 60C36 46 41 30 47 19C50 13 56 10 61 12C57 14 55 18 56 23C60 36 66 48 70 60"/>
      <path class="brim" d="M12 61C28 68 72 68 88 61"/><path class="beard" d="M33 70C33 82 41 90 50 97C59 90 67 82 67 70"/>
      <g class="eyes"><circle class="ink" cx="43.5" cy="75.5" r="2.4"/><circle class="ink" cx="56.5" cy="75.5" r="2.4"/></g>
    </g><g class="orbit">${star(80, 30, 7.5, "spark lit")}</g></svg>${effects({ burst: [80, 30, 13], runes: [50, 50, 45, 0.8], flame: [80, 39, 0.7] })}`,
};

for (const { id, draw } of ORBS) DRAWN[id] = draw;

// size in pixels; left out, the avatar takes the font size of where it stands. Under 48 it is drawn with fewer, heavier lines.
export function avatar(style, state = "idle", size) {
  const node = Object.assign(document.createElement("span"), { className: `av${size < 48 ? " small" : ""}`, innerHTML: DRAWN[style]() });
  Object.assign(node.dataset, { style, state });
  if (size) node.style.fontSize = `${size}px`;
  return node;
}
