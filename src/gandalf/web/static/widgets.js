// Widgets Gandalf shows in the chat beside his answer: a card, a map, and reply buttons. Their words are only
// ever set as text or through the page's own Markdown, and their links open in a new tab, sending nothing of Gandalf's.
import { el, icon } from "./dom.js";
import { markdown } from "./markdown.js";

const outward = (label, href, iconName = "open") => {
  const node = Object.assign(el("a", "chip"), { href, target: "_blank", rel: "noopener noreferrer" });
  node.append(icon(iconName), el("span", "", label));
  return node;
};

function card({ title, text, picture, url }) {
  const node = el("article", "widget widget-card");
  if (picture) node.append(Object.assign(el("img"), { src: `/workspace/${picture.split("/").map(encodeURIComponent).join("/")}`, alt: "", loading: "lazy" }));
  const body = node.appendChild(el("div", "widget-body"));
  body.append(el("h3", "", title || ""), markdown(text || ""));
  if (url) body.append(outward(new URL(url).hostname.replace(/^www\./, ""), url));
  return node;
}

function map({ title, place, lat, lon }) {
  const node = el("article", "widget widget-map"), near = 0.008;
  const box = [lon - near, lat - near / 1.6, lon + near, lat + near / 1.6].map(n => n.toFixed(5)).join(",");
  const frame = Object.assign(el("iframe"), {
    src: `https://www.openstreetmap.org/export/embed.html?bbox=${box}&layer=mapnik&marker=${lat},${lon}`,
    title: `A map of ${place}`, loading: "lazy", referrerPolicy: "no-referrer",
  });
  frame.setAttribute("sandbox", "allow-scripts allow-same-origin");
  const body = el("div", "widget-body"), links = el("div", "chips");
  links.append(outward("OpenStreetMap", `https://www.openstreetmap.org/?mlat=${lat}&mlon=${lon}#map=17/${lat}/${lon}`, "pin"),
    outward("Apple Maps", `https://maps.apple.com/?ll=${lat},${lon}&q=${encodeURIComponent(title || place)}`),
    outward("Google Maps", `https://www.google.com/maps/search/?api=1&query=${lat},${lon}`));
  body.append(el("h3", "", title || place), ...(title && title !== place ? [el("p", "widget-note", place)] : []), links);
  node.append(frame, body);
  return node;
}

// Tapping one sends its words; once one is tapped, or the user has said something else, they rest.
function options({ title, options }, say) {
  const node = el("div", "widget widget-options");
  if (title) node.append(el("p", "widget-note", title));
  const row = node.appendChild(el("div", "chips"));
  for (const option of options || []) {
    const tap = Object.assign(el("button", "chip", option), { type: "button" });
    tap.onclick = () => {
      if (node.dataset.done || say(option) === false) return;
      node.dataset.done = "1";
      tap.ariaPressed = "true";
    };
    row.append(tap);
  }
  return node;
}

export function widget(event, say) {
  return { card, map, options }[event.kind]?.(event, say) ?? el("div");
}
