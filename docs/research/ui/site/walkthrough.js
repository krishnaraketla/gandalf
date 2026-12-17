/* walkthrough.js: the UI research presentation.
   Runs the deck (navigation, theme) and the live specimens. The toast stack, the palette entry,
   the view transition helper and the fuzzy scorer follow snippets E, C, D and F of
   01-visual-system-shell-motion.md. No dependencies, no build step. */
(function () {
  'use strict';

  var doc = document, root = doc.documentElement;
  function $(sel, from) { return (from || doc).querySelector(sel); }
  function $$(sel, from) { return Array.prototype.slice.call((from || doc).querySelectorAll(sel)); }
  function el(tag, cls, text) {
    var e = doc.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }

  /* ---------- deck: slides, dots, counter ---------- */
  var deck = $('#deck'), slides = $$('.slide'), dots = $('#dots'), current = 0;

  slides.forEach(function (slide, i) {
    var dot = el('button');
    dot.type = 'button';
    dot.title = slide.dataset.name;
    dot.setAttribute('aria-label', slide.dataset.name);
    dot.addEventListener('click', function () { go(i); });
    dots.appendChild(dot);
  });

  function go(i) {
    i = Math.max(0, Math.min(slides.length - 1, i));
    slides[i].scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  function mark() {
    var line = deck.scrollTop + deck.clientHeight / 2, at = 0;
    slides.forEach(function (slide, i) { if (slide.offsetTop <= line) at = i; });
    current = at;
    $('#bar-name').textContent = slides[at].dataset.name;
    $('#bar-count').textContent = (at + 1) + ' / ' + slides.length;
    $$('button', dots).forEach(function (dot, i) { dot.setAttribute('aria-current', i === at ? 'true' : 'false'); });
  }
  deck.addEventListener('scroll', function () { requestAnimationFrame(mark); });

  /* ---------- theme ---------- */
  var themeBtn = $('#theme');
  function isDark() {
    return root.dataset.theme ? root.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
  }
  function toggleTheme() {
    root.dataset.theme = isDark() ? 'light' : 'dark';
    themeBtn.textContent = isDark() ? 'Light' : 'Dark';
  }
  themeBtn.textContent = isDark() ? 'Light' : 'Dark';
  themeBtn.addEventListener('click', toggleTheme);

  /* ---------- light and dark halves: one specimen, shown in both schemes ---------- */
  $$('[data-duo]').forEach(function (duo) {
    var content = Array.prototype.slice.call(duo.children);
    ['light', 'dark'].forEach(function (scheme) {
      var half = el('div', 'scheme scheme--' + scheme);
      half.appendChild(el('p', 'scheme__tag', scheme === 'light' ? 'Light' : 'Dark'));
      content.forEach(function (node) { half.appendChild(node.cloneNode(true)); });
      duo.appendChild(half);
    });
    content.forEach(function (node) { node.remove(); });
  });

  /* ---------- spacing scale ---------- */
  [4, 8, 12, 16, 20, 24, 32, 40, 48].forEach(function (step) {
    var box = el('figure');
    box.style.margin = '0';
    var bar = el('div');
    bar.style.width = step + 'px';
    box.appendChild(bar);
    box.appendChild(el('span', null, String(step)));
    $('#space').appendChild(box);
  });

  /* ---------- easing: curves drawn from the token values ---------- */
  var EASES = [
    { name: 'Ease-out', use: '180ms · menus, palette', token: '--ease-out', ms: 180 },
    { name: 'Ease-in-out', use: '240ms · moves on screen', token: '--ease-in-out', ms: 240 },
    { name: 'Sheet', use: '500ms · sheets (Vaul)', token: '--ease-sheet', ms: 500 },
    { name: 'Spring', use: '500ms · pill, stack, lift', token: '--spring', ms: 500 },
    { name: 'Spring, bouncy', use: '650ms · sparingly', token: '--spring-bouncy', ms: 650 }
  ];

  function curve(value) {
    var body = value.slice(value.indexOf('(') + 1, value.lastIndexOf(')'));
    var points = [];
    if (value.indexOf('linear') === 0) {
      var stops = body.split(',').map(function (s) { return s.trim().split(/\s+/); });
      stops.forEach(function (stop, i) {
        var x = stop[1] ? parseFloat(stop[1]) / 100 : i / (stops.length - 1);
        points.push([x, parseFloat(stop[0])]);
      });
    } else {
      var n = body.split(',').map(parseFloat);
      for (var s = 0; s <= 48; s++) {
        var t = s / 48, u = 1 - t;
        points.push([3 * u * u * t * n[0] + 3 * u * t * t * n[2] + t * t * t,
                     3 * u * u * t * n[1] + 3 * u * t * t * n[3] + t * t * t]);
      }
    }
    return points.map(function (p) { return (6 + p[0] * 72).toFixed(1) + ',' + (46 - p[1] * 30).toFixed(1); }).join(' ');
  }

  var ease = $('#ease'), tokens = getComputedStyle(root);
  EASES.forEach(function (item) {
    var row = el('div', 'ease__row');
    var label = el('div');
    label.appendChild(el('b', null, item.name));
    label.appendChild(el('small', null, item.use));
    row.appendChild(label);
    var holder = el('div');
    holder.innerHTML = '<svg viewBox="0 0 84 58" aria-hidden="true"><line x1="6" y1="16" x2="78" y2="16"/><polyline points="' +
      curve(tokens.getPropertyValue(item.token).trim()) + '"/></svg>';
    row.appendChild(holder.firstChild);
    var track = el('div', 'track'), dot = el('i');
    dot.style.setProperty('--d', item.ms + 'ms');
    dot.style.setProperty('--e', 'var(' + item.token + ')');
    track.appendChild(dot);
    row.appendChild(track);
    ease.appendChild(row);
  });
  function playEases() { ease.classList.toggle('is-on'); }
  $('#play').addEventListener('click', playEases);

  /* ---------- motion rules: replay the two entries ---------- */
  $$('[data-replay]').forEach(function (button) {
    button.addEventListener('click', function () {
      var pop = doc.getElementById(button.dataset.replay);
      pop.classList.remove('go');
      void pop.offsetWidth;
      pop.classList.add('go');
    });
  });

  /* ---------- snippet D: view transition helper ---------- */
  function viewTransition(update, types) {
    var reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (!doc.startViewTransition || reduced) { update(); return; }
    try { doc.startViewTransition({ update: update, types: types || [] }); }
    catch (e) { doc.startViewTransition(update); }
  }

  /* ---------- app shell ---------- */
  var TAIL = [
    ['g', 'I checked the Chronicle first, so nothing here repeats what you already told me.'],
    ['me', 'Good. Keep it short.'],
    ['g', 'Done. I also noted it under Soon, with the day it happens, so it drops off by itself once that day has passed.'],
    ['g', 'Scroll this pane and watch the header: it has no border at rest, and a hairline appears once content passes under it.'],
    ['me', 'And the sidebar?'],
    ['g', 'Dimmed, so this pane leads. The active row is a pill that slides on the spring when you pick another chat.']
  ];
  var CHATS = [
    { group: 'Today', title: 'New chat', greet: true },
    { group: 'Today', title: 'Plan the garden beds', lines: [['me', 'Where should the roses go?'], ['g', 'The south bed. It gets six hours of sun, and the tulips stay in the north bed.']] },
    { group: 'Today', title: 'Dentist and the vet this week', unread: true, lines: [['me', 'What do I have this week?'], ['g', 'The dentist on the 16th at ten, and the vet on the 18th at four.']] },
    { group: 'Yesterday', title: 'Consolidate my Chronicle from chats', lines: [['me', 'Go through my chats and tidy my garden scroll.'], ['g', 'I read three chats and drafted the scroll once. Approve the rewrite and I’ll save it.']] },
    { group: 'Yesterday', title: 'What’s on my Horizon?', unread: true, lines: [['me', 'What’s coming up?'], ['g', 'Two events this week and one Signal Fire tomorrow at nine.']] },
    { group: 'Yesterday', title: 'Draft a note to the landlord about the heating', lines: [['me', 'Draft a short note about the heating.'], ['g', 'Here’s a three-line draft. Tell me if you want it firmer.']] }
  ];

  var shell = $('#shell'), list = $('#sb-list'), pill = $('#sb-pill'), rows = [], active = -1;

  (function buildSidebar() {
    var group = '';
    CHATS.forEach(function (chat, i) {
      if (chat.group !== group) { group = chat.group; list.appendChild(el('p', 'sb__group', group)); }
      var row = el('button', 'sb__row');
      row.type = 'button';
      row.appendChild(el('span', 'sb__name', chat.title));
      if (chat.unread) { row.dataset.unread = ''; row.appendChild(el('i', 'sb__dot')); }
      row.appendChild(el('span', 'sb__more', '···'));
      row.addEventListener('click', function () { select(i); });
      list.appendChild(row);
      rows.push(row);
    });
  })();

  function paint(chat) {
    var body = $('#pane-body');
    body.textContent = '';
    $('#pane-title').textContent = chat.title;
    if (chat.greet) {
      body.appendChild(el('p', 'greet', 'Good evening, Krishna'));
      body.appendChild(el('p', 'msg t2', 'Pick a chat on the left to watch the pill slide, or press ⌘K.'));
      return;
    }
    chat.lines.concat(TAIL).forEach(function (line) {
      var msg = el('p', 'msg' + (line[0] === 'me' ? ' msg--me' : ''));
      if (line[0] === 'g') msg.appendChild(el('small', null, 'Gandalf'));
      msg.appendChild(doc.createTextNode(line[1]));
      body.appendChild(msg);
    });
  }

  function placePill(animate) {
    var row = rows[active];
    if (!row) return;
    pill.style.transitionDuration = animate ? '' : '0s';
    pill.style.height = row.offsetHeight + 'px';
    pill.style.translate = '0 ' + row.offsetTop + 'px';
  }

  function select(i, instant) {
    if (i === active) return;
    active = i;
    rows.forEach(function (row, n) { row.setAttribute('aria-current', n === i ? 'true' : 'false'); });
    var dot = $('.sb__dot', rows[i]);
    if (dot) { dot.remove(); delete rows[i].dataset.unread; }
    placePill(!instant);
    $('#pane-scroll').scrollTop = 0;
    if (instant) paint(CHATS[i]); else viewTransition(function () { paint(CHATS[i]); });
  }
  select(1, true);

  $('#pane-scroll').addEventListener('scroll', function (e) { $('#pane').toggleAttribute('data-scrolled', e.target.scrollTop > 2); });
  $('#sb-collapse').addEventListener('click', function () { shell.toggleAttribute('data-rail'); placePill(false); });
  $('#dock-toggle').addEventListener('click', function () { shell.toggleAttribute('data-dock'); });
  addEventListener('resize', function () { placePill(false); });

  /* ---------- snippet E: toast stack ---------- */
  var GAP = 14, MAX_VISIBLE = 3, LIFE = 4000;
  var toasts = $('#toasts'), pausedAt = 0;

  function layout() {
    var offset = 0;
    $$('.toast', toasts).filter(function (t) { return !('out' in t.dataset); }).reverse().forEach(function (t, i) {
      t.style.setProperty('--i', i);
      t.style.setProperty('--offset', offset + 'px');
      t.toggleAttribute('data-front', i === 0);
      t.toggleAttribute('data-hidden', i >= MAX_VISIBLE);
      if (i === 0) toasts.style.setProperty('--front-h', t.h + 'px');
      offset += t.h + GAP;
    });
  }
  function dismiss(t) {
    if ('out' in t.dataset) return;
    t.dataset.out = '';
    layout();
    Promise.allSettled(t.getAnimations().map(function (a) { return a.finished; })).then(function () { t.remove(); });
  }
  function toast(message, undo) {
    var t = el('li', 'toast'), inner = el('div', 'toast__in');
    inner.appendChild(el('span', null, message));
    if (undo) {
      var button = el('button', null, 'Undo');
      button.type = 'button';
      button.addEventListener('click', function () { dismiss(t); });
      inner.appendChild(button);
    }
    t.appendChild(inner);
    t.style.height = 'auto';
    toasts.appendChild(t);
    t.h = t.offsetHeight;
    t.style.height = '';
    t.style.setProperty('--h', t.h + 'px');
    t.expires = Date.now() + LIFE;
    layout();
    return t;
  }
  function pause() { pausedAt = pausedAt || Date.now(); }
  function resume() {
    if (!pausedAt || toasts.matches(':hover, :focus-within') || doc.hidden) return;
    $$('.toast', toasts).forEach(function (t) { t.expires += Date.now() - pausedAt; });
    pausedAt = 0;
  }
  toasts.addEventListener('pointerenter', pause);
  toasts.addEventListener('pointerleave', resume);
  toasts.addEventListener('focusin', pause);
  toasts.addEventListener('focusout', function () { setTimeout(resume); });
  doc.addEventListener('visibilitychange', function () { if (doc.hidden) pause(); else resume(); });
  setInterval(function () {
    if (!pausedAt) $$('.toast', toasts).forEach(function (t) { if (Date.now() > t.expires) dismiss(t); });
  }, 250);

  $$('[data-toast]').forEach(function (button) {
    button.addEventListener('click', function () { toast(button.dataset.toast, 'undo' in button.dataset); });
  });
  $('#toast-three').addEventListener('click', function () {
    ['Signal Fire lit for 9:00', 'Marked done on the Horizon', 'Saved to the Chronicle'].forEach(function (text, i) {
      setTimeout(function () { toast(text, i === 2); }, i * 260);
    });
  });

  /* ---------- cards: the toggle drives the chip ---------- */
  $$('.switch').forEach(function (button) {
    button.addEventListener('click', function () {
      var on = button.getAttribute('aria-checked') !== 'true';
      button.setAttribute('aria-checked', String(on));
      var chip = $('.chip', button.closest('.item'));
      chip.textContent = on ? 'Active' : 'Paused';
      if (on) chip.dataset.tone = 'success'; else delete chip.dataset.tone;
    });
  });

  /* ---------- browser support: colour the yes and no cells ---------- */
  $$('.support td').forEach(function (cell) {
    var text = cell.textContent.trim();
    if (text === 'no') cell.className = 'no';
    if (text === 'yes') cell.className = 'yes';
  });

  /* ---------- snippet F: palette fuzzy scorer ---------- */
  function fuzzy(query, text) {
    var q = query.toLowerCase().replace(/\s+/g, ''), t = text.toLowerCase();
    var score = 0, from = 0, streak = 0;
    for (var k = 0; k < q.length; k++) {
      var at = t.indexOf(q[k], from);
      if (at < 0) return 0;
      streak = at === from && from > 0 ? streak + 1 : 0;
      var boundary = at === 0 || /[\s\-_\/]/.test(t[at - 1]);
      score += 1 + streak * 2 + (boundary ? 4 : 0) - Math.min(at - from, 4) * 0.25;
      from = at + 1;
    }
    return Math.max(score, 0.01);
  }

  /* ---------- command palette ---------- */
  var palette = $('#palette'), input = $('#palette-in'), results = $('#palette-list'), shown = [], picked = 0;

  var COMMANDS = [
    { sec: 'Suggested', icon: '→', title: 'Next slide', alias: ['forward', 'continue'], run: function () { go(current + 1); } },
    { sec: 'Suggested', icon: '◐', title: 'Toggle theme', alias: ['dark', 'light', 'appearance'], run: toggleTheme },
    { sec: 'Suggested', icon: '✦', title: 'Send a toast', alias: ['notify', 'message'], run: function () { toast('Sent from the palette', true); } }
  ];
  slides.forEach(function (slide, i) {
    COMMANDS.push({ sec: 'Slides', icon: String(i + 1), title: slide.dataset.name, alias: ['go', 'slide'], run: function () { go(i); } });
  });
  CHATS.forEach(function (chat, i) {
    if (chat.greet) return;
    COMMANDS.push({ sec: 'Recent chats', icon: '◦', title: chat.title, alias: ['chat'], run: function () { go(slides.indexOf(shell.closest('.slide'))); select(i); } });
  });
  COMMANDS.push(
    { sec: 'Actions', icon: '▤', title: 'Open the Record panel', alias: ['audit', 'log', 'dock'], run: function () { go(slides.indexOf(shell.closest('.slide'))); shell.setAttribute('data-dock', ''); } },
    { sec: 'Actions', icon: '◧', title: 'Collapse the sidebar', alias: ['rail', 'hide'], run: function () { go(slides.indexOf(shell.closest('.slide'))); shell.toggleAttribute('data-rail'); placePill(false); } },
    { sec: 'Actions', icon: '∿', title: 'Play the easing curves', alias: ['motion', 'spring'], run: function () { go(slides.indexOf(ease.closest('.slide'))); setTimeout(playEases, 500); } }
  );

  function rank(query) {
    if (!query) return COMMANDS.slice();
    return COMMANDS.map(function (command) {
      var best = fuzzy(query, command.title);
      command.alias.forEach(function (alias) { best = Math.max(best, fuzzy(query, alias)); });
      return { command: command, score: best };
    }).filter(function (hit) { return hit.score > 0; })
      .sort(function (a, b) { return b.score - a.score; })
      .map(function (hit) { return hit.command; });
  }

  function pick(i) {
    picked = shown.length ? (i + shown.length) % shown.length : 0;
    $$('.palette__row', results).forEach(function (row, n) {
      row.setAttribute('aria-selected', n === picked ? 'true' : 'false');
      if (n === picked) { row.scrollIntoView({ block: 'nearest' }); input.setAttribute('aria-activedescendant', row.id); }
    });
  }

  function render() {
    var query = input.value.trim(), section = '';
    shown = rank(query);
    results.textContent = '';
    if (!shown.length) { results.appendChild(el('li', 'palette__none', 'Nothing matches “' + query + '”.')); return; }
    shown.forEach(function (command, i) {
      if (!query && command.sec !== section) { section = command.sec; results.appendChild(el('li', 'palette__sec', section)); }
      var row = el('li', 'palette__row');
      row.id = 'cmd-' + i;
      row.setAttribute('role', 'option');
      row.appendChild(el('i', null, command.icon));
      row.appendChild(el('span', null, command.title));
      if (!query && (command.sec === 'Suggested' || command.sec === 'Actions')) row.appendChild(el('small', null, command.alias[0]));
      row.addEventListener('pointermove', function () { if (picked !== i) pick(i); });
      row.addEventListener('click', function () { run(i); });
      results.appendChild(row);
    });
    pick(0);
  }

  function run(i) {
    var command = shown[i];
    if (!command) return;
    palette.close();
    command.run();
  }

  function togglePalette() {
    if (palette.open) { palette.close(); return; }
    input.value = '';
    palette.showModal();
    render();
  }

  input.addEventListener('input', render);
  input.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowDown') { e.preventDefault(); pick(picked + 1); }
    if (e.key === 'ArrowUp') { e.preventDefault(); pick(picked - 1); }
    if (e.key === 'Enter') { e.preventDefault(); run(picked); }
  });
  palette.addEventListener('click', function (e) { if (e.target === palette) palette.close(); });
  $('#open-palette').addEventListener('click', togglePalette);
  $('#open-palette-2').addEventListener('click', togglePalette);

  /* ---------- keys ---------- */
  doc.addEventListener('keydown', function (e) {
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); togglePalette(); return; }
    if (palette.open || e.metaKey || e.ctrlKey || e.altKey) return;
    if (e.target.closest && e.target.closest('input, textarea, [contenteditable]')) return;
    if (e.key === 'ArrowRight' || e.key === 'PageDown') { e.preventDefault(); go(current + 1); }
    if (e.key === 'ArrowLeft' || e.key === 'PageUp') { e.preventDefault(); go(current - 1); }
    if (e.key === 'Home') go(0);
    if (e.key === 'End') go(slides.length - 1);
  });

  mark();
})();
