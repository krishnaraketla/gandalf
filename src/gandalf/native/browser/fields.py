from playwright.async_api import Error

from .. import Kit, rune
from . import LISTED, page, site

# What is typed in a field is never read back: only whether it is filled. Lists and boxes say what is chosen.
FIELDS = """() => {
  const own = label => {  // a label's words without those of the controls inside it, such as a list's options
    const copy = label.cloneNode(true);
    copy.querySelectorAll('select, input, textarea, button').forEach(n => n.remove());
    return copy.textContent;
  };
  const words = n => (n.getAttribute('aria-label') || (n.labels && n.labels[0] && own(n.labels[0]).trim()) || n.placeholder
    || (/^(button|submit|reset)$/.test(n.type) && n.value) || n.innerText || n.title || n.name || n.id || '').trim().replace(/\\s+/g, ' ').slice(0, 80);
  const shown = n => n.getClientRects().length && getComputedStyle(n).visibility !== 'hidden';
  return [...document.querySelectorAll('input, select, textarea, button, [role=button], [role=checkbox], [role=radio], [role=switch], [role=combobox], [role=textbox], [contenteditable=true]')]
    .filter(n => n.type !== 'hidden' && shown(n))
    .map(n => {
      const tag = n.tagName.toLowerCase(), type = (n.getAttribute('type') || '').toLowerCase();
      const kind = tag === 'input' ? (type || 'text') : (n.getAttribute('role') || tag);
      let state = '';
      if (tag === 'select') state = [...n.options].map(o => (o.selected ? '[chosen] ' : '') + o.label.trim()).slice(0, 30).join(' | ');
      else if (type === 'checkbox' || type === 'radio') state = n.checked ? 'ticked' : 'not ticked';
      else if (n.hasAttribute('aria-checked')) state = n.getAttribute('aria-checked') === 'true' ? 'ticked' : 'not ticked';
      else if (tag === 'textarea' || (tag === 'input' && !/^(button|submit|reset|image|file|range|color)$/.test(type))) state = n.value ? 'filled' : 'empty';
      else if (type === 'file') state = n.files.length ? `${n.files.length} file(s) chosen` : 'no file chosen';
      else if (n.isContentEditable) state = n.innerText.trim() ? 'filled' : 'empty';
      return [kind, words(n), state, n.disabled ? 'disabled' : ''];
    });
}"""


@rune("read")
async def fields(kit: Kit) -> str:
    """List the open page's form fields, lists, boxes and buttons: each one's kind, its label, and whether it is filled or
    what is chosen. Use the labels as targets for browser.type, select, tick, fill and click."""
    at, found = await page(kit), []
    for frame in at.frames:
        if frame.is_detached():
            continue
        try:
            controls = await frame.evaluate(FIELDS)
        except Error:  # a frame still loading, or gone
            continue
        inside = "" if frame == at.main_frame else f"  (in a frame from {site(frame.url)})"
        found += [(*control, inside) for control in controls]
    lines = [f"{kind}  {words or '(no label)'}" + (f"  [{state}]" if state else "") + (f"  ({off})" if off else "") + inside
             for kind, words, state, off, inside in found[:LISTED]]
    more = f"\n...and {len(found) - LISTED} more" if len(found) > LISTED else ""
    return (f"{len(found)} controls on {at.url}:\n" + "\n".join(lines) + more) if found else f"There are no form controls on {at.url}."
