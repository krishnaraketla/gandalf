from .. import Kit, rune
from . import LISTED, page

LINKS = """() => {
  const seen = new Set();
  return [...document.querySelectorAll('a[href]')]
    .map(a => [(a.innerText || a.getAttribute('aria-label') || a.title || '').trim().replace(/\\s+/g, ' ').slice(0, 100), a.href])
    .filter(([words, href]) => /^https?:/.test(href) && !seen.has(words + href) && seen.add(words + href));
}"""


@rune("read")
async def links(kit: Kit) -> str:
    """List the links on the open page, with where each goes, to open one by its address."""
    at = await page(kit)
    found = await at.evaluate(LINKS)
    lines = [f"{words or '(no words)'}  {href}" for words, href in found[:LISTED]]
    more = f"\n...and {len(found) - LISTED} more" if len(found) > LISTED else ""
    return (f"{len(found)} links on {at.url}:\n" + "\n".join(lines) + more) if found else f"There are no links on {at.url}."
