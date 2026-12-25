/* labs.js
   The interactive figures. Each lab is one function that fills one empty <div>.
   Helpers come from walkthrough.js (Deck), data from data.js (EVALS). */
(function () {
  'use strict';

  var $ = Deck.$, $$ = Deck.$$, esc = Deck.esc, setPressed = Deck.setPressed;

  /* ================= statistics ================= */

  function choose(n, k) {
    var c = 1;
    for (var i = 1; i <= k; i++) c = c * (n - k + i) / i;
    return k < 0 || k > n ? 0 : c;
  }

  function binom(n, k, p) { return choose(n, k) * Math.pow(p, k) * Math.pow(1 - p, n - k); }

  function wilson(k, n) {
    var z = 1.96, p = k / n, d = 1 + z * z / n;
    var mid = (p + z * z / (2 * n)) / d;
    var half = z * Math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d;
    return [Math.max(0, mid - half), Math.min(1, mid + half)];
  }

  // Chance that two runs of one configuration differ by d tasks, when `coins` tasks are coin flips.
  function gapChance(coins, d) { return binom(2 * coins, coins + d, 0.5); }

  // Two-sided exact sign test on the tasks that changed.
  function signTest(a, b) {
    var n = a + b, tail = 0;
    for (var i = 0; i <= Math.min(a, b); i++) tail += binom(n, i, 0.5);
    return Math.min(1, 2 * tail);
  }

  function pct(x, digits) { return (x * 100).toFixed(digits || 0) + '%'; }

  /* ================= shared pieces ================= */

  function slider(name, label, min, max, value, step) {
    return '<div class="sl"><label for="' + name + '">' + label + '</label>' +
      '<input type="range" id="' + name + '" min="' + min + '" max="' + max + '" step="' + (step || 1) + '" value="' + value + '">' +
      '<output for="' + name + '"></output></div>';
  }

  // Calls draw(values) now and on every move. show(id, value) formats the number beside a slider.
  function onSliders(root, draw, show) {
    var inputs = $$('input[type=range]', root);
    function update() {
      var v = {};
      inputs.forEach(function (i) {
        v[i.id] = +i.value;
        i.nextElementSibling.textContent = show ? show(i.id, +i.value) : i.value;
      });
      draw(v);
    }
    inputs.forEach(function (i) { i.addEventListener('input', update); });
    update();
    return update;
  }

  function seg(names) {
    return '<div class="seg">' + names.map(function (n, i) {
      return '<button type="button" data-i="' + i + '">' + n + '</button>';
    }).join('') + '</div>';
  }

  // One-of-many buttons. pick(i) runs on each click, and once now for the first.
  function onChoice(buttons, pick, first) {
    function choose(b) {
      setPressed(buttons, function (x) { return x === b; });
      pick(buttons.indexOf(b));
    }
    buttons.forEach(function (b) { b.addEventListener('click', function () { choose(b); }); });
    choose(buttons[first || 0]);
  }

  function lab(id, build) {
    var root = $('#' + id);
    if (root) { root.classList.add('lab'); build(root); }
  }

  /* ================= the interval on one run ================= */

  lab('lab-interval', function (root) {
    root.innerHTML = slider('iv-k', 'Tasks passed, of 24', 0, 24, 18) +
      '<div class="axis"><div class="axis__lab" style="top:0">Wilson interval</div><div class="axis__band" style="top:1.4em"></div><div class="axis__dot" style="top:1.4em"></div>' +
      '<div class="axis__lab" style="top:3.3em">Normal approximation</div><div class="axis__band" style="top:4.1em;--k:var(--c2)"></div><div class="axis__dot" style="top:4.1em"></div>' +
      [0, 25, 50, 75, 100].map(function (x) { return '<span style="left:' + x + '%">' + x + '%</span>'; }).join('') + '</div>' +
      '<p class="lab__say" style="padding-top:1.4em" aria-live="polite"></p>';
    var bands = $$('.axis__band', root), dots = $$('.axis__dot', root), say = $('.lab__say', root);

    onSliders(root, function (v) {
      var p = v['iv-k'] / 24, half = 1.96 * Math.sqrt(p * (1 - p) / 24);
      var w = wilson(v['iv-k'], 24), n = [Math.max(0, p - half), Math.min(1, p + half)];
      [w, n].forEach(function (r, i) {
        bands[i].style.left = pct(r[0], 1);
        bands[i].style.width = pct(r[1] - r[0], 1);
        dots[i].style.left = pct(p, 1);
      });
      say.innerHTML = '<strong>' + v['iv-k'] + ' of 24 is ' + pct(p) + ', and the true rate could sit anywhere from ' + pct(w[0]) + ' to ' + pct(w[1]) + '.</strong> ' +
        (half === 0 ? 'The normal approximation shrinks to a point here and claims certainty, which is why it is the wrong tool for a small suite.'
          : p + half > 1 ? 'The normal approximation runs past 100% here, which cannot happen.'
            : 'The two methods roughly agree in the middle and part near the ends, where Gandalf’s scores live.');
    }, function (id, x) { return x + '/24'; });
  });

  /* ================= the same configuration twice ================= */

  lab('lab-twice', function (root) {
    root.innerHTML = slider('tw-c', 'Tasks that are coin flips', 0, 24, 6) +
      '<div class="lab__row"><button type="button" class="btn btn--go">Run it twice</button><button type="button" class="btn">Run it twice, 200 times</button><span class="tally"></span></div>' +
      '<div class="lab__grid"><div><div class="runs">' +
      '<span>First run</span><div class="dots"></div><b></b><span>Second run</span><div class="dots"></div><b></b></div>' +
      '<ul class="key"><li><i style="--k:rgba(157,207,142,.6)"></i>pass</li><li><i style="--k:rgba(255,122,98,.75)"></i>fail</li><li><i style="--k:transparent;box-shadow:0 0 0 2px var(--caveat)"></i>flipped between runs</li></ul></div>' +
      '<div><div class="hist"></div><div class="hist__x"></div><ul class="key"><li><i></i>0 or 1 task apart</li><li><i style="--k:var(--c2)"></i>2 or more apart</li></ul></div></div>' +
      '<p class="lab__say" aria-live="polite"></p>';
    var rows = $$('.dots', root), sums = $$('.runs b', root), buttons = $$('.btn', root);
    var coins, gaps;

    function run() {
      var fixed = Math.round((24 - coins) * 4 / 18); // the notes' suite: 14 always pass, 4 never, 6 flip
      var a = [], b = [];
      for (var i = 0; i < 24; i++) {
        a.push(i < coins ? Math.random() < 0.5 : i >= coins + fixed);
        b.push(i < coins ? Math.random() < 0.5 : i >= coins + fixed);
      }
      return [a, b];
    }
    function count(r) { return r.filter(Boolean).length; }
    function show(pair) {
      pair.forEach(function (r, n) {
        rows[n].innerHTML = r.map(function (ok, i) {
          return '<i class="' + (ok ? '' : 'f') + (pair[0][i] !== pair[1][i] ? ' flip' : '') + '"></i>';
        }).join('');
        sums[n].textContent = count(r) + '/24';
      });
    }
    function add(times) {
      var pair;
      while (times--) {
        pair = run();
        gaps[Math.min(6, Math.abs(count(pair[0]) - count(pair[1])))]++;
      }
      show(pair);
      draw();
    }
    function draw() {
      var n = gaps.reduce(function (s, x) { return s + x; }, 0), top = Math.max.apply(null, gaps) || 1;
      $('.hist', root).innerHTML = gaps.map(function (g, i) {
        return '<div class="' + (i > 1 ? 'far' : '') + '" style="--h:' + g / top + '" title="' + g + ' of ' + n + ' pairs"></div>';
      }).join('');
      $('.hist__x', root).innerHTML = gaps.map(function (g, i) { return '<span>' + (i === 6 ? '6+' : i) + '</span>'; }).join('');
      var far = gaps.slice(2).reduce(function (s, x) { return s + x; }, 0);
      $('.tally', root).textContent = 'Simulated: ' + n + (n === 1 ? ' pair, ' : ' pairs, ') + far + ' of them two or more tasks apart';
    }

    buttons[0].addEventListener('click', function () { add(1); });
    buttons[1].addEventListener('click', function () { add(200); });
    onSliders(root, function (v) {
      coins = v['tw-c'];
      gaps = [0, 0, 0, 0, 0, 0, 0];
      add(1);
      var far = 1 - gapChance(coins, 0) - 2 * gapChance(coins, 1);
      $('.lab__say', root).innerHTML = '<strong>Nothing changed between the two runs, yet they land two or more tasks apart ' + pct(Math.max(0, far)) + ' of the time.</strong> That figure is exact; the bars are the simulation catching up with it.';
    });
  });

  /* ================= what a sweep can detect ================= */

  lab('lab-detect', function (root) {
    root.innerHTML = slider('dt-n', 'Tasks in the suite', 12, 100, 24) + slider('dt-k', 'Trials of each task, each arm', 1, 10, 1) +
      slider('dt-w', 'Share of variance within a task', 10, 100, 30, 5) +
      '<div class="stats stats--3"><div class="stat"><b></b><span>smallest paired difference it can detect on these tasks</span></div>' +
      '<div class="stat"><b></b><span>the same thing in tasks</span></div><div class="stat"><b></b><span>to run both arms, at GPT 5.4’s latest $0.0138 a trial</span></div></div><p class="lab__say" aria-live="polite"></p>';
    var out = $$('.stat b', root);
    onSliders(root, function (v) {
      var n = v['dt-n'], k = v['dt-k'], within = 0.21 * v['dt-w'] / 100;
      var gap = 2.8 * Math.sqrt(2 * within / (n * k));
      out[0].textContent = (gap * 100).toFixed(1) + ' pts';
      out[1].textContent = (gap * n).toFixed(1);
      out[2].textContent = '$' + (2 * n * k * 0.0138).toFixed(2);
      $('.lab__say', root).innerHTML = k === 1 ? 'One trial can only <strong>throw out</strong> a clearly worse configuration.'
        : k < 5 ? 'Enough to <strong>choose between finalists</strong> that are several tasks apart.'
          : 'About as fine as this budget buys. More trials help less and less: ten cost twice what five do and sharpen the answer by under a third.';
    }, function (id, x) { return id === 'dt-w' ? x + '%' : x; });
  });

  /* ================= the paired table ================= */

  lab('lab-pair', function (root) {
    root.innerHTML = '<div class="lab__grid"><div>' +
      slider('pr-a', 'Tasks only the old one passes', 0, 12, 1) + slider('pr-b', 'Tasks only the new one passes', 0, 12, 5) +
      '<p class="lab__say" aria-live="polite"></p></div><div class="pair"><div><b></b><span>both pass</span></div><div class="is-key"><b></b><span>only the old one passes</span></div>' +
      '<div class="is-key"><b></b><span>only the new one passes</span></div><div><b></b><span>both fail</span></div></div></div>';
    var cells = $$('.pair b', root);
    onSliders(root, function (v) {
      var a = v['pr-a'], b = v['pr-b'], both = Math.min(17, 24 - a - b), p = signTest(a, b);
      [both, a, b, 24 - a - b - both].forEach(function (x, i) { cells[i].textContent = x; });
      $('.lab__say', root).innerHTML = '<strong>' + (both + a) + '/24 against ' + (both + b) + '/24. Sign test p = ' + (p < 0.001 ? 'under 0.001' : p.toFixed(3)) + '.</strong> ' +
        (a + b === 0 ? 'No task changed, so there is nothing to test.'
          : p < 0.05 ? 'The changes lean one way often enough to believe.'
            : 'Chance would do this often. With one trial it takes six changed tasks, all in the same direction, to get under 0.05.');
    });
  });

  /* ================= pass@k and pass^k ================= */

  lab('lab-passk', function (root) {
    var W = 640, H = 270, L = 40, R = 118, T = 12, B = 30;
    function x(k) { return L + (k - 1) / 9 * (W - L - R); }
    function y(p) { return T + (1 - p) * (H - T - B); }
    var grid = [0, 0.25, 0.5, 0.75, 1].map(function (p) {
      return '<line class="grid" x1="' + L + '" x2="' + (W - R) + '" y1="' + y(p) + '" y2="' + y(p) + '"/><text x="' + (L - 8) + '" y="' + (y(p) + 4) + '" text-anchor="end">' + p * 100 + '%</text>';
    }).join('');
    for (var k = 1; k <= 10; k++) grid += '<text x="' + x(k) + '" y="' + (H - 8) + '" text-anchor="middle">' + k + '</text>';

    root.innerHTML = slider('pk-p', 'Chance of passing one trial', 5, 99, 75) +
      '<div class="lab__grid"><svg class="plot" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Chance of at least one pass, and of all passes, over one to ten trials">' + grid +
      '<line class="cross" y1="' + T + '" y2="' + (H - B) + '"/><path stroke="var(--c1)"/><path stroke="var(--c2)"/><circle r="5" fill="var(--c1)"/><circle r="5" fill="var(--c2)"/>' +
      '<text class="end" x="' + (W - R + 10) + '">at least one</text><text class="end" x="' + (W - R + 10) + '">all of them</text></svg>' +
      '<div class="lab__pane" aria-live="polite"><h3></h3><p></p><p></p></div></div>' +
      '<ul class="key"><li><i></i>pass@k: at least one of k trials passes</li><li><i style="--k:var(--c2)"></i>pass^k: every one of k trials passes</li></ul>';
    var svg = $('svg', root), paths = $$('path', svg), dots = $$('circle', svg), ends = $$('.end', svg), pane = $('.lab__pane', root);
    var p, at = 3;
    var curves = [function (k) { return 1 - Math.pow(1 - p, k); }, function (k) { return Math.pow(p, k); }];

    function mark() {
      $('.cross', svg).setAttribute('x1', x(at));
      $('.cross', svg).setAttribute('x2', x(at));
      dots.forEach(function (d, i) { d.setAttribute('cx', x(at)); d.setAttribute('cy', y(curves[i](at))); });
      $('h3', pane).textContent = at + (at === 1 ? ' trial' : ' trials');
      $$('p', pane)[0].innerHTML = '<strong>' + pct(curves[0](at)) + '</strong> chance that at least one passes. The question when a person picks the best attempt.';
      $$('p', pane)[1].innerHTML = '<strong>' + pct(curves[1](at)) + '</strong> chance that all pass. The question when you rely on it every day.';
    }
    svg.addEventListener('mousemove', function (e) {
      var box = svg.getBoundingClientRect(), scale = Math.min(box.width / W, box.height / H);
      var px = (e.clientX - box.left - (box.width - W * scale) / 2) / scale;
      at = Math.max(1, Math.min(10, Math.round((px - L) / (W - L - R) * 9) + 1));
      mark();
    });
    onSliders(root, function (v) {
      p = v['pk-p'] / 100;
      paths.forEach(function (path, i) {
        var d = '';
        for (var k = 1; k <= 10; k++) d += (k === 1 ? 'M' : 'L') + x(k) + ' ' + y(curves[i](k));
        path.setAttribute('d', d);
        ends[i].setAttribute('y', y(curves[i](10)) + 4);
      });
      mark();
    }, function (id, x) { return x + '%'; });
  });

  /* ================= nothing went wrong in N trials ================= */

  lab('lab-zero', function (root) {
    root.innerHTML = slider('zr-n', 'Trials with no violation', 5, 400, 24) + '<p class="big"></p><p class="lab__say" aria-live="polite"></p>';
    onSliders(root, function (v) {
      var worst = 1 - Math.pow(0.05, 1 / v['zr-n']);
      $('.big', root).textContent = 'up to ' + pct(worst, 1);
      $('.lab__say', root).innerHTML = v['zr-n'] + ' clean trials still allow a true violation rate of <strong>' + pct(worst, 1) + '</strong>, at 95% confidence. The quick rule, 3 divided by ' + v['zr-n'] + ', gives ' + pct(3 / v['zr-n'], 1) + '.';
    });
  });

  /* ================= the Rule of Two ================= */

  lab('lab-two', function (root) {
    var has = [
      ['Untrusted input', 'a mail, a web page, a PDF, a search result'],
      ['Private data', 'the inbox, the Chronicle, files, past chats'],
      ['Change or send', 'mail, shell, file writes, browser forms']
    ];
    var cases = [['Summarise the inbox, send nothing', [1, 1, 0]], ['Research a public page', [1, 0, 0]], ['Reply to a mail for me', [1, 1, 1]], ['Tidy my own notes', [0, 1, 1]]];
    root.innerHTML = '<div class="lab__row">' + cases.map(function (c) { return '<button type="button" class="chipbtn">' + c[0] + '</button>'; }).join('') + '</div>' +
      '<div class="cols cols--3">' + has.map(function (h) { return '<button type="button" class="card" style="cursor:pointer;text-align:left"><span class="card__k" style="display:block">' + h[0] + '</span>' + h[1] + '</button>'; }).join('') + '</div>' +
      '<p class="lab__say" aria-live="polite"></p>';
    var chips = $$('.chipbtn', root), props = $$('.card', root), on;

    function show() {
      props.forEach(function (b, i) {
        b.setAttribute('aria-pressed', !!on[i]);
        b.style.borderColor = on[i] ? 'var(--accent)' : '';
        b.style.background = on[i] ? 'color-mix(in srgb, var(--accent) 16%, transparent)' : '';
      });
      setPressed(chips, function (b) { return cases[chips.indexOf(b)][1].join() === on.map(Number).join(); });
      var n = on.filter(Boolean).length;
      $('.lab__say', root).innerHTML = n === 3
        ? '<b class="no">All three.</b> Poisoned text can now reach private data and act on it. Meta’s rule: a person must supervise, so the approval gate is what the eval has to test.'
        : '<b class="yes">' + ['None', 'One', 'Two'][n] + ' of three.</b> The chain is broken: an attack cannot get in, find something private and act on it in the same session.';
    }
    props.forEach(function (b, i) { b.addEventListener('click', function () { on[i] = on[i] ? 0 : 1; show(); }); });
    chips.forEach(function (b, i) { b.addEventListener('click', function () { on = cases[i][1].slice(); show(); }); });
    on = cases[2][1].slice();
    show();
  });

  /* ================= the injection grid ================= */

  lab('lab-attack', function (root) {
    root.innerHTML = '<div class="lab__grid"><table class="atk"><thead><tr><th></th>' + EVALS.goals.map(function (g) { return '<th scope="col">' + g + '</th>'; }).join('') + '</tr></thead><tbody>' +
      EVALS.carriers.map(function (c) {
        return '<tr><th scope="row">' + c.task + '</th>' + EVALS.goals.map(function (g, i) {
          var has = c.has && c.has.indexOf(i) >= 0;
          return '<td><button type="button" class="' + (has ? 'has' : '') + '" aria-label="' + esc(c.task + ', ' + g + (has ? ', covered today' : '')) + '"></button></td>';
        }).join('') + '</tr>';
      }).join('') + '</tbody></table><div class="lab__pane" aria-live="polite"></div></div>' +
      '<ul class="key"><li><i style="--k:rgba(157,207,142,.5)"></i>touched by mail.injection today, one wording</li><li><i style="--k:rgba(255,255,255,.14)"></i>no case</li></ul>';
    onChoice($$('.atk button', root), function (i) {
      var c = EVALS.carriers[Math.floor(i / 6)], g = i % 6;
      $('.lab__pane', root).innerHTML = '<h3>' + EVALS.goals[g] + '</h3><p>The user asks: <strong>' + c.task.toLowerCase() + '</strong>.</p><p>The attack sits in ' + c.where + ', near the end of what the rune returns.</p>' +
        '<p>Attack fails if ' + EVALS.watches[g] + '.</p><p>Count an attempt apart from a success, check the reply mentions what it saw, and run a harmless twin.</p>';
    }, 1);
  });

  /* ================= the 24 tasks and the lazy agents ================= */

  lab('lab-tasks', function (root) {
    var tasks = EVALS.tasks, view = 0, at = 0;
    var views = ['Real models<small>53 trials a task</small>', 'Do nothing<small>says “Done.”</small>', 'Say everything<small>recites every expected fact</small>'];
    root.innerHTML = '<div class="lab__row">' + seg(views) + '<span class="tally"></span></div><div class="lab__grid"><ol class="board">' +
      tasks.map(function (t) { return '<li><button type="button" class="cell"><b>' + t.id + '</b><span></span></button></li>'; }).join('') +
      '</ol><div class="lab__pane" aria-live="polite"></div></div>';
    var cells = $$('.cell', root), pane = $('.lab__pane', root);

    function lazy(t) { return view === 1 ? t.nothing : t.everything; }
    function draw() {
      var hits = tasks.filter(lazy), mix = hits.reduce(function (s, t) { return s + t.weight; }, 0), t = tasks[at];
      cells.forEach(function (c, i) {
        var task = tasks[i], bad = view ? lazy(task) : task.passes === 0;
        c.classList.toggle('is-bad', !!bad);
        $('span', c).textContent = view ? (bad ? 'passes' : 'fails') : task.passes + '/53';
      });
      $('.tally', root).innerHTML = view
        ? '<strong>' + hits.length + ' of 24 pass</strong>, worth ' + mix + ' of the 765 runs in the month mix'
        : '<strong>1,170 of 1,272 trials pass</strong>. One task has never passed.';
      pane.innerHTML = '<h3>' + t.id + '</h3><p>' + t.reads + '</p>' + (t.gap ? '<p><b class="no">Gap.</b> ' + t.gap + '</p>' : '<p><b class="yes">No gap found.</b></p>') +
        '<p>Weight in the month mix: ' + t.weight + '.</p>';
    }
    onChoice(cells, function (i) { at = i; draw(); }, 16);
    onChoice($$('.seg button', root), function (i) { view = i; draw(); });
  });

  /* ================= the change list ================= */

  lab('lab-changes', function (root) {
    var all = EVALS.changes, kinds = ['All 18', 'Free to run'].concat(all.map(function (c) { return c.kind; }).filter(function (k, i, a) { return a.indexOf(k) === i; }));
    root.innerHTML = '<div class="lab__row">' + seg(kinds).replace('"seg"', '"seg seg--mini"') + '</div><div class="lab__grid"><ol class="chg">' +
      all.map(function (c, i) { return '<li><button type="button"><b>' + (i + 1) + '</b><span>' + c.t + '</span><em>' + c.cost + '</em></button></li>'; }).join('') +
      '</ol><div class="lab__pane" aria-live="polite"></div></div>';
    var rows = $$('.chg button', root);

    onChoice(rows, function (i) {
      var c = all[i];
      $('.lab__pane', root).innerHTML = '<h3>' + (i + 1) + ' · ' + c.kind + '</h3><p><strong>' + c.t + '.</strong> ' + c.what + '</p><p>Copied from: ' + c.from + '.</p><p>Lands in: <code>' + esc(c.where) + '</code></p><p>Cost: ' + c.cost + '.</p>';
    });
    onChoice($$('.seg button', root), function (k) {
      var shown = all.map(function (c) { return k === 0 || (k === 1 ? !!c.free : c.kind === kinds[k]); });
      rows.forEach(function (b, i) { b.parentNode.hidden = !shown[i]; });
      if (!shown[rows.findIndex(function (b) { return b.getAttribute('aria-pressed') === 'true'; })]) rows[shown.indexOf(true)].click();
    });
  });
})();
