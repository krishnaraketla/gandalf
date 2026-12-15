// An answer arrives whole, so it is shown as if written: each word fades in after the one before.
// The layout is final from the first frame; code, tables and pictures come in as one piece.
const WHOLE = "figure, table, img, hr";

export function reveal(root, budget = 1400, slowest = 22) {
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT, {
    acceptNode(node) {
      if (node.nodeType === 1) return node.matches(WHOLE) ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_SKIP;
      if (node.parentElement.closest(WHOLE)) return NodeFilter.FILTER_REJECT;
      return node.nodeValue.trim() ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_SKIP;
    },
  });
  const found = [];
  while (walker.nextNode()) found.push(walker.currentNode);
  let count = 0;
  const mark = node => { node.classList.add("w"); node.style.setProperty("--i", count++); return node; };
  for (const node of found) {
    if (node.nodeType === 1) { mark(node); continue; }
    node.replaceWith(...node.nodeValue.split(/(\s+)/).map(part => (part.trim() ? mark(Object.assign(document.createElement("span"), { textContent: part })) : part)));
  }
  const step = Math.min(slowest, budget / Math.max(count, 1));
  root.style.setProperty("--step", `${step}ms`);
  root.classList.add("reveal");
  setTimeout(() => {  // then the words are plain text again, so selecting and copying are as they were
    root.classList.remove("reveal");
    for (const node of root.querySelectorAll(".w")) {
      if (node.matches("span.w")) node.replaceWith(node.textContent);
      else { node.classList.remove("w"); node.style.removeProperty("--i"); }
    }
    root.normalize();
  }, count * step + 300);
}
