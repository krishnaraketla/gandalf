// build.mjs: content/*.txt + sources.json + papers.json + figures/ → ../site/explorer.html
import { readFileSync, readdirSync, writeFileSync, existsSync } from 'node:fs';

const here = new URL('./', import.meta.url), read = f => readFileSync(new URL(f, here), 'utf8');
const sources = JSON.parse(read('sources.json')), papers = JSON.parse(read('papers.json')), names = JSON.parse(read('names.json')), dates = JSON.parse(read('dates.json')), venues = JSON.parse(read('venues.json'));
const problems = [], used = new Set();

const curly = t => t.replace(/(\w)'(?=\w)/g, '$1’').replace(/s'(?= )/g, 's’').replace(/"([^"]*)"/g, '“$1”');

// one block of a content file → a post's words
function parse(block) {
  const [head, ...lines] = curly(block).trim().split('\n'), [id, topic] = head.split('|').map(s => s.trim());
  const w = { id, topic, num: null, chart: null, found: [], figs: [] };
  for (const line of lines.filter(l => l.trim())) {
    const key = line.match(/^\S+/)[0], rest = line.slice(key.length).trim(), cut = rest.split('|').map(s => s.trim());
    if (key === 'h') w.hook = rest;
    else if (key === 'n') w.num = cut;
    else if (key === 'a') w.ask = rest;
    else if (key === 'd') w.did = rest;
    else if (key === 'f') w.found.push(rest);
    else if (key === 'w') w.use = rest;
    else if (key === 's') w.thin = true;
    else if (key === 'v') w.differs = true;
    else if (key === 'c') w.chart = { title: cut[0], unit: cut[1], rows: cut[2].split(';').map(bar) };
    else if (key === 'g' || key === 'g!') w.figs.push({ n: +cut[0], caption: cut[1], early: key === 'g!' });
    else problems.push(`${id}: unknown line "${line}"`);
  }
  if (!w.hook || !w.ask) problems.push(`${id}: needs h and a`);
  if (w.chart?.rows.some(r => !Number.isFinite(r[1]) || r[1] < 0)) problems.push(`${id}: bad chart value`);
  return w;
}
function bar(text) {
  const at = text.lastIndexOf('='), label = text.slice(0, at).trim();
  return [label.replace(/^~/, ''), Number(text.slice(at + 1)), label.startsWith('~') ? 1 : 0];
}

const blocks = dir => readdirSync(new URL(dir, here)).filter(f => /^(blogs|other|papers|reports).*\.txt$/.test(f)).sort()
  .flatMap(f => read(dir + f).split(/^# /m).slice(1));
const captions = Object.fromEntries(blocks('captions/').map(b => {
  const [id, ...lines] = curly(b).trim().split('\n');
  return [id.trim(), lines.join(' ').trim()];
}));

const month = d => new Date(d).toLocaleString('en', { month: 'long', year: 'numeric', timeZone: 'UTC' });
const JOURNALS = ['TMLR', 'Nature', 'TOSEM'];
const conference = id => venues[id] && !JOURNALS.includes(venues[id]) ? ['conference'] : [];
// "2026-03-23", "2026-03" or "2026"; ~ is the last update, @ the year a case library files it under
const PREFIX = { '~': 'Updated ', '@': 'Filed under ' };
function when(id, tab) {
  const [, mark, date] = (dates[id] || '').match(/^([~@]?)(.*)$/);
  if (!date) return tab === 'other' ? 'As of December 2026' : 'Undated';
  return (PREFIX[mark] || '') + (date.length === 4 ? date : month(date));
}
const last = name => name.endsWith('team') ? name : name.split(' ').at(-1);
function paper(w) {
  const p = papers[w.id], by = last(p.authors[0]) + (p.authors.length > 2 ? ' et al.' : p.authors[1] ? ` and ${last(p.authors[1])}` : '');
  const open = p.licence.startsWith('CC');
  const figs = w.figs.map(f => {
    const key = `${w.id}-${f.n}`;
    if (!open || !existsSync(new URL(`figures/${key}.webp`, here))) { problems.push(`${w.id}: no figure ${f.n}`); return null; }
    used.add(key);
    return { key, caption: f.caption, early: f.early, credit: `${p.figures[f.n]}, ${by} · ${p.licence}` };
  }).filter(Boolean);
  return { ...w, tab: 'papers', title: p.title, arxiv: true, by, about: p.abstract, sub: [month(p.date), `arXiv ${w.id}`, venues[w.id]].filter(Boolean).join(' · '), url: `https://arxiv.org/abs/${w.id}`, notes: p.notes, figs, date: p.date, kinds: ['arxiv', ...conference(w.id)],
    nofig: open ? '' : 'Its figures aren’t shown here, because the paper’s licence doesn’t let others reuse them.' };
}
function page(w) {
  const s = sources.find(s => s.id === w.id);
  return { ...w, tab: s.tab, topic: w.topic || s.topic, title: s.title, about: captions[w.id], by: names[s.site] || s.site, sub: `${when(w.id, s.tab)} · ${venues[w.id] || s.site}`, date: (dates[w.id] || '').replace(/^\D/, ''), kinds: venues[w.id] ? conference(w.id) : ['report'], url: s.url, notes: s.notes, dead: s.dead };
}

const POSTS = blocks('content/').map(parse)
  .map(w => papers[w.id] ? paper(w) : page(w))
  .map(p => ({ ...p, topic: `${p.tab}/${p.topic}`, mono: p.by.replace(/^(the|Dr)\s/i, '').slice(0, 2) }));

for (const p of POSTS) if (!p.about) problems.push(`${p.id}: no caption`);
const ids = POSTS.map(p => p.id), want = [...sources.map(s => s.id), ...Object.keys(papers)];
for (const id of want) if (!ids.includes(id)) problems.push(`${id}: no post`);
for (const id of ids) if (ids.indexOf(id) !== ids.lastIndexOf(id)) problems.push(`${id}: twice`);

// each topic's two colours grow into a small palette
const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
const mix = (a, b, t) => '#' + rgb(a).map((v, i) => Math.round(v + (rgb(b)[i] - v) * t).toString(16).padStart(2, '0')).join('');
const light = h => rgb(h).map(v => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4).reduce((s, v, i) => s + v * [.2126, .7152, .0722][i], 0);
function palette([name, bg, fg]) {
  let ink = bg;
  while (1.05 / (light(ink) + .05) < 3) ink = mix(ink, '#000000', .06);
  return { name, bg, fg, ink, shade: light(bg) < .02 ? mix(bg, '#ffffff', .1) : mix(bg, '#000000', .09), pale: mix(bg, '#ffffff', .82), pale2: mix(bg, '#ffffff', .68) };
}
const TOPICS = Object.fromEntries(Object.entries(JSON.parse(read('topics.json'))).map(([k, t]) => [k, palette(t)]));
for (const p of POSTS) if (!TOPICS[p.topic]) problems.push(`${p.id}: unknown topic ${p.topic}`);

if (problems.length) console.error(problems.join('\n') + `\n${problems.length} problems`);
const figures = [...used].map(k => `<script type="text/plain" id="fig-${k}">${readFileSync(new URL(`figures/${k}.webp`, here)).toString('base64')}</script>`).join('\n');
const parts = {
  '/*CSS*/': ['shell', 'post'].map(f => read(`css/${f}.css`)).join(''),
  '<!--FIGURES-->': figures,
  '/*DATA*/': JSON.stringify({ TOPICS, POSTS }).replace(/</g, '\\u003c'),
  '/*JS*/': ['icons', 'store', 'slides', 'post', 'zoom', 'filters', 'feed'].map(f => read(`js/${f}.js`)).join(''),
};
const out = Object.entries(parts).reduce((h, [k, v]) => h.replace(k, () => v), read('page.html'));
writeFileSync(new URL('../site/explorer.html', here), out);
const count = t => POSTS.filter(p => p.tab === t).length;
console.log(`${count('papers')} papers, ${count('blogs')} blogs, ${count('other')} other, ${used.size} figures, ${(out.length / 1e6).toFixed(1)} MB`);
if (process.argv.includes('--strict') && problems.length) process.exit(1);
