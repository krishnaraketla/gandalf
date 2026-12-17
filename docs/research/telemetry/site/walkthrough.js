/* walkthrough.js
   Builds the slide deck from the <script type="text/x-deck"> blocks in
   walkthrough.html and wires up navigation. No dependencies, no build step. */
(function () {
  'use strict';

  var CAVEAT = /unverified|Confirm on the/i;
  var PHONE = window.matchMedia('(max-width: 760px)');

  /* ---------- inline text ---------- */

  function esc(s) {
    return s
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  // Let long dotted identifiers wrap at their separators instead of mid-word.
  function breakable(s) {
    return s.replace(/([^\s._\/,])([._\/,])(?=[\w{])/g, '$1$2<wbr>');
  }

  function plain(s) {
    return s.replace(/[`*]/g, '');
  }

  function inline(src) {
    var codes = [];
    var s = src.replace(/`([^`]+)`/g, function (_, c) {
      codes.push(c);
      return '\u0001' + (codes.length - 1) + '\u0002';
    });
    s = esc(s);
    s = s.replace(/\*\*(.+?)\*\*/g, function (_, t) {
      return '<strong' + (CAVEAT.test(t) ? ' class="caveat"' : '') + '>' + t + '</strong>';
    });
    s = s.replace(/\*(\S(?:[^*]*?\S)?)\*/g, function (_, t) {
      return '<em' + (CAVEAT.test(t) ? ' class="caveat"' : '') + '>' + t + '</em>';
    });
    return s.replace(/\u0001(\d+)\u0002/g, function (_, i) {
      return '<code>' + breakable(esc(codes[+i])) + '</code>';
    });
  }

  function pair(line) {
    var m = line.match(/^(.*?)\s+::\s*(.*)$/);
    return m ? [m[1].trim(), m[2].trim()] : ['', line.trim()];
  }

  /* ---------- fenced blocks ---------- */

  function renderTree(lines, isPlain) {
    var root = { children: [] };
    var stack = [{ depth: -1, node: root }];
    lines.forEach(function (l) {
      if (!l.trim()) return;
      var depth = Math.floor(l.match(/^ */)[0].length / 2);
      var parts = l.trim().split(/\s+\|\s+/);
      var node = { name: parts[0], note: parts[1] || '', badge: parts[2] || '', children: [] };
      while (stack[stack.length - 1].depth >= depth) stack.pop();
      stack[stack.length - 1].node.children.push(node);
      stack.push({ depth: depth, node: node });
    });
    function ul(nodes, top) {
      return '<ul' + (top ? ' class="tree' + (isPlain ? ' tree--plain' : '') + '"' : '') + '>' +
        nodes.map(function (n) {
          var name = isPlain
            ? '<span class="tree__name">' + inline(n.name) + '</span>'
            : '<code class="tree__name">' + breakable(esc(n.name)) + '</code>';
          return '<li><div class="tree__node">' + name +
            (n.badge ? '<span class="tree__badge">' + esc(n.badge) + '</span>' : '') +
            (n.note ? '<span class="tree__note">' + inline(n.note) + '</span>' : '') +
            '</div>' + (n.children.length ? ul(n.children, false) : '') + '</li>';
        }).join('') + '</ul>';
    }
    return ul(root.children, true);
  }

  // "Label :: body" lines become a list of labelled boxes (tiles or flow steps).
  function renderLabelled(lines, tag, listClass, prefix, cols) {
    var style = cols ? ' style="--cols:' + parseInt(cols, 10) + '"' : '';
    return '<' + tag + ' class="' + listClass + '"' + style + '>' +
      lines.filter(function (l) { return l.trim(); }).map(function (l) {
        var p = pair(l);
        return '<li class="' + prefix + '">' +
          (p[0] ? '<span class="' + prefix + '__label">' + inline(p[0]) + '</span>' : '') +
          (p[1] ? '<span class="' + prefix + '__body">' + inline(p[1]) + '</span>' : '') +
          '</li>';
      }).join('') + '</' + tag + '>';
  }

  function renderKv(lines) {
    return '<dl class="kv">' + lines.filter(function (l) { return l.trim(); }).map(function (l) {
      var p = pair(l);
      return '<dt>' + inline(p[0]) + '</dt><dd>' + inline(p[1]) + '</dd>';
    }).join('') + '</dl>';
  }

  function renderChips(lines) {
    return '<ul class="chips">' + lines.filter(function (l) { return l.trim(); }).map(function (l) {
      return '<li>' + inline(l.trim()) + '</li>';
    }).join('') + '</ul>';
  }

  // "label :: seg | seg~ | seg?"   ~ marks a subset segment, ? a missing one.
  function renderBars(lines) {
    return '<div class="bars">' + lines.filter(function (l) { return l.trim(); }).map(function (l) {
      var p = pair(l);
      var segs = p[1].split(/\s+\|\s+/).map(function (seg) {
        var cls = 'bars__seg';
        if (/~$/.test(seg)) { cls += ' bars__seg--sub'; seg = seg.slice(0, -1); }
        else if (/\?$/.test(seg)) { cls += ' bars__seg--ghost'; seg = seg.slice(0, -1); }
        return '<span class="' + cls + '">' + inline(seg) + '</span>';
      }).join('');
      return '<div class="bars__row"><div class="bars__label">' + inline(p[0]) +
        '</div><div class="bars__track">' + segs + '</div></div>';
    }).join('') + '</div>';
  }

  function renderFence(kind, lines) {
    var k = kind.split(/\s+/);
    switch (k[0]) {
      case 'tree': return renderTree(lines, k[1] === 'plain');
      case 'tiles': return renderLabelled(lines, 'ul', 'tiles', 'tile', k[1]);
      case 'flow': return renderLabelled(lines, 'ol', 'flow', 'step', '');
      case 'kv': return renderKv(lines);
      case 'chips': return renderChips(lines);
      case 'bars': return renderBars(lines);
      default: return '<pre><code>' + esc(lines.join('\n')) + '</code></pre>';
    }
  }

  /* ---------- tables and lists ---------- */

  function renderTable(lines) {
    var rows = lines.map(function (l) {
      return l.trim().replace(/^\|/, '').replace(/\|$/, '').split('|').map(function (c) { return c.trim(); });
    });
    var head = rows[0];
    var body = rows.slice(/^[\s|:-]+$/.test(lines[1] || '') ? 2 : 1);
    return '<table class="tbl"><thead><tr>' +
      head.map(function (h) { return '<th scope="col">' + inline(h) + '</th>'; }).join('') +
      '</tr></thead><tbody>' +
      body.map(function (r) {
        return '<tr>' + r.map(function (c, i) {
          return '<td data-label="' + esc(plain(head[i] || '')) + '">' + inline(c) + '</td>';
        }).join('') + '</tr>';
      }).join('') + '</tbody></table>';
  }

  /* ---------- one slide ---------- */

  function renderSlide(lines) {
    var out = { numeral: '', kicker: '', title: '', chapter: null, body: '' };
    var i = 0;
    var line;
    var buf;

    while (i < lines.length) {
      line = lines[i];

      if (!line.trim()) { i++; continue; }

      if (line.indexOf('```') === 0) {
        buf = [];
        i++;
        while (i < lines.length && lines[i].trim() !== '```') buf.push(lines[i++]);
        i++;
        out.body += renderFence(line.slice(3).trim(), buf);
        continue;
      }

      if (line.indexOf('$ ') === 0) { out.numeral = line.slice(2).trim(); i++; continue; }
      if (line.indexOf('^ ') === 0) { out.chapter = line.slice(2).trim(); i++; continue; }
      if (line.indexOf('@ ') === 0) { out.kicker = line.slice(2).trim(); i++; continue; }
      if (line.indexOf('# ') === 0) { out.title = line.slice(2).trim(); i++; continue; }
      if (line.indexOf('## ') === 0) { out.body += '<h3>' + inline(line.slice(3).trim()) + '</h3>'; i++; continue; }

      if (line.charAt(0) === '|') {
        buf = [];
        while (i < lines.length && lines[i].charAt(0) === '|') buf.push(lines[i++]);
        out.body += renderTable(buf);
        continue;
      }

      if (/^- /.test(line)) {
        buf = [];
        while (i < lines.length && /^(- | +- )/.test(lines[i])) {
          if (/^- /.test(lines[i])) buf.push({ t: lines[i].slice(2), sub: [] });
          else buf[buf.length - 1].sub.push(lines[i].replace(/^ +- /, ''));
          i++;
        }
        out.body += '<ul class="bul">' + buf.map(function (it) {
          return '<li>' + inline(it.t) + (it.sub.length
            ? '<ul>' + it.sub.map(function (x) { return '<li>' + inline(x) + '</li>'; }).join('') + '</ul>'
            : '') + '</li>';
        }).join('') + '</ul>';
        continue;
      }

      if (/^\d+\. /.test(line)) {
        buf = [];
        while (i < lines.length && /^\d+\. /.test(lines[i])) {
          buf.push(lines[i].match(/^(\d+)\. (.*)$/));
          i++;
        }
        out.body += '<ol class="num">' + buf.map(function (m) {
          return '<li value="' + m[1] + '" data-n="' + m[1] + '">' + inline(m[2]) + '</li>';
        }).join('') + '</ol>';
        continue;
      }

      if (line.indexOf('> ') === 0) {
        buf = [];
        while (i < lines.length && lines[i].indexOf('> ') === 0) buf.push(lines[i++].slice(2));
        out.body += '<div class="note">' + inline(buf.join(' ')) + '</div>';
        continue;
      }

      out.body += '<p>' + inline(line.trim()) + '</p>';
      i++;
    }
    return out;
  }

  /* ---------- deck ---------- */

  function parseDeck(src) {
    var raw = [];
    var cur = null;
    src.replace(/\r/g, '').split('\n').forEach(function (line) {
      if (/^===/.test(line)) {
        cur = { layout: line.slice(3).trim(), lines: [] };
        raw.push(cur);
      } else if (cur) {
        cur.lines.push(line);
      }
    });
    return raw;
  }

  var stage = document.getElementById('stage');
  var railEl = document.getElementById('rail');
  var outline = document.getElementById('outline');
  var outlineGrid = document.getElementById('outline-grid');
  var elNum = document.getElementById('sec-num');
  var elName = document.getElementById('sec-name');
  var elChapter = document.getElementById('chapter');
  var elCount = document.getElementById('count');
  var elLive = document.getElementById('live');
  var btnPrev = document.getElementById('prev');
  var btnNext = document.getElementById('next');

  var sections = [];
  var slides = [];
  var index = -1;

  function pad(n) { return (n < 10 ? '0' : '') + n; }

  Array.prototype.forEach.call(document.querySelectorAll('script[type="text/x-deck"]'), function (block, si) {
    var sec = {
      name: block.getAttribute('data-name'),
      doc: block.getAttribute('data-doc'),
      first: slides.length,
      count: 0
    };
    var chapter = '';
    parseDeck(block.textContent).forEach(function (raw) {
      var r = renderSlide(raw.lines);
      if (r.chapter !== null) chapter = r.chapter;
      var el = document.createElement('section');
      el.className = 'slide' + raw.layout.split(/\s+/).filter(Boolean).map(function (c) { return ' slide--' + c; }).join('');
      el.hidden = true;
      el.id = 'slide-' + (slides.length + 1);
      el.setAttribute('role', 'group');
      el.setAttribute('aria-roledescription', 'slide');
      el.innerHTML =
        '<div class="slide__inner"><div class="slide__frame">' +
        (r.numeral ? '<div class="numeral" aria-hidden="true">' + esc(r.numeral) + '</div>' : '') +
        '<div class="slide__main">' +
        (r.kicker ? '<p class="kicker">' + inline(r.kicker) + '</p>' : '') +
        '<h2>' + inline(r.title) + '</h2>' +
        '<div class="slide__body">' + r.body + '</div>' +
        '</div></div>' +
        '<p class="slide__src">' + esc(sec.doc) + '</p></div>';
      stage.appendChild(el);
      slides.push({ el: el, sec: si, k: sec.count, title: plain(r.title), chapter: chapter });
      sec.count++;
    });
    sections.push(sec);
  });

  var total = slides.length;
  slides.forEach(function (s, i) {
    s.el.setAttribute('aria-label', 'Slide ' + (i + 1) + ' of ' + total + ': ' + s.title);
  });

  /* ---------- rail and contents ---------- */

  var railSegs = sections.map(function (sec, si) {
    var li = document.createElement('li');
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'rail__seg';
    b.setAttribute('data-section', si + 1);
    b.innerHTML =
      '<span class="rail__fill"></span>' +
      '<span class="rail__num">' + pad(si + 1) + '</span>' +
      '<span class="rail__name">' + esc(sec.name) + '</span>' +
      '<span class="rail__count"></span>';
    b.addEventListener('click', function () { go(sec.first); });
    li.appendChild(b);
    railEl.appendChild(li);
    return b;
  });

  var outlineItems = [];
  sections.forEach(function (sec, si) {
    var wrap = document.createElement('section');
    wrap.className = 'outline__sec';
    wrap.setAttribute('data-section', si + 1);
    var h = document.createElement('h3');
    h.textContent = pad(si + 1) + '  ' + sec.name;
    var ol = document.createElement('ol');
    for (var i = sec.first; i < sec.first + sec.count; i++) {
      (function (n) {
        var li = document.createElement('li');
        var b = document.createElement('button');
        b.type = 'button';
        b.className = 'outline__item';
        b.innerHTML = '<span>' + (n + 1) + '</span><span>' + esc(slides[n].title) + '</span>';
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

  // Size the type to the slide: grow it while there is room (someone is reading
  // this off a shared screen), shrink it a little when the slide would not fit.
  // Below the floor the slide scrolls instead. Phones always scroll at full size.
  var FIT_MIN = 0.78;
  var FIT_MAX = 1.24;

  function overflows(el) {
    if (el.scrollHeight > el.clientHeight + 1) return true;
    // Width is read from the inner box, which the entrance animation does not move.
    var inner = el.firstElementChild;
    if (inner.scrollWidth > inner.clientWidth + 1) return true;
    var pres = el.querySelectorAll('pre');
    for (var i = 0; i < pres.length; i++) {
      if (pres[i].scrollWidth > pres[i].clientWidth + 1) return true;
    }
    return false;
  }

  function fit(el) {
    var f = 1;
    function set(v) { el.style.setProperty('--fit', v.toFixed(2)); }
    set(f);
    if (PHONE.matches) return;
    if (overflows(el)) {
      while (overflows(el) && f > FIT_MIN) { f = Math.max(FIT_MIN, f - 0.03); set(f); }
      return;
    }
    if (el.classList.contains('slide--title')) return;
    while (f + 0.04 <= FIT_MAX) {
      set(f + 0.04);
      if (overflows(el)) { set(f); return; }
      f += 0.04;
    }
  }

  function go(i) {
    i = Math.max(0, Math.min(total - 1, i));
    if (i === index) return;
    var prev = slides[index];
    var s = slides[i];
    if (prev) {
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
    document.body.setAttribute('data-section', s.sec + 1);
    elNum.textContent = pad(s.sec + 1);
    elName.textContent = sec.name;
    elChapter.textContent = s.chapter;
    elCount.innerHTML = 'Slide <b>' + (i + 1) + '</b> of ' + total;
    elLive.textContent = sec.name + '. Slide ' + (i + 1) + ' of ' + total + '. ' + s.title;
    document.title = (i + 1) + ' / ' + total + '  ' + s.title + '  |  Telemetry research walkthrough';

    railSegs.forEach(function (b, si) {
      var c = sections[si];
      var done = si < s.sec ? 1 : si > s.sec ? 0 : (s.k + 1) / c.count;
      b.querySelector('.rail__fill').style.width = (done * 100).toFixed(1) + '%';
      b.querySelector('.rail__count').textContent = si === s.sec ? (s.k + 1) + ' / ' + c.count : c.count + ' slides';
      if (si === s.sec) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current');
      b.setAttribute('aria-label', 'Section ' + (si + 1) + ': ' + c.name + ', ' + c.count + ' slides');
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

  btnPrev.addEventListener('click', back);
  btnNext.addEventListener('click', next);

  document.getElementById('open-outline').addEventListener('click', openOutline);
  document.getElementById('close-outline').addEventListener('click', function () { outline.close(); });
  outline.addEventListener('click', function (e) { if (e.target === outline) outline.close(); });

  function openOutline() {
    if (outline.open) return;
    outline.showModal();
    var cur = outlineItems[index];
    if (cur) {
      cur.focus();
      cur.scrollIntoView({ block: 'center' });
    }
  }

  document.addEventListener('keydown', function (e) {
    if (e.defaultPrevented || e.metaKey || e.ctrlKey || e.altKey) return;
    if (outline.open) return;
    var onControl = e.target && /^(BUTTON|A|INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName);
    var el = slides[index].el;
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
        room = el.scrollHeight - el.clientHeight - el.scrollTop;
        if (room > 2) el.scrollTop += Math.min(room, el.clientHeight * 0.6); else next();
        break;
      case 'ArrowUp':
        if (el.scrollTop > 2) el.scrollTop -= Math.min(el.scrollTop, el.clientHeight * 0.6); else back();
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
      case '1':
      case '2':
      case '3':
      case '4':
        if (!sections[+e.key - 1]) return;
        go(sections[+e.key - 1].first);
        break;
      case 'o':
      case 'O':
        openOutline();
        break;
      default:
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
  window.addEventListener('resize', function () {
    cancelAnimationFrame(raf);
    raf = requestAnimationFrame(function () { if (slides[index]) fit(slides[index].el); });
  });
  window.addEventListener('load', function () { if (slides[index]) fit(slides[index].el); });
  window.addEventListener('hashchange', function () { go(fromHash()); });

  go(fromHash());
})();
