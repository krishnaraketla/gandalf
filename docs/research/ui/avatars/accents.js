// The colours on offer for what can be pressed. Each has a fill, an ink for words and links, and what is written on
// the fill, as a light and dark pair. wear(id) puts one on the page, over the app's own tokens.
export const ACCENTS = {
  graphite: { name: "Graphite", says: "today's: ink, and nothing else", fill: "#1d1d1f, #f5f5f7", ink: "#1d1d1f, #f5f5f7", on: "#fff, #1d1d1f" },
  blue: { name: "Blue", says: "the app's first colour", fill: "#0071e3, #0a84ff", ink: "#0066cc, #4aa3ff", on: "#fff, #fff" },
  mithril: { name: "Mithril", says: "a cool silver-blue", fill: "#4d627e, #a3b8d6", ink: "#42566f, #b3c6e0", on: "#fff, #10161f" },
  indigo: { name: "Indigo", says: "twilight", fill: "#5856d6, #6e6cf0", ink: "#4b49c7, #9a98ff", on: "#fff, #fff" },
  forest: { name: "Forest", says: "a deep green", fill: "#1f6f50", ink: "#1a6447, #5cc79b", on: "#fff, #fff" },
  gold: { name: "Gold", says: "the light of his staff", fill: "#a8700d, #e9b44c", ink: "#8a5a05, #f0c264", on: "#fff, #1c1403" },
};

export function wear(id) {
  const root = document.documentElement, { fill, ink, on } = ACCENTS[id] ?? ACCENTS.graphite;
  for (const [name, pair] of [["--accent", fill], ["--accent-ink", ink], ["--on-accent", on]]) root.style.setProperty(name, pair.includes(",") ? `light-dark(${pair})` : pair);
  root.dataset.accent = ACCENTS[id] ? id : "graphite";
}
