/* walkthrough.js
   The slide engine. Turns the <section class="slide"> elements in walkthrough.html into a
   deck: fit, rail, contents, keys, swipe. The interactive figures are in labs.js and their
   data in data.js. No dependencies, no build step. */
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

  /* ================= small decorations ================= */

  var EVIDENCE = {
    'vendor': 'A company describing its own product, or a customer story.',
    'secondary': 'Press or a database summarising a document the researchers did not read.',
    'abstract only': 'Only the paper\u2019s abstract was read.',
    'unverified': 'Seen only in a search-result summary.',
    'illustrative': 'The source marks some of its own figures as illustrative.',
    'our arithmetic': 'Worked out in the research notes from published formulas, not quoted from a source.',
    'inference': 'The researchers\u2019 own reading, not a claim made by a source.',
    'measured here': 'Measured for this deck on 24 December 2026 with a scripted mind, at no cost.'
  };
  $$('i.ev').forEach(function (m) { m.title = EVIDENCE[m.textContent.trim()] || ''; });

  // Phone layout turns table rows into cards; each cell needs its column name.
  $$('table.tbl').forEach(function (t) {
    var heads = $$('thead th', t).map(function (th) { return th.textContent.trim(); });
    $$('tbody tr', t).forEach(function (tr) {
      $$('td', tr).forEach(function (td, i) { td.setAttribute('data-label', heads[i] || ''); });
    });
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
    h.innerHTML = '<span>' + esc(mark(si)) + '</span>' + esc(sec.name) + '<small>' + sec.count + (sec.count === 1 ? ' slide' : ' slides') + '</small>';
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
    doc.title = (i + 1) + ' / ' + total + '  ' + s.title + '  |  Agentic evals walkthrough';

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

  // labs.js fills its figures while the page is still loading; the first slide shows after that.
  window.Deck = { $: $, $$: $$, el: el, esc: esc, setPressed: setPressed };
  doc.addEventListener('DOMContentLoaded', function () { go(fromHash()); });
})();
