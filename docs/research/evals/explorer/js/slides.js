// slides.js: turns one post's data into the HTML of its slides
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const figure = key => 'data:image/webp;base64,' + document.getElementById('fig-' + key).textContent;

// A small seeded generator, so a post always draws the same ribbon.
function random(seed) {
  let h = 2166136261;
  for (const c of seed) h = Math.imul(h ^ c.charCodeAt(0), 16777619);
  return () => ((h = Math.imul(h ^ (h >>> 15), 2246822507) + 0x6D2B79F5 | 0) >>> 0) / 4294967296;
}

// One path wanders across the whole carousel; each slide shows its own window on it.
function ribbon(id, count) {
  const rnd = random(id), W = 400;
  let x = -60, y = 80 + rnd() * 340, d = `M${x} ${y.toFixed()}`;
  while (x < W * count + 60) {
    const nx = x + 150 + rnd() * 130, ny = 20 + rnd() * 460, mid = (x + nx) / 2;
    d += `C${mid.toFixed()} ${y.toFixed()} ${mid.toFixed()} ${ny.toFixed()} ${nx.toFixed()} ${ny.toFixed()}`;
    x = nx; y = ny;
  }
  return i => `<svg class="ribbon" viewBox="${i * W} 0 ${W} 500" preserveAspectRatio="none" aria-hidden="true"><path d="${d}"/></svg>`;
}

function bars({ title, unit, rows }) {
  const max = Math.max(...rows.map(r => r[1]), unit === '%' && Math.max(...rows.map(r => r[1])) > 50 ? 100 : 0);
  const show = v => unit === '$' ? '$' + v.toLocaleString('en') : v.toLocaleString('en') + (unit === '%' ? '%' : unit ? ' ' + unit : '');
  return `<h3>${esc(title)}</h3><div class="grow"><div class="bars">${rows.map(([label, v, dim]) =>
    `<div class="${dim ? 'dim' : ''}"><span>${esc(label)}<b>${esc(show(v))}</b></span><i style="--w:${(v / max * 100).toFixed(1)}%"></i></div>`).join('')}</div></div>`;
}

const list = items => `<div class="grow"><ol>${items.map(t => `<li>${esc(t)}</li>`).join('')}</ol></div>`;
const text = t => `<div class="grow"><p class="${t.length < 110 ? 'xl' : t.length < 190 ? 'lg' : ''}">${esc(t)}</p></div>`;

function slides(p) {
  const out = [];
  const add = (kind, html, art = true) => out.push({ kind, html, art });
  add('cover', `<div class="grow">${p.num ? `<div class="num ${p.num[0].length > 5 ? 'long' : ''}">${esc(p.num[0])}</div><p>${esc(p.num[1])}</p>` : ''}<h3 class="${!p.num && p.hook.length < 34 ? 'big' : ''}">${esc(p.hook)}</h3></div><footer>${esc(p.title)}</footer>`);
  if (p.ask) add('pale', `<h3>${p.tab === 'papers' ? 'What it’s about' : 'The short version'}</h3>${text(p.ask)}${p.thin ? '<small>Based on a summary. The full source wasn’t read.</small>' : ''}`);
  if (p.did) add('pale', `<h3>What they did</h3>${text(p.did)}`);
  for (const f of p.figs.filter(f => f.early)) addFigure(f);
  if (p.found.length) add('', `<h3>${p.tab === 'papers' ? 'What they found' : 'The main points'}</h3>${list(p.found)}`);
  if (p.chart) add('white', bars(p.chart) + `<small>Redrawn from the numbers in the source.</small>`, false);
  for (const f of p.figs.filter(f => !f.early)) addFigure(f);
  add('last', `<h3>${p.use ? 'What it means for Gandalf' : 'Go to the source'}</h3>${text(p.use || p.title)}
    <a href="${esc(p.url)}" target="_blank" rel="noopener">${p.tab === 'papers' ? 'Read the paper' : 'Open the page'}</a>
    ${p.nofig ? `<small>${esc(p.nofig)}</small>` : ''}${p.dead ? '<small>This page was missing when checked on 24 December 2026.</small>' : ''}`);
  function addFigure(f) {
    add('white slide--fig', `<button data-fig="${esc(f.key)}" aria-label="Enlarge figure"><img data-src="${esc(f.key)}" alt="${esc(f.caption)}"></button><p>${esc(f.caption)}</p><small>${esc(f.credit)}</small>`, false);
  }
  const art = ribbon(p.id, out.length);
  return out.map((s, i) => `<section class="slide ${s.kind ? 'slide--' + s.kind : ''}" aria-roledescription="slide" aria-label="${i + 1} of ${out.length}">${s.art ? art(i) : ''}${s.html}</section>`);
}

// Shrink the type on any slide whose text does not fit.
function fit(slide) {
  let k = 1;
  const over = () => slide.scrollHeight > slide.clientHeight + 1 || [...slide.querySelectorAll('.grow')].some(g => g.scrollHeight > g.clientHeight + 1 || g.scrollWidth > g.clientWidth + 1);
  while (k > .5 && over()) slide.style.setProperty('--k', (k -= .04).toFixed(2));
  return k;
}
