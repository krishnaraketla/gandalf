// filters.js: which posts to show, and in what order
const state = { tab: 'papers', topic: null, view: 'feed', saved: false, q: '', first: null, sort: 'mix', year: '', kind: '' };
const CLEAR = { topic: null, saved: false, q: '', year: '', kind: '' };
const SORTS = { mix: 'For you', latest: 'Latest', oldest: 'Oldest' };
const KINDS = { '': 'All papers', arxiv: 'arXiv', conference: 'Conferences', report: 'Reports' };
const filters = $('.filters');
let salt = new Date().toDateString();

const findable = p => p.find ??= [p.title, p.by, p.sub, p.hook, p.ask, p.did, p.about, ...p.found, TOPICS[p.topic].name].join(' ').toLowerCase();
const tests = {
  tab: p => p.tab === state.tab,
  topic: p => !state.topic || p.topic === state.topic,
  saved: p => !state.saved || store.has('save', p.id),
  year: p => !state.year || yearOf(p) === state.year,
  kind: p => !state.kind || p.kinds.includes(state.kind),
  q: p => state.q.toLowerCase().split(/\s+/).every(w => findable(p).includes(w)),
};
const yearOf = p => p.date.slice(0, 4) || 'none';
const matches = skip => POSTS.filter(p => Object.keys(tests).every(k => k === skip || tests[k](p)));

function order(posts) {
  if (state.sort === 'mix') return mix(posts);
  // a bare year sorts after the full dates in that year, and undated posts come last
  const oldest = state.sort === 'oldest', key = p => p.date.padEnd(10, oldest ? '~' : ' ');
  return [...posts].sort((a, b) => !a.date - !b.date || (oldest ? 1 : -1) * (key(a) < key(b) ? -1 : key(a) > key(b) ? 1 : 0));
}

// Unseen first, shuffled, and never two posts on one topic in a row if it can be helped.
function mix(posts) {
  const key = p => (store.has('seen', p.id) ? 1 : 0) + random(p.id + salt)();
  const pool = [...posts].sort((a, b) => key(a) - key(b)), out = [];
  while (pool.length) {
    const last = out.at(-1)?.topic, seen = store.has('seen', pool[0].id);
    const i = pool.slice(0, 40).findIndex(p => p.topic !== last && store.has('seen', p.id) === seen);
    out.push(pool.splice(Math.max(0, i), 1)[0]);
  }
  return out;
}

function drawFilters() {
  const count = (k, test) => matches(k).filter(test).length;
  const years = [...new Set(POSTS.filter(tests.tab).map(yearOf))].sort((a, b) => (a === 'none') - (b === 'none') || b - a);
  const yearNames = Object.fromEntries(years.map(y => [`y${y}`, `${y === 'none' ? 'No date' : y} (${count('year', p => yearOf(p) === y)})`]));
  const kindNames = Object.fromEntries(Object.entries(KINDS).map(([k, n]) => [k, k ? `${n} (${count('kind', p => p.kinds.includes(k))})` : n]));
  const pick = (k, label, names, now, off) => `<select data-pick="${k}" aria-label="${label}" class="${now === off ? '' : 'on'}">${Object.entries(names).map(([v, n]) => `<option value="${v}" ${v === now ? 'selected' : ''}>${n}</option>`).join('')}</select>`;
  filters.innerHTML = pick('sort', 'Sort by', SORTS, state.sort, 'mix')
    + pick('year', 'Year', { '': 'All years', ...yearNames }, state.year && `y${state.year}`, '')
    + (state.tab === 'papers' ? pick('kind', 'Published in', kindNames, state.kind, '') : '')
    + (state.year || state.kind || state.sort !== 'mix' ? '<button data-clear>Clear</button>' : '');
}
filters.addEventListener('change', e => {
  const { pick } = e.target.dataset;
  set({ [pick]: pick === 'year' ? e.target.value.slice(1) : e.target.value });
  filters.querySelector(`[data-pick="${pick}"]`).focus({ preventScroll: true });
});
filters.addEventListener('click', e => { if ('clear' in e.target.dataset) set({ year: '', kind: '', sort: 'mix' }); });
