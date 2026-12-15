// Gandalf's replies are Markdown: paragraphs, headings, lists, quotes, tables, code, bold, italic and links.
// Built as DOM nodes, never as HTML, so text from a model or a website cannot run as markup.
import { copier, el } from "./dom.js";

const INLINE = /(`[^`\n]+`|\*\*.+?\*\*|\*[^*\n]+\*|\[[^\]\n]+\]\([^)\s]+\))/;
const SAFE_LINK = /^(https?:\/\/|mailto:)/;
const TABLE_RULE = /^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$/;  // the |---|---| line under a table's header

function inline(text, parent) {
  for (const part of text.split(INLINE)) {
    const link = part.match(/^\[([^\]]+)\]\(([^)\s]+)\)$/);
    if (!part) continue;
    if (/^`.+`$/.test(part)) parent.append(el("code", "", part.slice(1, -1)));
    else if (/^\*\*.+\*\*$/.test(part)) inline(part.slice(2, -2), parent.appendChild(el("strong")));  // bold may hold italics
    else if (/^\*.+\*$/.test(part)) parent.append(el("em", "", part.slice(1, -1)));
    else if (link && SAFE_LINK.test(link[2])) {
      const anchor = parent.appendChild(el("a"));
      inline(link[1], anchor);
      Object.assign(anchor, { href: link[2], target: "_blank", rel: "noopener noreferrer" });
    } else parent.append(part);
  }
}

function cells(line) {
  return line.trim().replace(/^\||\|$/g, "").split("|").map((cell) => cell.trim());
}

// A header row, a rule, then rows: each cell is inline text, so nothing in a table can be markup.
function table(lines, start, root) {
  const wrap = root.appendChild(el("div", "table-wrap"));
  const grid = wrap.appendChild(el("table"));
  const head = grid.appendChild(el("thead")).appendChild(el("tr"));
  for (const cell of cells(lines[start])) inline(cell, head.appendChild(el("th")));
  const body = grid.appendChild(el("tbody"));
  let i = start + 2;
  for (; i < lines.length && lines[i].includes("|") && lines[i].trim(); i++) {
    const row = body.appendChild(el("tr"));
    for (const cell of cells(lines[i])) inline(cell, row.appendChild(el("td")));
  }
  return i - 1;  // the last line the table used
}

export function markdown(source) {
  const root = el("div", "md");
  const lines = source.replace(/\r\n?/g, "\n").split("\n");
  let kind = "", last = null;  // what the last block is, so the next line joins it
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    if (line.startsWith("```")) {
      const code = [], block = root.appendChild(el("figure", "code"));
      while (++i < lines.length && !lines[i].startsWith("```")) code.push(lines[i]);
      block.appendChild(el("figcaption")).append(el("span", "", line.slice(3).trim() || "code"), copier(() => code.join("\n"), "Copy the code"));
      block.appendChild(el("pre")).append(el("code", "", code.join("\n")));
      kind = "";
      continue;
    }
    if (line.includes("|") && i + 1 < lines.length && TABLE_RULE.test(lines[i + 1])) {
      i = table(lines, i, root);
      kind = "";
      continue;
    }
    const heading = line.match(/^(#{1,3})\s+(.*)/);
    const bullet = line.match(/^\s*[-*]\s+(.*)/), numbered = line.match(/^\s*\d+[.)]\s+(.*)/);
    const quote = line.match(/^>\s?(.*)/);
    if (!line.trim()) { kind = ""; continue; }
    if (heading) {
      inline(heading[2], root.appendChild(el(`h${heading[1].length + 2}`)));
      kind = "";
    } else if (bullet || numbered) {
      const tag = bullet ? "ul" : "ol";
      if (kind !== tag) { last = root.appendChild(el(tag)); kind = tag; }
      inline((bullet || numbered)[1], last.appendChild(el("li")));
    } else if (quote) {
      if (kind !== "quote") { last = root.appendChild(el("blockquote")); kind = "quote"; } else last.append(el("br"));
      inline(quote[1], last);
    } else {
      if (kind !== "p") { last = root.appendChild(el("p")); kind = "p"; } else last.append(el("br"));
      inline(line, last);
    }
  }
  return root;
}
