// What Gandalf made: a rune's result names each file as [file: path] and each space as [space: name]. Here those
// marks are taken out of the words and shown instead: a picture, a player, a space to try, or a file to open.
import { el, icon } from "./dom.js";

const MARK = /\[(file|space): ([^\]\n]+)\]/g;
const KINDS = { picture: /\.(png|jpe?g|webp|gif)$/i, film: /\.(mp4|webm|mov)$/i, sound: /\.(mp3|wav|m4a|ogg|opus)$/i };
const address = path => `/workspace/${path.split("/").map(encodeURIComponent).join("/")}`;

// The words without their marks, and what the marks named.
export function found(text = "") {
  const things = [...String(text).matchAll(MARK)].map(([, kind, name]) => ({ kind, name: name.trim() }));
  return { text: String(text).replace(MARK, "").replace(/[ \t]+\n/g, "\n").trim(), things };
}

function link(label, href, iconName, download) {
  const node = Object.assign(el("a", "chip"), { href, target: "_blank", rel: "noopener noreferrer", ariaLabel: label });
  if (download) node.download = "";
  node.append(icon(iconName), el("span", "", label));
  return node;
}

function one({ kind, name }) {
  if (kind === "space") {
    const node = el("figure", "made space"), href = `/spaces/${encodeURIComponent(name)}/`;
    const frame = Object.assign(el("iframe"), { src: href, title: `The space ${name}`, loading: "lazy", referrerPolicy: "no-referrer" });
    frame.setAttribute("sandbox", "allow-scripts allow-forms allow-modals allow-popups");
    const bar = el("figcaption");
    bar.append(icon("app"), el("span", "", name.replaceAll("_", " ")), link("Open", href, "open"));
    node.append(bar, frame);
    return node;
  }
  const href = address(name), file = name.split("/").pop();
  const shape = Object.keys(KINDS).find(kind => KINDS[kind].test(name));
  const node = el("figure", `made ${shape || "file"}`);
  if (shape === "picture") node.append(Object.assign(el("img"), { src: href, alt: file, loading: "lazy" }));
  if (shape === "film") node.append(Object.assign(el("video"), { src: href, controls: true, preload: "metadata" }));
  if (shape === "sound") node.append(Object.assign(el("audio"), { src: href, controls: true, preload: "metadata" }));
  const bar = el("figcaption");
  bar.append(icon(shape || "file"), el("span", "", name.replace("uploads/", "")), link("Open", href, "open"), link("Download", `${href}?download`, "download", true));
  node.append(bar);
  return node;
}

// Each thing once, in the order it was made.
export function gallery(things) {
  const seen = new Set(), node = el("div", "gallery");
  for (const thing of things) {
    const key = `${thing.kind}:${thing.name}`;
    if (!seen.has(key)) seen.add(key), node.append(one(thing));
  }
  return node;
}
