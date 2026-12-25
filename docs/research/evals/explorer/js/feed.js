// feed.js: tabs, topics, search, and the endless scroll
const { TOPICS, POSTS } = JSON.parse(document.getElementById('data').textContent);
const TABS = { papers: 'Papers', blogs: 'Blogs', other: 'Other' };
const topicStyle = p => { const t = TOPICS[p.topic]; return Object.entries({ bg: t.bg, fg: t.fg, shade: t.shade, pale: t.pale, pale2: t.pale2, ink: t.ink }).map(([k, v]) => `--${k}:${v}`).join(';'); };
const feed = $('.feed'), grid = $('.grid'), stories = $('.stories'), end = $('.end'), bar = $('.bar'), col = $('.col');
let queue = [], shown = 0;

function more() {
  const isGrid = state.view === 'grid', next = queue.slice(shown, shown += isGrid ? 36 : 5);
  if (isGrid) grid.insertAdjacentHTML('beforeend', next.map(tile).join(''));
  else for (const p of next) { const el = makePost(p, { topic: t => set({ topic: t }) }); feed.append(el); settle(el); watch.observe(el); }
  end.hidden = shown < queue.length;
}

const tile = p => `<button class="tile" data-id="${esc(p.id)}" style="${topicStyle(p)}"><b>${esc(p.hook)}</b><span>${esc(p.by)}</span></button>`;

function draw() {
  const isGrid = state.view === 'grid';
  queue = order(matches());
  if (state.first) queue = [...queue.filter(p => p.id === state.first), ...queue.filter(p => p.id !== state.first)];
  shown = 0; feed.replaceChildren(); grid.replaceChildren(); watch.disconnect();
  feed.hidden = isGrid; grid.hidden = bar.hidden = !isGrid; col.classList.toggle('wide', isGrid);
  drawNav(); drawStories(); drawFilters(); drawEnd(); more(); scrollTo(0, 0);
}

function set(change) { Object.assign(state, { first: null }, change); draw(); }

// Sort and year carry over to the next tab, unless it has nothing from that year.
function openTab(tab) {
  const has = POSTS.some(p => p.tab === tab && yearOf(p) === state.year);
  set({ tab, topic: null, kind: '', year: has ? state.year : '' });
}

function drawNav() {
  $('.tabs').innerHTML = Object.entries(TABS).map(([k, name]) => `<button role="tab" data-tab="${k}" aria-selected="${state.tab === k}">${icon(k)}${name}<small>${POSTS.filter(p => p.tab === k).length}</small></button>`).join('');
  $('.tools').innerHTML = `<button data-tool="search" aria-pressed="${state.view === 'grid'}">${icon('search')}Explore</button><button data-tool="saved" aria-pressed="${state.saved}">${icon('save')}Saved</button><button class="theme" data-tool="theme">${icon('theme')}Light or dark</button>`;
}

function drawStories() {
  const mine = matches('topic');
  stories.innerHTML = Object.keys(TOPICS).map(t => [t, mine.filter(p => p.topic === t)]).filter(([t, ps]) => ps.length || t === state.topic).map(([t, ps]) =>
    `<button class="story ${ps.every(p => store.has('seen', p.id)) ? 'seen' : ''}" data-topic="${t}" aria-pressed="${state.topic === t}" style="${topicStyle({ topic: t })}"><i data-n="${ps.length}"></i>${esc(TOPICS[t].name)}</button>`).join('');
}

function drawEnd() {
  const empty = !queue.length, all = Object.keys(CLEAR).some(k => state[k]), mixed = state.sort === 'mix', noSaves = state.saved && !state.year && !state.kind;
  end.innerHTML = empty
    ? `<h2>${noSaves ? 'Nothing saved here yet' : 'No matches'}</h2><p>${noSaves ? 'Tap the bookmark on a post to keep it.' : state.q ? 'Try another word.' : 'Try a wider filter.'}</p>`
    : `<h2>You’re all caught up</h2><p>That was ${queue.length} ${queue.length === 1 ? 'post' : 'posts'}.</p><button data-end="again">${mixed ? 'Shuffle and go again' : 'Back to the top'}</button>`;
  if (all) end.insertAdjacentHTML('beforeend', '<button data-end="all">Show everything</button>');
}

// A post counts as seen once most of it has been on screen for a second.
const timers = new Map();
const watch = new IntersectionObserver(es => {
  for (const { target, isIntersecting } of es) {
    clearTimeout(timers.get(target));
    if (isIntersecting) timers.set(target, setTimeout(() => store.set('seen', target.dataset.id, true), 1000));
  }
}, { threshold: .6 });
const sentinel = document.createElement('div');
end.before(sentinel);
new IntersectionObserver(([e]) => { if (e.isIntersecting && shown < queue.length) { more(); refill(); } }, { rootMargin: '1800px' }).observe(sentinel);
const refill = () => requestAnimationFrame(() => { if (shown < queue.length && sentinel.getBoundingClientRect().top < innerHeight + 1200) { more(); refill(); } });

$('.nav').addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) { if (e.target.closest('.brand')) { e.preventDefault(); set({ ...CLEAR, view: 'feed', sort: 'mix' }); } return; }
  if (b.dataset.tab) openTab(b.dataset.tab);
  else if (b.dataset.tool === 'search') { set({ view: state.view === 'grid' ? 'feed' : 'grid', q: '' }); bar.querySelector('input').value = ''; }
  else if (b.dataset.tool === 'saved') set({ saved: !state.saved, topic: null });
  else { const dark = getComputedStyle(document.documentElement).getPropertyValue('--page').trim() !== '#fff'; document.documentElement.dataset.theme = dark ? 'light' : 'dark'; store.write('theme', document.documentElement.dataset.theme); }
});
stories.addEventListener('click', e => { const t = e.target.closest('.story')?.dataset.topic; if (t) set({ topic: state.topic === t ? null : t }); });
grid.addEventListener('click', e => { const id = e.target.closest('.tile')?.dataset.id; if (id) set({ view: 'feed', first: id }); });
end.addEventListener('click', e => {
  const a = e.target.dataset.end;
  if (a === 'again') { salt = String(Math.random()); set({}); }
  if (a === 'all') { bar.querySelector('input').value = ''; set(CLEAR); }
});
bar.innerHTML = '<input type="search" placeholder="Search posts" aria-label="Search posts">';
bar.firstChild.addEventListener('input', e => {
  state.q = e.target.value; queue = order(matches()); shown = 0; grid.replaceChildren(); drawStories(); drawFilters(); drawEnd(); more();
});
// j and k step through the feed, as on most social sites
addEventListener('keydown', e => {
  if (!/^[jk]$/.test(e.key) || e.target.tagName === 'INPUT' || state.view === 'grid') return;
  const posts = [...feed.children], here = posts.findIndex(p => p.getBoundingClientRect().bottom > 80);
  const to = posts[here + (e.key === 'j' ? 1 : -1)]; if (to) { to.scrollIntoView({ behavior: 'smooth' }); to.querySelector('.track').focus({ preventScroll: true }); }
});

const theme = store.read('theme'); if (theme) document.documentElement.dataset.theme = theme;
if (TABS[location.hash.slice(1)]) state.tab = location.hash.slice(1);
draw();
