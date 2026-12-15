// Observe the whole page. Runs in the page; the result becomes a Sighting.
// The outline is the page as an indented list of `tag#id.class[attr="value"] "text"` lines.
// Anonymous div and span wrappers are flattened and long runs of look-alike siblings are
// collapsed, so a model can read the structure cheaply.
describe => {
  const CONTROLS = 'a[href], button, input:not([type=hidden]), select, textarea, [role=button], [role=link]';
  const SKIP = new Set(['SCRIPT', 'STYLE', 'SVG', 'NOSCRIPT', 'TEMPLATE', 'IFRAME']);
  const ATTRS = ['data-testid', 'role', 'name', 'type', 'href', 'aria-label', 'placeholder', 'method', 'action'];
  const MANY = 5;      // more look-alike siblings than this are collapsed to the first two
  const LIMIT = 400;   // lines

  const hidden = el => SKIP.has(el.tagName.toUpperCase()) || (el.tagName !== 'OPTION' && !el.checkVisibility());
  const label = el => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '')
    + [...el.classList].slice(0, 3).map(c => '.' + c).join('')
    + ATTRS.filter(a => el.hasAttribute(a)).map(a => `[${a}="${el.getAttribute(a).slice(0, 60)}"]`).join('');
  const ownText = el => [...el.childNodes].filter(n => n.nodeType === Node.TEXT_NODE)
    .map(n => n.textContent.trim()).join(' ').trim().slice(0, 80);
  const shape = el => label(el).replace(/\[href="[^"]*"\]/, '').replace(/\d+/g, '');

  const lines = [];
  const walk = (el, depth) => {
    const text = ownText(el);
    const worthy = text || el.id || el.classList.length || ATTRS.some(a => el.hasAttribute(a))
      || !/^(DIV|SPAN)$/.test(el.tagName);
    if (worthy) lines.push('  '.repeat(depth) + label(el) + (text ? ` "${text}"` : ''));
    const inner = depth + (worthy ? 1 : 0), children = [...el.children].filter(child => !hidden(child));
    const total = {}, shown = {};
    for (const child of children) total[shape(child)] = (total[shape(child)] || 0) + 1;
    for (const child of children) {
      const key = shape(child), nth = shown[key] = (shown[key] || 0) + 1;
      if (total[key] <= MANY || nth <= 2) walk(child, inner);
      if (total[key] > MANY && nth === 2) lines.push('  '.repeat(inner) + `… ${total[key] - 2} more like ${key}`);
    }
  };
  walk(document.body, 0);

  return {
    url: location.href,
    title: document.title,
    controls: [...document.querySelectorAll(CONTROLS)].filter(el => el.checkVisibility()).map(describe),
    outline: lines.slice(0, LIMIT).join('\n') + (lines.length > LIMIT ? `\n… ${lines.length - LIMIT} more lines cut` : ''),
  };
}
