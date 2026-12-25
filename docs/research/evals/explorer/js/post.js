// post.js: one post, with its carousel, buttons and caption
function makePost(p, on) {
  const el = document.createElement('article');
  el.className = 'post'; el.dataset.id = p.id; el.tabIndex = -1;
  el.setAttribute('aria-label', p.title);
  el.style.cssText = topicStyle(p);
  const all = slides(p), press = (k, label) => `<button class="${k}" data-act="${k}" aria-label="${label}" aria-pressed="${store.has(k, p.id)}">${icon(k)}</button>`;
  el.innerHTML = `
    <header class="post__top"><span class="face" aria-hidden="true">${esc(p.mono)}</span><div><b>${esc(p.by)}</b><span>${esc(p.sub)}</span></div></header>
    <div class="reel">
      <div class="track" tabindex="0" role="group" aria-roledescription="carousel" aria-label="${esc(p.hook)}">${all.join('')}</div>
      <button class="arrow arrow--l" data-act="prev" aria-label="Previous slide" disabled>${icon('left')}</button>
      <button class="arrow arrow--r" data-act="next" aria-label="Next slide">${icon('right')}</button>
      <span class="count">1/${all.length}</span><div class="burst">${icon('like')}</div>
    </div>
    <div class="acts"><div>${press('like', 'Like')}<button data-act="copy" aria-label="Copy link">${icon('link')}</button></div>
      <div class="dots" aria-hidden="true">${all.map((_, i) => `<i class="${i ? '' : 'on'}"></i>`).join('')}</div><div>${press('save', 'Save')}</div></div>
    <div class="cap"><p><a class="open" href="${esc(p.url)}" target="_blank" rel="noopener">${esc(p.title)}</a></p>
      <div class="about"><b>${p.arxiv ? 'Abstract' : 'Summary'}</b> ${esc(p.about)}${p.differs ? '<i>The slides use figures from the full paper, which differ from this abstract.</i>' : ''}</div>
      <button class="more" data-act="more" aria-expanded="false">more</button>
      <small><button data-act="topic">${esc(TOPICS[p.topic].name)}</button> · cited in ${p.notes.length > 1 ? 'notes' : 'note'} ${p.notes.join(', ')}</small></div>`;

  const track = el.querySelector('.track'), dots = [...el.querySelectorAll('.dots i')], count = el.querySelector('.count');
  const [prev, next] = el.querySelectorAll('.arrow');
  let at = 0, timer;
  const go = i => track.scrollTo({ left: Math.max(0, Math.min(all.length - 1, i)) * track.clientWidth, behavior: 'smooth' });
  track.addEventListener('scroll', () => {
    const i = Math.round(track.scrollLeft / track.clientWidth);
    if (i === at) return;
    dots[at].classList.remove('on'); dots[i].classList.add('on'); at = i;
    prev.disabled = !i; next.disabled = i === all.length - 1;
    count.textContent = `${i + 1}/${all.length}`; count.classList.add('on');
    clearTimeout(timer); timer = setTimeout(() => count.classList.remove('on'), 1600);
  }, { passive: true });
  track.addEventListener('keydown', e => {
    const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
    if (step) { e.preventDefault(); go(at + step); }
  });

  const toggle = (k, want) => {
    const v = want ?? !store.has(k, p.id);
    store.set(k, p.id, v); el.querySelector('.' + k).setAttribute('aria-pressed', v);
    return v;
  };
  const acts = {
    prev: () => go(at - 1), next: () => go(at + 1),
    like: () => toggle('like'),
    save: () => toast(toggle('save') ? 'Saved' : 'Removed from saved'),
    copy: () => copy(p.url),
    topic: () => on.topic(p.topic),
    more: () => {
      const open = el.querySelector('.about').classList.toggle('full'), b = el.querySelector('.more');
      b.textContent = open ? 'less' : 'more'; b.setAttribute('aria-expanded', open);
      if (!open) el.querySelector('.cap').scrollIntoView({ block: 'nearest' });
    },
  };
  let zoom;
  el.addEventListener('click', e => {
    const act = e.target.closest('[data-act]'), fig = e.target.closest('[data-fig]');
    if (act) acts[act.dataset.act]();
    else if (fig) { clearTimeout(zoom); if (e.detail < 2) zoom = setTimeout(() => openZoom(p.figs.find(f => f.key === fig.dataset.fig)), 260); }
  });
  track.addEventListener('dblclick', e => {
    if (e.target.closest('a')) return;
    clearTimeout(zoom); toggle('like', true);
    const b = el.querySelector('.burst'); b.classList.remove('on'); void b.offsetWidth; b.classList.add('on');
  });
  return el;
}

// Work that needs the post to be on the page: decode its figures, fit its type.
function settle(el) {
  for (const img of el.querySelectorAll('img[data-src]')) { img.src = figure(img.dataset.src); img.removeAttribute('data-src'); }
  el.querySelectorAll('.slide').forEach(fit);
  const about = el.querySelector('.about');
  el.querySelector('.more').hidden = about.scrollHeight <= about.clientHeight + 1;
}
