/* walkthrough.js
   Slide walkthrough of Gandalf's context research (README, 01, 02).
   Turns the <section class="slide"> elements in walkthrough.html into a deck
   and builds the three interactive diagrams. No dependencies, no build step. */
(function () {
  'use strict';

  var doc = document;
  var PHONE = window.matchMedia('(max-width: 760px)');

  function $(sel, root) { return (root || doc).querySelector(sel); }
  function $$(sel, root) { return Array.prototype.slice.call((root || doc).querySelectorAll(sel)); }
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function esc(s) {
    return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }
  function el(tag, cls, html) {
    var e = doc.createElement(tag);
    if (cls) e.className = cls;
    if (html != null) e.innerHTML = html;
    return e;
  }
  function setPressed(buttons, test) {
    buttons.forEach(function (b) { b.setAttribute('aria-pressed', test(b) ? 'true' : 'false'); });
  }
  // Restart a CSS animation that is keyed on a class.
  function replay(node, cls) {
    node.classList.remove(cls);
    void node.offsetWidth;
    node.classList.add(cls);
  }

  /* ================= small decorations ================= */

  $$('i.unv').forEach(function (m) {
    m.title = 'The research document marks this as unverified.';
  });
  $$('i.inf').forEach(function (m) {
    m.title = 'The research document marks this as the researcher\u2019s own inference.';
  });

  // Phone layout turns table rows into cards; each cell needs its column name.
  $$('table.tbl').forEach(function (t) {
    var heads = $$('thead th', t).map(function (th) { return th.textContent.trim(); });
    $$('tbody tr', t).forEach(function (tr) {
      $$('td', tr).forEach(function (td, i) { td.setAttribute('data-label', heads[i] || ''); });
    });
  });

  // Token strip on the "how a prefix cache works" slide.
  $$('.toks').forEach(function (t) {
    var n = +t.getAttribute('data-n') || 28;
    var br = +t.getAttribute('data-break') || 11;
    var a = '';
    var b = '';
    for (var i = 0; i < n; i++) {
      a += '<i class="tk tk--on" style="--k:' + i + '"></i>';
      b += '<i class="tk ' + (i < br ? 'tk--hit' : i === br ? 'tk--chg' : 'tk--miss') + '" style="--k:' + i + '"></i>';
    }
    t.innerHTML =
      '<div class="toks__row"><span class="toks__l">Earlier request</span><span class="toks__c">' + a + '</span></div>' +
      '<div class="toks__row"><span class="toks__l">Later request</span><span class="toks__c">' + b + '</span></div>' +
      '<div class="toks__row toks__row--cap"><span class="toks__l"></span><span class="toks__c">' +
        '<span class="toks__cap toks__cap--hit" style="flex:' + br + '">byte-identical: reused</span>' +
        '<span class="toks__cap toks__cap--miss" style="flex:' + (n - br) + '">one changed token, and everything after it</span>' +
      '</span></div>';
  });

  /* ================= deck ================= */

  var stage = $('#stage');
  var railEl = $('#rail');
  var outline = $('#outline');
  var outlineGrid = $('#outline-grid');
  var elNum = $('#sec-num');
  var elName = $('#sec-name');
  var elChapter = $('#chapter');
  var elCount = $('#count');
  var elLive = $('#live');
  var btnPrev = $('#prev');
  var btnNext = $('#next');

  var sections = [];
  var slides = [];
  var index = -1;

  $$('.sec', stage).forEach(function (secEl, si) {
    var sec = {
      key: secEl.getAttribute('data-key'),
      name: secEl.getAttribute('data-name'),
      num: secEl.getAttribute('data-num') || '',
      doc: secEl.getAttribute('data-doc') || '',
      first: slides.length,
      count: 0
    };
    var chapter = '';
    $$('.slide', secEl).forEach(function (s) {
      if (s.hasAttribute('data-ch')) chapter = s.getAttribute('data-ch');
      var head = $('h1, h2', s);
      var title = head ? head.textContent.replace(/\s+/g, ' ').trim() : '';

      // Wrap the authored content so it can be centred and footed.
      var main = el('div', 'slide__main');
      while (s.firstChild) main.appendChild(s.firstChild);
      var inner = el('div', 'slide__in');
      inner.appendChild(main);
      var src = el('p', 'slide__src');
      src.textContent = s.getAttribute('data-doc') || sec.doc;
      inner.appendChild(src);
      s.appendChild(inner);

      s.hidden = true;
      s.id = 'slide-' + (slides.length + 1);
      s.setAttribute('role', 'group');
      s.setAttribute('aria-roledescription', 'slide');
      slides.push({ el: s, sec: si, k: sec.count, title: title, chapter: chapter });
      sec.count++;
    });
    sections.push(sec);
  });

  var total = slides.length;
  slides.forEach(function (s, i) {
    s.el.setAttribute('aria-label', 'Slide ' + (i + 1) + ' of ' + total + ': ' + s.title);
  });

  function mark(si) { return pad(si + 1); }

  /* ---------- rail ---------- */

  var railSegs = sections.map(function (sec, si) {
    var li = el('li');
    li.style.flexGrow = sec.count;
    if (si > 0 && sections[si - 1].doc !== sec.doc && sec.num) li.className = 'rail__gap';
    var b = el('button', 'rail__seg' + (sec.num ? ' rail__seg--spine' : ''),
      '<span class="rail__track"><span class="rail__fill"></span></span>' +
      '<span class="rail__lab"><span class="rail__num">' + esc(mark(si)) + '</span>' +
      '<span class="rail__name">' + esc(sec.name) + '</span>' +
      '<span class="rail__count"></span></span>');
    b.type = 'button';
    b.title = sec.name;
    b.setAttribute('data-sec', sec.key);
    b.addEventListener('click', function () { go(sec.first); });
    li.appendChild(b);
    railEl.appendChild(li);
    return b;
  });

  /* ---------- contents dialog ---------- */

  var outlineItems = [];
  sections.forEach(function (sec, si) {
    var wrap = el('section', 'outline__sec');
    wrap.setAttribute('data-sec', sec.key);
    var h = el('h3');
    h.innerHTML = '<span>' + esc(mark(si)) + '</span>' + esc(sec.name) + '<small>' + sec.count + ' slides</small>';
    var ol = el('ol');
    for (var i = sec.first; i < sec.first + sec.count; i++) {
      (function (n) {
        var li = el('li');
        var b = el('button', 'outline__item', '<span>' + (n + 1) + '</span><span>' + esc(slides[n].title) + '</span>');
        b.type = 'button';
        b.addEventListener('click', function () { outline.close(); go(n); });
        li.appendChild(b);
        ol.appendChild(li);
        outlineItems.push(b);
      })(i);
    }
    wrap.appendChild(h);
    wrap.appendChild(ol);
    outlineGrid.appendChild(wrap);
  });

  /* ---------- fit, show, navigate ---------- */

  // Grow the type while the slide has room (it is read off a shared screen),
  // shrink it a little when the slide would not fit. Below the floor the slide
  // scrolls. Phones always scroll at full size.
  var FIT_MIN = 0.76;
  var FIT_MAX = 1.16;

  function overflows(s) {
    if (s.scrollHeight > s.clientHeight + 1) return true;
    var inner = s.firstElementChild;
    return inner.scrollWidth > inner.clientWidth + 1;
  }

  function fit(s) {
    var f = 1;
    function set(v) { s.style.setProperty('--fit', v.toFixed(2)); }
    set(f);
    if (PHONE.matches) return;
    if (overflows(s)) {
      while (overflows(s) && f > FIT_MIN) { f = Math.max(FIT_MIN, f - 0.03); set(f); }
      return;
    }
    if (s.classList.contains('slide--title')) return;
    var cap = s.classList.contains('slide--lab') ? 1.08 : FIT_MAX;
    while (f + 0.04 <= cap) {
      set(f + 0.04);
      if (overflows(s)) { set(f); return; }
      f += 0.04;
    }
  }

  function go(i) {
    i = Math.max(0, Math.min(total - 1, i));
    if (i === index) return;
    var prev = slides[index];
    var s = slides[i];
    if (prev) {
      if (prev.el.contains(doc.activeElement)) stage.focus();
      prev.el.hidden = true;
      prev.el.classList.remove('is-active');
    }
    s.el.setAttribute('data-dir', i < index ? 'back' : 'fwd');
    s.el.hidden = false;
    s.el.classList.add('is-active');
    s.el.scrollTop = 0;
    index = i;
    fit(s.el);

    var sec = sections[s.sec];
    doc.body.setAttribute('data-sec', sec.key);
    elNum.textContent = mark(s.sec);
    elName.textContent = sec.name;
    elChapter.textContent = s.chapter;
    elCount.innerHTML = 'Slide <b>' + (i + 1) + '</b> of ' + total;
    elLive.textContent = sec.name + '. Slide ' + (i + 1) + ' of ' + total + '. ' + s.title;
    doc.title = (i + 1) + ' / ' + total + '  ' + s.title + '  |  Context research walkthrough';

    railSegs.forEach(function (b, si) {
      var c = sections[si];
      var done = si < s.sec ? 1 : si > s.sec ? 0 : (s.k + 1) / c.count;
      $('.rail__fill', b).style.width = (done * 100).toFixed(1) + '%';
      $('.rail__count', b).textContent = si === s.sec ? (s.k + 1) + ' / ' + c.count : String(c.count);
      if (si === s.sec) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current');
      b.setAttribute('aria-label', c.name + ', ' + c.count + ' slides');
    });

    outlineItems.forEach(function (b, n) {
      if (n === i) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current');
    });

    btnPrev.disabled = i === 0;
    btnNext.disabled = i === total - 1;

    try {
      history.replaceState(null, '', '#' + (i + 1));
    } catch (e) {
      /* some browsers refuse replaceState on file:// ; the deck works without it */
    }
  }

  function next() { go(index + 1); }
  function back() { go(index - 1); }

  function fromHash() {
    var n = parseInt(location.hash.replace(/^#/, ''), 10);
    return n >= 1 && n <= total ? n - 1 : 0;
  }

  function sectionStart(key) {
    for (var i = 0; i < sections.length; i++) if (sections[i].key === key) return sections[i].first;
    return -1;
  }

  btnPrev.addEventListener('click', back);
  btnNext.addEventListener('click', next);

  $$('[data-goto]').forEach(function (b) {
    b.addEventListener('click', function () {
      var n = sectionStart(b.getAttribute('data-goto'));
      if (n >= 0) go(n);
    });
  });

  $('#open-outline').addEventListener('click', openOutline);
  $('#close-outline').addEventListener('click', function () { outline.close(); });
  outline.addEventListener('click', function (e) { if (e.target === outline) outline.close(); });

  function openOutline() {
    if (outline.open || !outline.showModal) return;
    outline.showModal();
    var cur = outlineItems[index];
    if (cur) {
      cur.focus();
      cur.scrollIntoView({ block: 'center' });
    }
  }

  doc.addEventListener('keydown', function (e) {
    if (e.defaultPrevented || e.metaKey || e.ctrlKey || e.altKey) return;
    if (outline.open) return;
    var onControl = e.target && /^(BUTTON|A|INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName);
    var s = slides[index].el;
    var room;

    switch (e.key) {
      case 'ArrowRight':
      case 'PageDown':
        next();
        break;
      case 'ArrowLeft':
      case 'PageUp':
        back();
        break;
      case 'ArrowDown':
        // Scroll a long slide first; move on once its end is reached.
        room = s.scrollHeight - s.clientHeight - s.scrollTop;
        if (room > 2) s.scrollTop += Math.min(room, s.clientHeight * 0.6); else next();
        break;
      case 'ArrowUp':
        if (s.scrollTop > 2) s.scrollTop -= Math.min(s.scrollTop, s.clientHeight * 0.6); else back();
        break;
      case ' ':
      case 'Spacebar':
        if (onControl) return;
        if (e.shiftKey) back(); else next();
        break;
      case 'Home':
        go(0);
        break;
      case 'End':
        go(total - 1);
        break;
      case 'o':
      case 'O':
        openOutline();
        break;
      default:
        if (e.key === '0' && sections[9]) { go(sections[9].first); break; }
        if (/^[1-9]$/.test(e.key) && sections[+e.key - 1]) { go(sections[+e.key - 1].first); break; }
        return;
    }
    e.preventDefault();
  });

  // Swipe left / right on touch screens.
  var touch = null;
  stage.addEventListener('touchstart', function (e) {
    touch = e.touches.length === 1 ? { x: e.touches[0].clientX, y: e.touches[0].clientY } : null;
  }, { passive: true });
  stage.addEventListener('touchend', function (e) {
    if (!touch) return;
    var dx = e.changedTouches[0].clientX - touch.x;
    var dy = e.changedTouches[0].clientY - touch.y;
    touch = null;
    if (Math.abs(dx) > 60 && Math.abs(dx) > Math.abs(dy) * 1.6) {
      if (dx < 0) next(); else back();
    }
  }, { passive: true });

  var raf = 0;
  function refit() {
    cancelAnimationFrame(raf);
    raf = requestAnimationFrame(function () { if (slides[index]) fit(slides[index].el); });
  }
  window.addEventListener('resize', refit);
  window.addEventListener('load', refit);
  window.addEventListener('hashchange', function () { go(fromHash()); });

  /* ================= stage ladder (document 02's recommended approach) ================= */

  var STAGES = [
    ['Stage 0', 'Cache what is pasted now', 'hours'],
    ['Stage 1', 'Index plus on-demand scrolls', 'a day'],
    ['Stage 2', 'Consolidation while idle', 'a day or two'],
    ['Stage 3', 'SQLite FTS5 search', 'a day'],
    ['Stage 4', 'Hybrid semantic search, only if misses show up', 'days']
  ];

  $$('.ladder').forEach(function (box) {
    var at = +box.getAttribute('data-at');
    var ol = el('ol', 'ladder__steps');
    STAGES.forEach(function (st, n) {
      var li = el('li');
      var b = el('button', 'ladder__step',
        '<span class="ladder__n">' + st[0] + '</span><span class="ladder__t">' + st[1] + '</span><span class="ladder__d">' + st[2] + '</span>');
      b.type = 'button';
      if (n === at) b.setAttribute('aria-current', 'step');
      if (n < at) b.classList.add('is-done');
      b.addEventListener('click', function () {
        for (var i = 0; i < slides.length; i++) {
          if (slides[i].el.getAttribute('data-stage') === String(n)) { go(i); return; }
        }
      });
      li.appendChild(b);
      ol.appendChild(li);
    });
    box.appendChild(ol);
  });

  /* ================= interactive 1: cache prefix match ================= */

  function cacheLab(root) {
    if (!root) return;

    var MAX = 12; // the document's "twelve moves per request"
    var NAMES = {
      system: ['System prompt', 'soul + rules'],
      lists: ['Lists that can change', 'runes, spells, fires, Chronicle'],
      talk: ['The conversation', 'grows every move'],
      runes: ['Runes', 'sorted'],
      spells: ['Spells', ''],
      fires: ['Fires', ''],
      chron: ['Chronicle', '']
    };
    var STATUS = {
      read: ['Cache read', '0.1x or less'],
      write: ['Cache write', '1.25x'],
      full: ['Full price', '1x']
    };
    var s;

    root.innerHTML =
      '<div class="cl__top">' +
        '<div class="seg" role="group" aria-label="Prompt order">' +
          '<button type="button" data-layout="today">Gandalf today<small>clock first, one text block</small></button>' +
          '<button type="button" data-layout="stable">Stable prefix first<small>append-only turns, clock last</small></button>' +
        '</div>' +
        '<div class="cl__go">' +
          '<span class="cl__move"></span>' +
          '<button type="button" class="btn btn--go" data-act="send">Send next move</button>' +
          '<button type="button" class="btn" data-act="reset">Start over</button>' +
        '</div>' +
      '</div>' +
      '<div class="cl__rows">' +
        '<div class="cl__row cl__row--prev"><span class="cl__lab"></span><div class="cl__cells"></div></div>' +
        '<div class="cl__row cl__row--cur"><span class="cl__lab"></span><div class="cl__cells"></div></div>' +
      '</div>' +
      '<p class="cl__say" aria-live="polite"></p>' +
      '<div class="cl__foot">' +
        '<ul class="cl__key">' +
          '<li class="k-read"><b>Hit: cache read.</b> 0.1x of base input or less. Opus 5.5: 0.05x. DeepSeek: a hit costs about 2\u20133% of a miss.</li>' +
          '<li class="k-write"><b>Cache write.</b> 1.25x base input (Anthropic, 5-minute TTL).</li>' +
          '<li class="k-full"><b>Miss: full price.</b> 1x. Hatching marks text that did not change but missed anyway.</li>' +
          '<li class="k-edit"><b>Click a block</b> to change it, then send the next move. The clock changes on its own.</li>' +
        '</ul>' +
        '<div class="cl__hist"><span>Share of blocks read from cache, move by move</span><ol></ol></div>' +
      '</div>';

    var layoutBtns = $$('[data-layout]', root);
    var btnSend = $('[data-act="send"]', root);
    var btnReset = $('[data-act="reset"]', root);
    var elMove = $('.cl__move', root);
    var rowPrev = $('.cl__row--prev', root);
    var rowCur = $('.cl__row--cur', root);
    var elSay = $('.cl__say', root);
    var elHist = $('.cl__hist ol', root);

    function rev(id) { return s.rev[id] || 0; }

    // The blocks of request number `move`, in the order the prompt is rendered.
    function request(move) {
      var cells = [];
      function add(id, o) {
        o = o || {};
        o.id = id;
        if (!o.sig) o.sig = id + '#' + rev(id);
        cells.push(o);
      }
      add('system');
      if (s.layout === 'today') {
        add('now', { sig: 'now@' + move, clock: true, blob: true, move: move });
        add('lists', { blob: true });
        add('talk', { sig: 'talk@' + move, blob: true });
      } else {
        add('runes');
        add('spells');
        add('fires');
        add('chron');
        for (var t = 1; t <= move; t++) add('turn' + t, { turn: t });
        add('now', { sig: 'now@' + move, clock: true, move: move });
      }
      return cells;
    }

    // A block is read only while every block before it matched byte for byte.
    function judge(cur, prev, edited) {
      var broke = false;
      var known = {};
      (prev || []).forEach(function (p) { known[p.sig] = true; });
      cur.forEach(function (c, i) {
        var p = prev && prev[i];
        c.edited = !!edited[c.id];
        if (!broke && p && p.sig === c.sig) {
          c.st = 'read';
          return;
        }
        if (!broke) { broke = true; c.first = !!prev; }
        c.same = !!known[c.sig];
        if (s.layout === 'today') c.st = c.id === 'system' ? 'write' : 'full';
        else c.st = c.clock ? 'full' : 'write';
      });
    }

    function label(c) {
      if (c.clock) return ['Now: 12:' + pad(c.move), 'the clock'];
      if (c.turn) return ['T' + c.turn, 'Turn ' + c.turn];
      return NAMES[c.id];
    }

    function cellHTML(c, k, live) {
      var nm = label(c);
      var cls = 'cc' + (c.turn ? ' cc--turn' : '') + (c.clock ? ' cc--clock' : '');
      var st = '';
      var tip = c.turn ? nm[1] : nm[0];
      if (live) {
        cls += ' cc--' + c.st + (c.first ? ' is-first' : '') + (c.same && c.st !== 'read' ? ' is-same' : '') +
          (c.edited ? ' is-edited' : '') + (s.dirty[c.id] ? ' is-dirty' : '');
        st = '<span class="cc__st"><b>' + STATUS[c.st][0] + '</b> ' + STATUS[c.st][1] +
          (c.same && c.st !== 'read' ? '<em>text unchanged</em>' : '') + '</span>';
        tip += ': ' + STATUS[c.st][0].toLowerCase() + ', ' + STATUS[c.st][1] +
          (c.same && c.st !== 'read' ? ' (text unchanged)' : '');
      }
      var body = '<span class="cc__n">' + esc(nm[0]) + '</span>' +
        (!c.turn && nm[1] ? '<span class="cc__s">' + esc(nm[1]) + '</span>' : '') + st;
      if (live && !c.clock && s.move < MAX) {
        return '<button type="button" class="' + cls + '" style="--k:' + k + '" data-id="' + c.id + '" aria-pressed="' +
          (s.dirty[c.id] ? 'true' : 'false') + '" title="' + esc(tip) + '. Click to change it before the next move.">' + body + '</button>';
      }
      return '<span class="' + cls + '" style="--k:' + k + '" title="' + esc(tip) + '">' + body + '</span>';
    }

    function rowHTML(cells, live) {
      var out = '';
      var open = false;
      cells.forEach(function (c, k) {
        if (c.blob && !open) {
          out += '<span class="cl__blob"><span class="cl__blobl">one user text block, rebuilt on every move</span>';
          open = true;
        }
        out += cellHTML(c, k, live);
      });
      if (open) out += '</span>';
      return out;
    }

    function say() {
      var cur = s.cur;
      var first = null;
      var after = 0;
      cur.forEach(function (c) {
        if (c.first) first = c; else if (first && c.same) after++;
      });
      if (!s.prev) {
        return s.layout === 'today'
          ? '<b>Move 1.</b> Nothing is cached yet. Send the next move and watch what a second request can reuse.'
          : '<b>Move 1.</b> Nothing is cached yet, so the stable blocks are written once. Send the next move and watch what a second request can reuse.';
      }
      if (!first) return 'Every block matched.';
      if (first.edited && first.turn) {
        return '<b>An earlier turn was rewritten.</b> Append new turns and never rewrite earlier ones: one changed token invalidates everything after it.';
      }
      if (first.edited) {
        return '<b>' + esc(label(first)[0]) + ' changed.</b> One changed token invalidates everything after it' +
          (after ? ': ' + after + ' block' + (after === 1 ? '' : 's') + ' whose text did not change miss' + (after === 1 ? 'es' : '') + ' too' : '') + '.' +
          (first.id === 'runes' ? ' Changing tool definitions invalidates everything.' : '');
      }
      if (s.layout === 'today') {
        return '<b>The clock changed, and it sits at the very top of the user message.</b> Every token after it misses, even the lists whose text is the same. Nothing after the system prompt can ever be reused.';
      }
      return '<b>Everything up to the end of the previous conversation is byte-identical,</b> so it is read from cache. Only the new turn is added to the end. The clock comes last, where it invalidates nothing.';
    }

    function render() {
      setPressed(layoutBtns, function (b) { return b.getAttribute('data-layout') === s.layout; });
      elMove.textContent = 'Move ' + s.move + ' of ' + MAX;
      btnSend.disabled = s.move >= MAX;
      btnSend.textContent = s.move >= MAX ? 'Twelve moves sent' : 'Send next move';

      $('.cl__lab', rowPrev).textContent = s.prev ? 'Move ' + (s.move - 1) + ', in the cache' : 'In the cache';
      $('.cl__cells', rowPrev).innerHTML = s.prev
        ? rowHTML(s.prev, false)
        : '<span class="cl__empty">Empty. No earlier request to match against.</span>';
      $('.cl__lab', rowCur).textContent = 'Move ' + s.move + ', being sent';
      var cells = $('.cl__cells', rowCur);
      cells.innerHTML = rowHTML(s.cur, true);

      // Flag sits to the left of the cut when the cut is near the right edge.
      var firstAt = -1;
      s.cur.forEach(function (c, i) { if (c.first) firstAt = i; });
      var firstEl = $('.is-first', cells);
      if (firstEl && firstAt > s.cur.length * 0.55) firstEl.classList.add('is-first--r');

      elSay.innerHTML = say();

      var dots = '';
      for (var i = 0; i < MAX; i++) {
        var h = s.hist[i];
        dots += h == null
          ? '<li></li>'
          : '<li class="is-sent" style="--p:' + Math.round(h[0] / h[1] * 100) + '%" title="Move ' + (i + 1) + ': ' + h[0] + ' of ' + h[1] + ' blocks read from cache"></li>';
      }
      elHist.innerHTML = dots;

      // Colour the row one block at a time, left to right, like the provider's prefix check.
      cells.classList.remove('is-judged');
      if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
        cells.classList.add('is-judged');
      } else {
        requestAnimationFrame(function () {
          requestAnimationFrame(function () { cells.classList.add('is-judged'); });
        });
      }
    }

    function send() {
      if (s.move >= MAX) return;
      var edited = s.dirty;
      Object.keys(edited).forEach(function (id) { s.rev[id] = rev(id) + 1; });
      s.dirty = {};
      s.prev = s.cur;
      s.move++;
      s.cur = request(s.move);
      judge(s.cur, s.prev, edited);
      s.hist.push([s.cur.filter(function (c) { return c.st === 'read'; }).length, s.cur.length]);
      render();
    }

    function reset(layout) {
      s = { layout: layout, move: 0, rev: {}, dirty: {}, prev: null, cur: null, hist: [] };
      send();
    }

    layoutBtns.forEach(function (b) {
      b.addEventListener('click', function () { reset(b.getAttribute('data-layout')); });
    });
    btnSend.addEventListener('click', send);
    btnReset.addEventListener('click', function () { reset(s.layout); });
    rowCur.addEventListener('click', function (e) {
      var b = e.target.closest ? e.target.closest('button.cc') : null;
      if (!b) return;
      var id = b.getAttribute('data-id');
      if (s.dirty[id]) delete s.dirty[id]; else s.dirty[id] = true;
      b.classList.toggle('is-dirty', !!s.dirty[id]);
      b.setAttribute('aria-pressed', s.dirty[id] ? 'true' : 'false');
      refit();
    });

    reset('today');
  }

  /* ================= interactive 2: compaction ================= */

  function compactLab(root) {
    if (!root) return;

    // Relative sizes only. The rows are placeholders; no token counts are implied.
    var W = { user: 1, asst: 2, file: 3, log: 5, page: 6, doc: 6, sum: 3, stub: 0.5 };
    var CAP = 70;
    var NEAR = 0.85;
    var KIND = {
      user: ['User', 'Message'],
      asst: ['Assistant', 'Decisions and actions'],
      file: ['Tool', 'File read'],
      log: ['Tool', 'Tool output, redundant'],
      page: ['Tool', 'Web page body'],
      doc: ['Tool', 'Document body']
    };
    var SCRIPT = [
      [['user'], ['file', 'src/app.py'], ['asst']],
      [['user'], ['log'], ['file', 'src/db.py'], ['asst']],
      [['user'], ['page', 'https://docs.example/api'], ['asst']],
      [['user'], ['doc', 'specs/design.pdf'], ['file', 'src/api.py'], ['asst']],
      [['user'], ['log'], ['file', 'src/auth.py'], ['asst']],
      [['user'], ['page', 'https://example.com/changelog'], ['file', 'src/ui.js'], ['file', 'tests/test_api.py'], ['asst']]
    ];

    function lastTurn(items) {
      return items.reduce(function (m, it) { return Math.max(m, it.t); }, 0);
    }

    // Each plan gives every transcript row a fate, using the document's own
    // "what is kept" column: keep, fold (replaced by the summary), drop, stub.
    var METHODS = [
      {
        tab: 'Claude Code',
        who: 'Claude Code auto-compact',
        line: 'auto-compact window',
        trigger: 'Context nears the configurable auto-compact window. <code>/compact &lt;focus&gt;</code> runs it by hand. CLAUDE.md can hold \u201ccompact instructions\u201d.',
        kept: 'A summary of architectural decisions, unresolved bugs and implementation details, plus the five most recently accessed files. Redundant tool output is dropped.',
        plan: function (items) {
          var files = [];
          items.forEach(function (it, i) { if (it.k === 'file') files.push(i); });
          var keep = {};
          files.slice(-5).forEach(function (i) { keep[i] = true; });
          return {
            head: ['Summary', 'Architectural decisions, unresolved bugs, implementation details'],
            fates: items.map(function (it, i) {
              if (keep[i]) return ['keep', 'kept: one of the five most recent files'];
              if (it.k === 'log') return ['drop', 'dropped: redundant tool output'];
              return ['fold', 'replaced by the summary'];
            })
          };
        }
      },
      {
        tab: 'Anthropic',
        who: 'Anthropic server-side compaction (beta)',
        line: 'token threshold',
        trigger: 'On demand (<code>compact-2026-09-04</code>, recommended) or at a token threshold (the skill reference gives a 150K default for the threshold variant).',
        kept: 'Claude writes a summary block that replaces the older turns. Options keep recent turns word for word, run in the background, or use a custom summary prompt.',
        plan: function (items) {
          var from = lastTurn(items) - 1;
          return {
            head: ['Summary block', 'Written by Claude. Replaces the older turns'],
            fates: items.map(function (it) {
              return it.t >= from && it.t > 0
                ? ['keep', 'kept word for word (option)']
                : ['fold', 'replaced by the summary block'];
            })
          };
        }
      },
      {
        tab: 'OpenAI',
        who: 'OpenAI',
        line: 'compact_threshold',
        trigger: '<code>context_management</code> with <code>compact_threshold</code> on <code>/responses</code>, or the stateless <code>/responses/compact</code> endpoint.',
        kept: 'An encrypted, opaque compaction item that carries state and reasoning, plus some retained recent items. Pass it back unmodified.',
        plan: function (items) {
          var from = lastTurn(items);
          return {
            head: ['Compaction item', 'Encrypted and opaque. Carries state and reasoning. Pass it back unmodified'],
            fates: items.map(function (it) {
              return it.t >= from && it.t > 0
                ? ['keep', 'retained recent item']
                : ['fold', 'inside the opaque item'];
            })
          };
        }
      },
      {
        tab: 'Cognition',
        who: 'Cognition (Devin)',
        line: 'context limit',
        trigger: 'Long histories.',
        kept: 'A separate model, fine-tuned and smaller, condenses actions and decisions. They say it only delays the context limit and is hard to get right.',
        plan: function (items) {
          return {
            head: ['Condensed', 'Actions and decisions, written by a separate, smaller model'],
            fates: items.map(function () { return ['fold', 'condensed']; })
          };
        }
      },
      {
        tab: 'Manus',
        who: 'Manus',
        line: 'context limit',
        trigger: 'Large observations.',
        kept: '\u201cRestorable\u201d compression: drop a page\u2019s body but keep its URL, drop a document but keep its path.',
        plan: function (items) {
          return {
            head: null,
            fates: items.map(function (it) {
              if (it.k === 'page') return ['stub', 'body dropped, URL kept'];
              if (it.k === 'doc') return ['stub', 'document dropped, path kept'];
              return ['keep', 'kept'];
            })
          };
        }
      }
    ];

    var s;

    root.innerHTML =
      '<div class="cp__top">' +
        '<div class="seg seg--tabs" role="group" aria-label="Whose compaction">' +
          METHODS.map(function (m, i) { return '<button type="button" data-m="' + i + '">' + m.tab + '</button>'; }).join('') +
        '</div>' +
        '<div class="cp__ctl">' +
          '<button type="button" class="btn" data-act="add">Add a turn</button>' +
          '<button type="button" class="btn btn--go" data-act="compact">Compact</button>' +
          '<div class="seg seg--mini" role="group" aria-label="Show" hidden>' +
            '<button type="button" data-view="mark">Before</button><button type="button" data-view="after">After</button>' +
          '</div>' +
          '<button type="button" class="btn btn--quiet" data-act="reset">Start over</button>' +
        '</div>' +
      '</div>' +
      '<div class="cp__body">' +
        '<div class="cp__left">' +
          '<div class="cp__meter"><span class="cp__mlab">Context</span>' +
            '<div class="meter"><i class="meter__ghost"></i><i class="meter__fill"></i><span class="meter__line"><em></em></span></div></div>' +
          '<ol class="cp__list" tabindex="0" aria-label="Transcript"></ol>' +
        '</div>' +
        '<div class="cp__right">' +
          '<h3 class="cp__who"></h3>' +
          '<dl class="cp__doc"><dt>Trigger</dt><dd class="cp__trigger"></dd><dt>What is kept</dt><dd class="cp__kept"></dd></dl>' +
          '<p class="cp__say" aria-live="polite"></p>' +
          '<p class="cp__fine">Rows are placeholders. Lengths show bulk, not measured token counts. \u201cTrigger\u201d and \u201cWhat is kept\u201d are quoted from the document\u2019s table.</p>' +
        '</div>' +
      '</div>';

    var tabs = $$('[data-m]', root);
    var btnAdd = $('[data-act="add"]', root);
    var btnCompact = $('[data-act="compact"]', root);
    var btnReset = $('[data-act="reset"]', root);
    var viewSeg = $('.seg--mini', root);
    var viewBtns = $$('[data-view]', root);
    var list = $('.cp__list', root);
    var meter = $('.meter', root);
    var timer = 0;

    function weight(items) {
      return items.reduce(function (sum, it) { return sum + W[it.k]; }, 0);
    }

    // What the transcript holds once the current plan has been applied.
    function compacted() {
      var out = [];
      if (s.plan.head) out.push({ k: 'sum', t: 0, kind: s.plan.head[0], text: s.plan.head[1] });
      s.items.forEach(function (it, i) {
        var f = s.plan.fates[i][0];
        if (f === 'keep') out.push(it);
        else if (f === 'stub') out.push({ k: 'stub', t: it.t, kind: 'Tool', text: it.k === 'page' ? 'Web page: URL only' : 'Document: path only', ref: it.ref });
      });
      return out;
    }

    function commit() {
      clearTimeout(timer);
      s.items = compacted();
      s.items.forEach(function (it) { it.fresh = false; });
      s.plan = null;
      s.view = 'live';
    }

    function addTurn(quiet) {
      if (s.view !== 'live') commit();
      s.items.forEach(function (it) { it.fresh = false; });
      var spec = SCRIPT[s.turn % SCRIPT.length];
      s.turn++;
      spec.forEach(function (x) { s.items.push({ k: x[0], ref: x[1] || '', t: s.turn, fresh: !quiet }); });
    }

    function rowHTML(it, fate) {
      var kind = it.kind || KIND[it.k][0];
      var text = it.text || KIND[it.k][1];
      return '<li class="tr tr--' + it.k + (fate ? ' is-' + fate[0] : '') + (it.fresh ? ' is-new' : '') + '" style="--w:' + W[it.k] + '">' +
        '<span class="tr__k">' + esc(kind) + '</span>' +
        '<span class="tr__t">' + esc(text) + (it.ref ? ' <code>' + esc(it.ref) + '</code>' : '') + '</span>' +
        '<span class="tr__bar"><i></i></span>' +
        (fate ? '<span class="tr__fate">' + esc(fate[1]) + '</span>' : '') +
        '</li>';
    }

    function render() {
      var html = '';
      if (s.view === 'after') {
        html = compacted().map(function (it) { return rowHTML(it, null); }).join('');
      } else {
        if (s.plan && s.plan.head) {
          html += '<li class="tr tr--sum tr--head" style="--w:' + W.sum + '"><span class="tr__k">' + esc(s.plan.head[0]) + '</span>' +
            '<span class="tr__t">' + esc(s.plan.head[1]) + '</span><span class="tr__bar"><i></i></span><span class="tr__fate">new</span></li>';
        }
        s.items.forEach(function (it, i) { html += rowHTML(it, s.plan ? s.plan.fates[i] : null); });
      }
      list.innerHTML = html;
      update();
    }

    function update() {
      var m = METHODS[s.m];
      var before = weight(s.items);
      var after = s.plan ? weight(compacted()) : before;
      var now = s.view === 'after' ? after : before;
      var near = before / CAP >= NEAR;

      root.setAttribute('data-view', s.view);
      setPressed(tabs, function (b) { return +b.getAttribute('data-m') === s.m; });
      setPressed(viewBtns, function (b) { return b.getAttribute('data-view') === s.view; });
      viewSeg.hidden = s.view === 'live';
      btnCompact.hidden = s.view !== 'live';
      btnCompact.disabled = s.items.length < 4;
      btnCompact.classList.toggle('is-urgent', s.view === 'live' && near);
      btnAdd.disabled = s.view === 'live' && near;

      meter.style.setProperty('--p', Math.min(100, now / CAP * 100).toFixed(1) + '%');
      meter.style.setProperty('--g', (s.view === 'after' ? Math.min(100, before / CAP * 100) : 0).toFixed(1) + '%');
      meter.classList.toggle('is-near', s.view !== 'after' && near);
      $('.meter__line em', root).textContent = m.line;

      $('.cp__who', root).textContent = m.who;
      $('.cp__trigger', root).innerHTML = m.trigger;
      $('.cp__kept', root).innerHTML = m.kept;

      var say;
      if (s.view === 'live') {
        say = near
          ? '<b>Context is near the ' + esc(m.line) + '.</b> Compact to see what this method keeps.'
          : 'The transcript grows with every turn. Add turns until it nears the limit, or compact now.';
      } else {
        var n = { keep: 0, fold: 0, drop: 0, stub: 0 };
        s.plan.fates.forEach(function (f) { n[f[0]]++; });
        var parts = [];
        if (n.keep) parts.push(n.keep + ' kept');
        if (n.fold) parts.push(n.fold + (s.m === 3 ? ' condensed' : ' replaced by the ' + (s.m === 2 ? 'compaction item' : 'summary')));
        if (n.drop) parts.push(n.drop + ' dropped');
        if (n.stub) parts.push(n.stub + ' reduced to a URL or path');
        say = '<b>' + (s.view === 'mark' ? 'Before: ' : 'After: ') + parts.join(', ') + '.</b> ' +
          (s.m === 4
            ? 'Restorable: each dropped body can be fetched again from the URL or path that stayed.'
            : 'Compaction is itself a large request (it reads everything it summarizes), and it resets the cache prefix.');
        if (s.m === 1) say += ' The document lists word-for-word recent turns as an option. Shown here: the last two turns.';
        if (s.m === 2) say += ' The document says \u201csome\u201d retained recent items. Shown here: the latest turn.';
        if (s.m === 3) say += ' The document says this only delays the context limit, and is hard to get right.';
      }
      $('.cp__say', root).innerHTML = say;
      refit();
    }

    function setView(v) {
      clearTimeout(timer);
      s.view = v;
      render();
      if (v === 'after') list.scrollTop = 0;
    }

    function compact() {
      if (s.items.length < 4) return;
      s.items.forEach(function (it) { it.fresh = false; });
      s.plan = METHODS[s.m].plan(s.items);
      s.view = 'mark';
      render();
      // Show the marks for a beat, then collapse to what is left.
      if (!window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
        timer = setTimeout(function () { setView('after'); }, 1600);
      }
    }

    function reset() {
      clearTimeout(timer);
      s = { m: s ? s.m : 0, items: [], turn: 0, view: 'live', plan: null };
      addTurn(true);
      addTurn(true);
      addTurn(true);
      render();
      list.scrollTop = list.scrollHeight;
    }

    tabs.forEach(function (b) {
      b.addEventListener('click', function () {
        s.m = +b.getAttribute('data-m');
        if (s.view === 'live') { update(); return; }
        // Same transcript, different method: re-mark it.
        clearTimeout(timer);
        s.plan = METHODS[s.m].plan(s.items);
        render();
      });
    });
    btnAdd.addEventListener('click', function () {
      addTurn(false);
      render();
      list.scrollTop = list.scrollHeight;
    });
    btnCompact.addEventListener('click', compact);
    btnReset.addEventListener('click', reset);
    viewBtns.forEach(function (b) {
      b.addEventListener('click', function () { setView(b.getAttribute('data-view')); });
    });

    reset();
  }

  /* ================= interactive 3: agentic search vs embedding RAG ================= */

  function searchLab(root) {
    if (!root) return;

    var MODES = {
      agentic: {
        name: 'Agentic search',
        sub: 'grep, glob, read',
        lanes: [
          ['Per question', [
            ['q', 'Question', ''],
            ['pick', 'Model picks words, names, paths', 'fetch by identifier'],
            ['tools', 'grep \u00b7 glob \u00b7 read', 'tool calls'],
            ['files', 'The files themselves', 'no index, no copy'],
            ['ans', 'Answer', '']
          ]]
        ],
        idle: '<b>Agentic search.</b> Cost: more tool calls and latency per question. Infra and privacy: none; no copies of data.'
      },
      rag: {
        name: 'Embedding RAG',
        sub: 'vector index',
        lanes: [
          ['Ahead of time', [
            ['src', 'Files', ''],
            ['chunk', 'Chunk', ''],
            ['embed', 'Embed', 'upfront embedding'],
            ['index', 'Vector index', 'extra store, model, sync']
          ]],
          ['Per question', [
            ['q', 'Question', ''],
            ['qe', 'Embed the question', ''],
            ['rank', 'Rank the nearest chunks', 'cheap queries'],
            ['top', 'Top chunks into context', ''],
            ['ans', 'Answer', '']
          ]]
        ],
        idle: '<b>Embedding RAG.</b> Cost: upfront embedding; cheap queries. Infra and privacy: extra store, model, sync; embeddings leak meaning.'
      }
    };

    // Rows of the document's table. Tone is set only where the document itself
    // says "very good", "good" or "weak".
    var ROWS = [
      ['Freshness', 'Always current; reads the files', 'Index can go stale; needs re-embedding on change', 'changed', '', ''],
      ['Exact terms (names, ids, dates)', 'Very good', 'Weak unless paired with BM25', 'exact', 'good', 'weak'],
      ['Paraphrase, concepts (\u201cmy health stuff\u201d)', 'Weak; model must guess words', 'Good', 'para', 'weak', 'good'],
      ['Cost', 'More tool calls and latency per question', 'Upfront embedding; cheap queries', '', '', ''],
      ['Infra and privacy', 'None; no copies of data', 'Extra store, model, sync; embeddings leak meaning', '', '', ''],
      ['Scale', 'Fine to tens of thousands of files', 'Needed when the corpus is far bigger than context', '', '', '']
    ];

    var CASES = {
      exact: ['An exact term', 'names, ids, dates'],
      para: ['A paraphrase', '\u201cmy health stuff\u201d'],
      changed: ['A file just changed', 'freshness']
    };

    // Where each case lands in the pipeline, and the document's verdict.
    var HIT = {
      agentic: {
        exact: ['tools', 'good', '<b>Exact terms: very good.</b> grep finds the name, id or date as written.'],
        para: ['pick', 'weak', '<b>Paraphrase and concepts: weak.</b> The model must guess words that appear in the files.'],
        changed: ['files', 'good', '<b>Freshness: always current.</b> It reads the files, so there is nothing to go stale.']
      },
      rag: {
        exact: ['rank', 'weak', '<b>Exact terms: weak unless paired with BM25.</b>'],
        para: ['rank', 'good', '<b>Paraphrase and concepts: good.</b> Embeddings catch meaning.'],
        changed: ['index', 'weak', '<b>Freshness: the index can go stale.</b> It needs re-embedding on change.']
      }
    };

    var s = { mode: 'agentic', kase: '' };

    root.innerHTML =
      '<div class="sl__top">' +
        '<div class="seg" role="group" aria-label="Retrieval approach">' +
          Object.keys(MODES).map(function (k) {
            return '<button type="button" data-mode="' + k + '">' + MODES[k].name + '<small>' + MODES[k].sub + '</small></button>';
          }).join('') +
        '</div>' +
        '<div class="sl__cases" role="group" aria-label="Try a case"><span>Try</span>' +
          Object.keys(CASES).map(function (k) {
            return '<button type="button" class="chipbtn" data-case="' + k + '">' + CASES[k][0] + '<small>' + CASES[k][1] + '</small></button>';
          }).join('') +
        '</div>' +
      '</div>' +
      '<div class="sl__pipe"></div>' +
      '<p class="sl__say" aria-live="polite"></p>' +
      '<table class="sl__tbl"><thead><tr><th scope="col"><span class="sr-only">Tradeoff</span></th>' +
        '<th scope="col" data-col="agentic">Agentic search <small>(grep, glob, read)</small></th>' +
        '<th scope="col" data-col="rag">Embedding RAG <small>(vector index)</small></th></tr></thead><tbody>' +
        ROWS.map(function (r) {
          return '<tr data-case="' + r[3] + '"><th scope="row">' + r[0] + '</th>' +
            '<td data-col="agentic" data-label="Agentic search"' + (r[4] ? ' data-tone="' + r[4] + '"' : '') + '>' + r[1] + '</td>' +
            '<td data-col="rag" data-label="Embedding RAG"' + (r[5] ? ' data-tone="' + r[5] + '"' : '') + '>' + r[2] + '</td></tr>';
        }).join('') +
      '</tbody></table>';

    var modeBtns = $$('[data-mode]', root);
    var caseBtns = $$('button[data-case]', root);
    var pipe = $('.sl__pipe', root);

    function render() {
      var m = MODES[s.mode];
      var hit = s.kase ? HIT[s.mode][s.kase] : null;
      var k = 0;

      root.setAttribute('data-mode', s.mode);
      root.setAttribute('data-case', s.kase);
      setPressed(modeBtns, function (b) { return b.getAttribute('data-mode') === s.mode; });
      setPressed(caseBtns, function (b) { return b.getAttribute('data-case') === s.kase; });

      pipe.innerHTML = m.lanes.map(function (lane) {
        return '<div class="lane"><span class="lane__l">' + lane[0] + '</span><ol class="lane__n">' +
          lane[1].map(function (n) {
            var on = hit && hit[0] === n[0];
            return '<li class="node' + (on ? ' node--' + hit[1] : '') + '" style="--k:' + (k++) + '">' +
              '<b>' + n[1] + '</b>' + (n[2] ? '<small>' + n[2] + '</small>' : '') + '</li>';
          }).join('') + '</ol></div>';
      }).join('');
      replay(pipe, 'is-run');

      var sayEl = $('.sl__say', root);
      sayEl.innerHTML = hit ? hit[2] : m.idle;
      sayEl.setAttribute('data-tone', hit ? hit[1] : '');

      $$('[data-col]', root).forEach(function (c) {
        c.classList.toggle('is-on', c.getAttribute('data-col') === s.mode);
      });
      $$('tbody tr', root).forEach(function (tr) {
        tr.classList.toggle('is-case', !!s.kase && tr.getAttribute('data-case') === s.kase);
      });
      refit();
    }

    modeBtns.forEach(function (b) {
      b.addEventListener('click', function () { s.mode = b.getAttribute('data-mode'); render(); });
    });
    caseBtns.forEach(function (b) {
      b.addEventListener('click', function () {
        var c = b.getAttribute('data-case');
        s.kase = s.kase === c ? '' : c;
        render();
      });
    });

    render();
  }

  cacheLab($('#cachelab'));
  compactLab($('#compactlab'));
  searchLab($('#searchlab'));

  go(fromHash());
})();
