/* Gandalf telemetry research: the page's diagrams. Plain script (no modules), so it runs from file://.
   Names, formulas, prices and the KEPT list mirror src/gandalf/watch/ as of 2026-12-16. Token and time numbers are samples. */
(function () {
  "use strict";

  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function h(tag, props) {
    var node = document.createElement(tag), kids = Array.prototype.slice.call(arguments, 2);
    Object.keys(props || {}).forEach(function (k) {
      var v = props[k];
      if (v == null || v === false) return;
      if (k === "class") node.className = v;
      else if (k === "style") node.style.cssText = v;
      else if (k === "html") node.innerHTML = v;
      else if (k.slice(0, 2) === "on") node.addEventListener(k.slice(2), v);
      else node.setAttribute(k, v);
    });
    put(node, kids);
    return node;
  }
  function put(node, kids) {  // appends nodes, text and lists of them, skipping what is empty
    [].concat(kids).forEach(function (kid) {
      if (Array.isArray(kid)) put(node, kid);
      else if (kid != null && kid !== false) node.append(kid);
    });
    return node;
  }
  var num = function (n) { return Math.round(n).toLocaleString("en-US"); };
  function rate(n) { var s = n.toFixed(3); return "$" + (/0$/.test(s) ? s.slice(0, -1) : s); }  // a price per million tokens
  function money(n) { var s = n.toFixed(6); while (/0$/.test(s) && s.split(".")[1].length > 4) s = s.slice(0, -1); return "$" + s; }
  function press(buttons, chosen) { buttons.forEach(function (b) { b.setAttribute("aria-pressed", String(b === chosen)); }); }

  function tween(node, to, fmt) {
    fmt = fmt || num;
    if (calm) { node.textContent = fmt(to); return; }
    var start = performance.now();
    (function frame(now) {
      var t = Math.min(1, (now - start) / 600), eased = 1 - Math.pow(1 - t, 3);
      node.textContent = fmt(to * eased);
      if (t < 1) requestAnimationFrame(frame);
    })(start);
  }

  /* ============ prices.py and usage.py, mirrored ============ */
  var PRICES = {  // dollars per million tokens: input, output, cache read
    "claude-opus-5-5": [4.0, 20.0, 0.2],
    "claude-sonnet-5-5": [2.0, 10.0, 0.1],
    "claude-haiku-5-5": [0.1, 0.5, 0.01],
    "claude-fable-5-2": [8.0, 40.0, 0.2],
    "gemini-2.5-pro": [1.25, 10.0, 0.125],
    "gemini-3.7-flash": [0.75, 3.75, 0.075],
    "gemini-3.8-flash": [0.75, 3.75, 0.075]
  };
  var PRICE_NOTES = {
    "claude-haiku-5-5": "past 100k input: $0.50 / $2.50 / $0.05",
    "gemini-2.5-pro": "past 200k input: $2.50 / $15.00 / $0.25",
    "gemini-3.7-flash": "from 2027-01-01: $1.50 / $7.50 / $0.15",
    "gemini-3.8-flash": "from 2027-01-01: $1.50 / $7.50 / $0.15"
  };
  var WRITE = 1.25;
  function priceOf(model) {
    var name = Object.keys(PRICES).sort(function (a, b) { return b.length - a.length; })
      .filter(function (n) { return model.indexOf(n) === 0; })[0];
    return name ? PRICES[name] : null;
  }
  function cost(model, t) {
    var p = priceOf(model);
    if (!p) return null;
    var read = t.cache_read || 0, write = t.cache_write || 0, fresh = (t.input || 0) - read - write;
    return (fresh * p[0] + read * p[2] + write * WRITE * p[0] + (t.output || 0) * p[1]) / 1e6;
  }

  var NAMES = {
    input: "gen_ai.usage.input_tokens",
    output: "gen_ai.usage.output_tokens",
    cache_read: "gen_ai.usage.cache_read.input_tokens",
    cache_write: "gen_ai.usage.cache_write.input_tokens",
    reasoning: "gen_ai.usage.reasoning.output_tokens"
  };

  /* ============ store.KEPT, mirrored ============ */
  var KEPT = [
    "gen_ai.operation.name", "gen_ai.provider.name", "gen_ai.request.model", "gen_ai.response.model",
    "gen_ai.response.finish_reasons", "gen_ai.conversation.id", "gen_ai.tool.name", "error.type",
    NAMES.input, NAMES.output, NAMES.cache_read, NAMES.cache_write, NAMES.reasoning,
    "gandalf.cost.usd", "gandalf.context.used_ratio", "gandalf.spell", "gandalf.away",
    "gandalf.turn.moves", "gandalf.turn.casts", "gandalf.turn.repeats", "gandalf.turn.rejected",
    "gandalf.turn.outcome", "gandalf.turn.unattended",
    "gandalf.rune.app", "gandalf.rune.ok", "gandalf.rune.chars", "gandalf.rune.clipped", "gandalf.rune.outside",
    "gandalf.rune.unknown", "gandalf.approval.granted", "gandalf.keyhole.app", "gandalf.keyhole.given",
    "gandalf.thread.name", "gandalf.thread.tools", "gandalf.thread.withdrawn",
    "gandalf.fire.name", "gandalf.fire.spell", "gandalf.fire.late_s", "gandalf.fire.outcome",
    "gandalf.web.route", "gandalf.web.status", "gandalf.web.first_event_ms", "gandalf.web.messages",
    "gandalf.engine.app", "gandalf.engine.rune", "gandalf.engine.pages", "gandalf.engine.steps", "gandalf.engine.failures",
    "gandalf.engine.runes", "gandalf.engine.retries", "gandalf.engine.step.action", "gandalf.engine.step.found",
    "gandalf.engine.passed", "gandalf.engine.failed", "gandalf.engine.tried", "gandalf.engine.fixed"
  ];
  function kept(name, kind) {  // kind: "number", "text" or "bool", standing in for the value
    return KEPT.indexOf(name) >= 0 || (name.indexOf("gandalf.context.") === 0 && kind === "number");
  }

  /* ============ nav, progress, reveal ============ */
  function chrome() {
    var links = $$(".nav a"), nav = $(".nav"), bar = $(".progress");
    var byId = {};
    links.forEach(function (a) { byId[a.getAttribute("href").slice(1)] = a; });
    function light(id) {
      links.forEach(function (a) { a.classList.toggle("on", a === byId[id]); });
      var a = byId[id];
      if (a) nav.scrollTo({ left: a.offsetLeft - nav.clientWidth / 2 + a.offsetWidth / 2, behavior: calm ? "auto" : "smooth" });
    }
    if ("IntersectionObserver" in window) {
      var seen = new IntersectionObserver(function (entries) {
        entries.forEach(function (e) { if (e.isIntersecting) light(e.target.id); });
      }, { rootMargin: "-40% 0px -55% 0px" });
      $$("main > section").forEach(function (s) { seen.observe(s); });

      var shown = new IntersectionObserver(function (entries) {
        entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); shown.unobserve(e.target); } });
      }, { rootMargin: "0px 0px -8% 0px" });
      $$(".reveal").forEach(function (n) { shown.observe(n); });
    } else {
      $$(".reveal").forEach(function (n) { n.classList.add("in"); });
    }
    function scrolled() {
      var room = document.documentElement.scrollHeight - window.innerHeight;
      bar.style.setProperty("--p", room > 0 ? Math.min(1, window.scrollY / room) : 0);
    }
    window.addEventListener("scroll", scrolled, { passive: true });
    window.addEventListener("resize", scrolled);
    scrolled();
  }

  /* ============ 01 reports ============ */
  function reports() {
    var REPORTS = [
      { no: "01", ttl: "Conventions", c: "var(--chat)", file: "01-otel-genai-conventions.md",
        who: "OpenTelemetry's GenAI names and each provider's usage fields",
        pts: ["Span names: invoke_agent, chat {model}, execute_tool {tool}.",
              "input_tokens includes cached tokens. Output includes reasoning.",
              "Anthropic leaves cached tokens out of input_tokens, so add them back.",
              "Context % and cost formulas. Confirm prices before hard-coding them."],
        feeds: [["#spans", "Spans"], ["#tokens", "Tokens"], ["#cost", "Cost"]] },
      { no: "02", ttl: "What products measure", c: "var(--tool)", file: "02-llm-observability-platforms.md",
        who: "Langfuse, LangSmith, Phoenix, Helicone, Braintrust, Weave, Logfire, OpenLLMetry, Datadog",
        pts: ["The same shape everywhere: a trace of nested spans, a session, scores added later.",
              "Token buckets that do not overlap. Cost stored at write time (Langfuse).",
              "SQL over telemetry (Logfire). A thumb is a score on a trace.",
              "Skip proxying: a proxy sees only the LLM calls."],
        feeds: [["#cost", "Cost"], ["#watch", "Watch"], ["#stack", "Stack"]] },
      { no: "03", ttl: "Principles", c: "var(--agent)", file: "03-principles-from-top-companies.md",
        who: "Google SRE, RED and USE, Honeycomb, Stripe, Dapper, and the case against keeping everything",
        pts: ["One wide event per unit of work, written even when the code throws.",
              "One trace id links them all.",
              "Derive dashboards from events. Do not keep a parallel metrics pipeline.",
              "Alert on a few things the user feels. Prune the rest."],
        feeds: [["#store", "Store"], ["#watch", "Watch"], ["#later", "Not yet"]] },
      { no: "04", ttl: "Agent metric catalogue", c: "var(--wait)", file: "04-agent-telemetry.md",
        who: "Claude Code, OpenAI Agents SDK, Google ADK, Semantic Kernel, LangGraph",
        pts: ["Everyone draws the same tree: a turn, its model calls, its tool calls.",
              "Context used comes from the latest call, not a sum.",
              "Waiting for the human is its own span, kept out of tool time.",
              "Stuck signals: out of moves, repeated casts, rejected replies."],
        feeds: [["#spans", "Spans"], ["#watch", "Watch"]] },
      { no: "05", ttl: "Privacy and the local stack", c: "var(--built)", file: "05-privacy-and-local-stack.md",
        who: "Privacy rules for personal data. Python libraries and local backends compared",
        pts: ["Metadata on, content off. Secrets never, in any mode.",
              "Allow-list attribute names and fail closed.",
              "A local SQLite file first. OTel as the span model, not a pipeline.",
              "Telemetry is not the audit log."],
        feeds: [["#stack", "Stack"], ["#store", "Store"], ["#privacy", "Privacy"], ["#record", "Record"]] }
    ];
    var root = $("#spines"), spines = [];
    function open(which) {
      spines.forEach(function (s) {
        var on = s === which;
        s.dataset.open = String(on);
        $("button", s).setAttribute("aria-expanded", String(on));
      });
    }
    REPORTS.forEach(function (r, i) {
      var spine = h("div", { class: "spine", style: "--c:" + r.c, "data-open": "false" },
        h("button", { class: "head", "aria-expanded": "false", "aria-label": "Report " + r.no + ": " + r.ttl },
          h("span", { class: "no" }, r.no), h("span", { class: "ttl" }, r.ttl), h("span", { class: "who" }, r.who)),
        h("ul", { class: "body" }, r.pts.map(function (p) { return h("li", {}, p); })),
        h("p", { class: "file" }, r.file),
        h("div", { class: "feeds" }, r.feeds.map(function (f) { return h("a", { href: f[0] }, "→ " + f[1]); })));
      spine.addEventListener("click", function (e) { if (!e.target.closest("a")) open(spine); });
      spines.push(spine);
      root.append(spine);
      if (i === 0) open(spine);
    });
  }

  /* ============ 02 stack ============ */
  function stack() {
    var PIPE = {
      code: ["Gandalf's own code opens the spans", "hear() opens the turn. watch.model_call() wraps Mind.ask in each hosted mind. cast() wraps each rune. A few lines per site, and no call changes shape."],
      otel: ["opentelemetry-api + opentelemetry-sdk", "The only two packages added, both small and pure Python. Gandalf keeps its own tracer and sets no global provider. contextvars carry the current span through asyncio, so children nest on their own."],
      exporter: ["watch/store.py · Store(SpanExporter)", "A SimpleSpanProcessor hands each finished span to Store.export(). It keeps only the attributes named in KEPT and writes one row."],
      db: ["{home}/telemetry.db", "SQLite in WAL mode, one file per home. A spans table, three views over it, the thumbs in scores, and a daily table the sweep fills."],
      report: ["watch/report.py", "Plain SQL that sums the store for a person to read. A new question is a new query, not new instrumentation."],
      page: ["Watch, in the sidebar", "GET /watch returns the report as JSON. watch.js draws tiles, bars and tables from it."],
      record: ["The Seeing-stone Record", "The append-only audit log. It is not telemetry and follows none of its retention. Each entry carries the current trace id."]
    };
    var OUT = {
      docker: ["Docker", "Nothing here needs a container. Report 05: for one user on one Mac, the right first store is a local SQLite file. No Docker, no collector, no extra service."],
      collector: ["OTel Collector", "Another process and a YAML file. Report 05 says it is only useful once there are two or more destinations. It belongs to stage 3, on a VM."],
      openllmetry: ["OpenLLMetry", "It logs prompts and completions by default. Report 05 lists it, with default settings, under what to avoid."],
      auto: ["Other instrumentation libraries", "The plan says they would count tokens twice beside Gandalf's own chat spans. Logfire's provider instrumentations also have no switch to turn content off."],
      proxy: ["Helicone-style proxy", "A proxy sees only the LLM calls. Gandalf talks to several providers and most of its steps are not LLM calls (report 02)."],
      otlp: ["OTLP exporter · not yet", "Stage 2. It pulls in protobuf and requests, and is only worth it once a backend exists. Nothing leaves the machine by default."]
    };
    function wire(buttons, table, box, first) {
      function show(b) {
        press(buttons, b);
        var text = table[b.dataset.k];
        box.replaceChildren(h("b", {}, text[0]), text[1]);
        if (box.id === "explain-no") box.className = "explain " + (b.classList.contains("later") ? "wait" : "no");
      }
      buttons.forEach(function (b) { b.addEventListener("click", function () { show(b); }); });
      show(buttons[first || 0]);
    }
    wire($$("#stack .node"), PIPE, $("#explain"), 1);
    wire($$("#leftout button"), OUT, $("#explain-no"), 2);
  }

  /* ============ 03 spans ============ */
  function spans() {
    var MODEL = "claude-opus-5-5", TOTAL = 9400, BASE = 7232;  // BASE: the prompt's parts other than the conversation
    var CALLS = [{ i: 8412, o: 88 }, { i: 9120, o: 142 }, { i: 9264, o: 61 }];
    var SPANS = [
      { id: "turn", name: "invoke_agent gandalf", kind: "INTERNAL", c: "agent", d: 0, s: 0, e: 9400 },
      { id: "c1", name: "chat " + MODEL, kind: "CLIENT", c: "chat", d: 1, s: 40, e: 2140 },
      { id: "t1", name: "execute_tool outlook.inbox", kind: "INTERNAL", c: "tool", d: 1, s: 2160, e: 2790 },
      { id: "c2", name: "chat " + MODEL, kind: "CLIENT", c: "chat", d: 1, s: 2810, e: 4650 },
      { id: "t2", name: "execute_tool outlook.send", kind: "INTERNAL", c: "tool", d: 1, s: 4670, e: 7930 },
      { id: "ap", name: "approval", kind: "INTERNAL", c: "wait", d: 2, s: 4700, e: 7420 },
      { id: "c3", name: "chat " + MODEL, kind: "CLIENT", c: "chat", d: 1, s: 7950, e: 9340 }
    ];
    function chat(n) {
      var c = CALLS[n], t = { input: c.i, output: c.o, cache_read: 0, cache_write: 0 };
      return [
        ["gen_ai.operation.name", "chat"],
        ["gen_ai.provider.name", "anthropic", "key"],
        ["gen_ai.request.model", MODEL, "key"],
        ["gen_ai.response.model", MODEL, "key"],
        ["gen_ai.response.finish_reasons", '["end_turn"]', "key"],
        [NAMES.input, num(c.i), "key"],
        [NAMES.output, num(c.o), "key"],
        [NAMES.cache_read, "0", "key"],
        [NAMES.cache_write, "0", "key"],
        ["gandalf.cost.usd", cost(MODEL, t).toFixed(6)],
        ["gandalf.context.used_ratio", ((c.i + c.o) / 1e6).toFixed(4)],
        ["gandalf.context.*", "runes 3,950 · talk " + num(c.i - BASE) + " · rules 1,410 · chronicle 840 · soul 620 · spells 190 · rest 132 · fires 90"]
      ];
    }
    var OPEN = [
      ["gen_ai.operation.name", "invoke_agent"],
      ["gen_ai.conversation.id", "a41f09c2e7b3", "key"],
      ["gandalf.spell", '""'],
      ["gandalf.turn.unattended", "false"]
    ];
    var STEPS = [
      { span: "turn", label: "The turn opens",
        say: "The user sends a message. hear() opens the root span. Everything after it nests under this one trace id.",
        attrs: OPEN, never: ["the user's message"],
        foot: "gen_ai.conversation.id is Gandalf's own chat id, random hex. The convention allows an app's own id, and says not to invent one." },
      { span: "c1", label: "Move 1 · the mind decides",
        say: "Mind.ask sends the whole prompt and waits for the whole reply. The reply is a move: cast outlook.inbox.",
        attrs: chat(0), never: ["system prompt", "prompt", "reply"],
        foot: "Request and response model can differ: Claude's fallbacks may answer from another model. The cost is priced at the one that answered. Cache counts are 0 because Gandalf does not use prompt caching yet." },
      { span: "t1", label: "A read rune runs",
        say: "The span keeps the rune's name, whether it worked, how long it took and how big its result was. Mail is outside content, so outside is true.",
        attrs: [["gen_ai.operation.name", "execute_tool"], ["gen_ai.tool.name", "outlook.inbox", "key"], ["gandalf.rune.app", "outlook"],
                ["gandalf.rune.outside", "true"], ["gandalf.rune.ok", "true"], ["gandalf.rune.chars", "2,310"], ["gandalf.rune.clipped", "false"]],
        never: ["inputs", "result text"] },
      { span: "c2", label: "Move 2 · the mind decides again",
        say: "The prompt is sent again with the rune's result in it, so input grows by 708 tokens. The move: cast outlook.send.",
        attrs: chat(1), never: ["system prompt", "prompt", "reply"],
        foot: "Each call resends the whole history. Summing input across a turn gives spend, not how full the window is. The gauge reads the latest call only." },
      { span: "t2", label: "A write rune runs",
        say: "A write cannot run until the user approves it. Most of this span is waiting.",
        attrs: [["gen_ai.operation.name", "execute_tool"], ["gen_ai.tool.name", "outlook.send", "key"], ["gandalf.rune.app", "outlook"],
                ["gandalf.rune.outside", "true"], ["gandalf.rune.ok", "true"], ["gandalf.rune.chars", "5"], ["gandalf.rune.clipped", "false"]],
        never: ["recipient", "message body", "result text"] },
      { span: "ap", label: "Waiting for the user",
        say: "The wait is its own span inside the cast. Its length is how long the user took to answer. The Watch page counts it once, as waiting, not as rune time.",
        attrs: [["gandalf.away", "false"], ["gandalf.approval.granted", "true"]],
        never: ["the request shown to the user"] },
      { span: "c3", label: "Move 3 · the mind answers",
        say: "No more casts. The reply is the answer the user sees.",
        attrs: chat(2), never: ["system prompt", "prompt", "reply"],
        foot: "Token totals for the turn come from the three chat spans. The root span carries no token counts, so nothing is counted twice." },
      { span: "turn", label: "The turn closes", close: true,
        say: "The root span gets its totals. The Record entry for this turn is written inside it, so the audit line carries the same trace id.",
        attrs: OPEN.concat([["gandalf.turn.moves", "3", "new"], ["gandalf.turn.casts", "2", "new"], ["gandalf.turn.repeats", "0", "new"],
                            ["gandalf.turn.rejected", "0", "new"], ["gandalf.turn.outcome", "answered", "new"]]),
        never: ["the answer"],
        foot: "repeats counts the same rune with the same inputs twice in one turn. rejected counts replies that were not a usable move. Both are stuck signals from report 04." }
    ];
    var firstStep = {};
    STEPS.forEach(function (s, i) { if (!(s.span in firstStep)) firstStep[s.span] = i; });
    var at = 0, timer = null;

    var rows = SPANS.map(function (sp) {
      var l = sp.s / TOTAL * 100, w = (sp.e - sp.s) / TOTAL * 100, ms = sp.e - sp.s;
      var row = h("button", { class: "t-row", "data-d": sp.d, "data-kind": sp.c, style: "--d:" + sp.d + ";--l:" + l + ";--w:" + w + ";--c:var(--" + sp.c + ")",
                              "aria-label": sp.name + ", " + num(ms) + " milliseconds" },
        h("span", { class: "t-name" }, h("i"), sp.name),
        h("span", { class: "t-track" }, h("span", { class: "t-bar" }),
          sp.d ? h("span", { class: "t-ms" + (l + w > 78 ? " flip" : "") }, num(ms) + " ms") : null));
      row.addEventListener("click", function () {
        stop();
        go(sp.id === "turn" ? (at === 0 ? STEPS.length - 1 : 0) : firstStep[sp.id]);
      });
      return row;
    });

    var prev = h("button", { class: "btn", onclick: function () { stop(); go(at - 1); } }, "← Back");
    var next = h("button", { class: "btn go", onclick: function () { stop(); go(at + 1); } }, "Next span →");
    var play = h("button", { class: "btn", onclick: function () { timer ? stop() : start(); } }, "▶ Play");
    var dots = STEPS.map(function (s, i) {
      return h("button", { "aria-label": "Step " + (i + 1) + ": " + s.label, onclick: function () { stop(); go(i); } });
    });
    var count = h("span", { class: "count" });
    var detail = h("div", { class: "panel t-detail", "aria-live": "polite" });
    var ticks = [0, 2000, 4000, 6000, 8000].map(function (t) {
      return h("span", { class: t === 8000 ? "t8" : "", style: "position:absolute;left:" + t / TOTAL * 100 + "%;" + (t ? "transform:translateX(-50%)" : "") }, t / 1000 + " s");
    });
    ticks.push(h("span", { style: "position:absolute;right:0" }, "9.4 s"));

    var board = h("div", { class: "panel" },
      h("div", { class: "t-ctrl" }, prev, next, play, h("div", { class: "dots" }, dots), count),
      h("div", { class: "t-rows" }, rows),
      h("div", { class: "t-axis" }, h("div", { style: "border:0" }), h("div", { style: "position:relative;height:1.4rem;display:block" }, ticks)),
      h("div", { class: "t-key" },
        h("span", { style: "--c:var(--agent)" }, "the turn"), h("span", { style: "--c:var(--chat)" }, "model call"),
        h("span", { style: "--c:var(--tool)" }, "rune"), h("span", { style: "--c:var(--wait)" }, "waiting for the user")));
    board.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight") { stop(); go(at + 1); e.preventDefault(); }
      if (e.key === "ArrowLeft") { stop(); go(at - 1); e.preventDefault(); }
    });
    $("#trace").append(h("div", { class: "trace" }, board, detail));

    function go(n) {
      at = Math.max(0, Math.min(STEPS.length - 1, n));
      var step = STEPS[at], span = SPANS.filter(function (s) { return s.id === step.span; })[0];
      SPANS.forEach(function (sp, i) {
        rows[i].classList.toggle("ghost", firstStep[sp.id] > at);
        rows[i].classList.toggle("on", sp.id === step.span);
        rows[i].classList.toggle("open", sp.id === "turn" && at < STEPS.length - 1);
      });
      dots.forEach(function (d, i) { d.classList.toggle("on", i === at); d.classList.toggle("done", i < at); });
      prev.disabled = at === 0;
      next.disabled = at === STEPS.length - 1;
      count.textContent = "step " + (at + 1) + " of " + STEPS.length;
      detail.style.setProperty("--c", "var(--" + span.c + ")");
      detail.replaceChildren(
        h("p", { class: "step" }, step.label),
        h("h4", {}, span.name),
        h("div", { class: "meta" },
          h("span", { class: "chip" }, "kind " + span.kind),
          h("span", { class: "chip" }, step.span === "turn" && !step.close ? "still open" : num(span.e - span.s) + " ms"),
          h("span", { class: "chip" }, span.d ? "child of " + (span.d === 2 ? "execute_tool" : "invoke_agent") : "root of the trace")),
        h("p", { class: "say" }, step.say),
        h("dl", { class: "attrs" }, step.attrs.map(function (a, i) {
          var dot = a[0].indexOf(".") + 1;
          return h("div", { class: a[2] || "", style: "--i:" + i },
            h("dt", {}, h("em", {}, a[0].slice(0, dot)), a[0].slice(dot)), h("dd", {}, a[1]));
        })),
        h("p", { class: "never" }, "never on this span:", step.never.map(function (n) { return h("s", {}, n); })),
        step.foot ? h("p", { class: "t-foot" }, step.foot) : null,
        h("p", { class: "t-foot" }, h("i"), step.close ? "Green edge: set when the turn ends." : "Gold edge: the attributes the conventions care most about."));
      if (step.close) $(".t-foot:last-child i", detail).style.boxShadow = "inset 2.5px 0 0 var(--built)";
    }
    function start() {
      if (at === STEPS.length - 1) go(0);
      play.textContent = "❚❚ Pause";
      timer = setInterval(function () { if (at === STEPS.length - 1) stop(); else go(at + 1); }, 2800);
    }
    function stop() { clearInterval(timer); timer = null; play.textContent = "▶ Play"; }
    go(0);
  }

  /* ============ 04 tokens ============ */
  function tokens() {
    var SEG = {  // the one call, in pieces
      fresh: { n: 2000, bar: "in", c: "var(--agent)", label: "fresh" },
      write: { n: 1000, bar: "in", c: "var(--chat)", label: "written to cache" },
      read: { n: 9000, bar: "in", c: "var(--tool)", label: "read from cache" },
      text: { n: 500, bar: "out", c: "var(--agent)", label: "answer" },
      think: { n: 300, bar: "out", c: "var(--wait)", label: "reasoning" }
    };
    var ORDER = { "in": ["fresh", "write", "read"], out: ["text", "think"] }, SIZE = { "in": 12000, out: 800 };
    var P = {
      anthropic: {
        tab: "Anthropic", api: "Messages API · usage",
        fields: [
          { path: "input_tokens", v: 2000, covers: ["fresh"], main: true, note: "after the last cache breakpoint" },
          { path: "cache_creation_input_tokens", v: 1000, covers: ["write"] },
          { path: "cache_read_input_tokens", v: 9000, covers: ["read"] },
          { path: "output_tokens", v: 800, covers: ["text", "think"], note: "thinking included" }
        ],
        said: 2000,
        first: "Anthropic's <code>input_tokens</code> counts only the tokens after the last cache breakpoint. The cached ones are reported beside it, not inside it.",
        rule: "<code>input = input_tokens + cache_read_input_tokens + cache_creation_input_tokens</code><br>The cached tokens are added back. Mapped directly, input would read 2,000 when 12,000 were sent.",
        norm: { input: 12000, output: 800, cache_read: 9000, cache_write: 1000 },
        gaps: { reasoning: "inside output; usage.py does not split it out for Claude" }
      },
      openai: {
        tab: "OpenAI", api: "Responses API · usage",
        fields: [
          { path: "input_tokens", v: 12000, covers: ["fresh", "write", "read"], main: true, note: "cached tokens included" },
          { path: "input_tokens_details.cached_tokens", v: 9000, covers: ["read"], note: "a subset of input" },
          { path: "output_tokens", v: 800, covers: ["text", "think"] },
          { path: "output_tokens_details.reasoning_tokens", v: 300, covers: ["think"], note: "a subset of output" }
        ],
        said: 12000,
        first: "The Responses API's <code>input_tokens</code> already includes the cached tokens. <code>cached_tokens</code> is the part of it that was read from cache.",
        rule: "<code>input = input_tokens</code> · <code>cache_read = input_tokens_details.cached_tokens</code><br>Nothing is added. Adding the cached tokens here would count them twice.",
        norm: { input: 12000, output: 800, cache_read: 9000, reasoning: 300 },
        gaps: { cache_write: "usage.py reads no cache-write count for OpenAI" }
      },
      deepseek: {
        tab: "DeepSeek", api: "Chat Completions · usage",
        fields: [
          { path: "prompt_tokens", v: 12000, covers: ["fresh", "write", "read"], main: true },
          { path: "prompt_cache_hit_tokens", v: 9000, covers: ["read"] },
          { path: "prompt_cache_miss_tokens", v: 3000, covers: ["fresh", "write"] },
          { path: "completion_tokens", v: 800, covers: ["text", "think"] },
          { path: "completion_tokens_details.reasoning_tokens", v: 300, covers: ["think"], note: "when the model reports it" }
        ],
        said: 12000,
        first: "DeepSeek keeps OpenAI's <code>prompt_tokens</code> and adds two fields of its own: cache hits and cache misses.",
        rule: "<code>input = prompt_tokens</code> · <code>cache_read = prompt_cache_hit_tokens</code><br>Report 01 marks hit + miss = prompt_tokens as the obvious reading, not a verified one. The miss count is not used.",
        norm: { input: 12000, output: 800, cache_read: 9000, reasoning: 300 },
        gaps: { cache_write: "DeepSeek reports no cache write" }
      }
    };
    var STAGES = ["1 · As reported", "2 · Every field", "3 · One shape"];
    var who = "anthropic", stage = 0;

    var tabs = Object.keys(P).map(function (k) {
      return h("button", { "aria-pressed": "false", onclick: function () { who = k; draw(); } }, P[k].tab);
    });
    var stageBtns = STAGES.map(function (s, i) {
      return h("button", { "aria-pressed": "false", onclick: function () { stage = i; draw(); } }, s);
    });
    var back = h("button", { class: "btn", onclick: function () { stage--; draw(); } }, "←");
    var fwd = h("button", { class: "btn go", onclick: function () { stage++; draw(); } }, "Next →");
    var usage = h("div", { class: "usage" }), rule = h("div", { class: "tok-rule", "aria-live": "polite" });
    var segs = {};
    function bar(kind) {
      return h("div", { class: "tbar" + (kind === "out" ? " out" : "") }, ORDER[kind].map(function (k) {
        return (segs[k] = h("i", { style: "--n:" + SEG[k].n + ";--c:" + SEG[k].c, title: SEG[k].label + ": " + num(SEG[k].n) }, SEG[k].label));
      }));
    }
    var inBar = bar("in"), outBar = bar("out");
    var inBr = h("div", { class: "brackets" }), outBr = h("div", { class: "brackets out" });
    var naive = h("div", { class: "naive" });
    var buckets = h("div", { class: "buckets wait" }), cells = {};
    Object.keys(NAMES).forEach(function (k, i) {
      var colour = { input: "var(--agent)", output: "var(--agent)", cache_read: "var(--tool)", cache_write: "var(--chat)", reasoning: "var(--wait)" }[k];
      cells[k] = { box: h("div", { class: "bucket", style: "--i:" + i + ";--c:" + colour }), value: h("b", {}, "·"), note: h("span", {}, NAMES[k]) };
      cells[k].box.append(h("small", {}, k), cells[k].value, cells[k].note);
      buckets.append(cells[k].box);
    });
    var same = h("p", { class: "tok-same" });

    $("#tok").append(
      h("div", { class: "tok-top" },
        h("div", { class: "seg", role: "group", "aria-label": "Provider" }, tabs),
        h("div", { class: "seg", role: "group", "aria-label": "Step" }, stageBtns),
        h("div", { class: "tok-nav" }, back, fwd)),
      h("div", { class: "tok" },
        h("div", { class: "panel" }, h("h3", { style: "margin-bottom:.7rem" }, "What the provider sends back"), usage, rule),
        h("div", { class: "panel" },
          naive,
          h("div", { class: "tb-label" }, h("span", {}, "tokens sent"), h("b", {}, "12,000")), inBar, inBr,
          h("div", { class: "tb-label" }, h("span", {}, "tokens written"), h("b", {}, "800")), outBar, outBr)),
      h("div", { class: "panel", style: "margin-top:1.1rem" },
        h("div", { class: "file-h" }, h("h3", {}, "usage.py · one shape for every provider"), h("span", { class: "mark built" }, "in the code")),
        buckets, same));

    function span(field) {  // where a field's bracket sits under its bar, in percent
      var kind = SEG[field.covers[0]].bar, start = 0, width = 0;
      ORDER[kind].some(function (k) { if (k === field.covers[0]) return true; start += SEG[k].n; });
      field.covers.forEach(function (k) { width += SEG[k].n; });
      return { kind: kind, l: start / SIZE[kind] * 100, w: width / SIZE[kind] * 100 };
    }
    function hot(field, line, bracket, on) {
      line.classList.toggle("hot", on);
      if (bracket) bracket.classList.toggle("hot", on);
      field.covers.forEach(function (k) { segs[k].classList.toggle("hot", on); });
    }
    function draw() {
      stage = Math.max(0, Math.min(2, stage));
      var p = P[who];
      press(tabs, tabs[Object.keys(P).indexOf(who)]);
      press(stageBtns, stageBtns[stage]);
      back.disabled = stage === 0;
      fwd.disabled = stage === 2;

      var lit = {};
      p.fields.forEach(function (f) { if (stage > 0 || f.main || SEG[f.covers[0]].bar === "out") f.covers.forEach(function (k) { lit[k] = true; }); });
      Object.keys(segs).forEach(function (k) { segs[k].classList.toggle("off", !lit[k]); segs[k].classList.remove("hot"); });

      usage.replaceChildren(h("span", {}, p.api + " {"));
      inBr.replaceChildren(); outBr.replaceChildren();
      var slot = { "in": 0, out: 0 };
      p.fields.forEach(function (f) {
        var where = span(f), short = f.path.split(".").pop();
        var edge = where.kind === "out" || (where.l < 30 && where.w < 40) ? " left" : "";
        var bracket = h("div", { class: "brk" + edge, style: "--l:" + where.l + ";--w:" + where.w + ";--i:" + slot[where.kind]++ },
          h("span"), h("b", {}, short + " " + num(f.v)));
        (where.kind === "in" ? inBr : outBr).append(bracket);
        var shown = stage > 0 || f.main || (where.kind === "out" && f.covers.length === 2);
        var line = h("span", { class: "f" + (shown ? "" : " dim"), tabindex: "0" }, "  " + f.path + ": ", h("b", {}, num(f.v)),
          f.note ? h("small", {}, "   ← " + f.note) : null);
        ["mouseenter", "focus"].forEach(function (e) { line.addEventListener(e, function () { hot(f, line, bracket, true); }); });
        ["mouseleave", "blur"].forEach(function (e) { line.addEventListener(e, function () { hot(f, line, bracket, false); }); });
        usage.append(line);
        requestAnimationFrame(function () { bracket.classList.toggle("show", shown); });
      });
      usage.append(h("span", {}, "}"));

      var headline = p.fields[0].path;
      naive.className = "naive " + (stage === 0 ? (p.said === 12000 ? "ok" : "bad") : "ok");
      naive.replaceChildren(
        h("span", {}, stage === 0 ? h("code", {}, headline) : h("code", {}, "input"), stage === 0 ? " says" : " now says"),
        h("b", {}, num(stage === 0 ? p.said : 12000)),
        h("span", {}, stage === 0 && p.said !== 12000 ? "but 12,000 tokens were sent. Read as-is, input is 83% too low."
          : stage === 0 ? "and 12,000 tokens were sent. Cached tokens are already inside." : "for 12,000 tokens sent."));

      rule.innerHTML = stage === 0 ? p.first
        : stage === 1 ? '<span class="mark built">usage.py</span><br>' + p.rule
        : "Five names, OpenTelemetry's meanings: <code>input</code> counts every token sent, cached ones included. <code>output</code> counts every token written, reasoning included. The other three are subsets.";

      buckets.classList.toggle("wait", stage < 2);
      Object.keys(cells).forEach(function (k) {
        var cell = cells[k], has = k in p.norm;
        cell.box.classList.toggle("none", stage === 2 && !has);
        cell.note.textContent = stage === 2 && !has ? p.gaps[k] : NAMES[k];
        if (stage < 2) cell.value.textContent = "·";
        else if (has) tween(cell.value, p.norm[k]);
        else cell.value.textContent = "—";
      });
      same.textContent = stage === 2
        ? "Switch provider: input 12,000 · output 800 · cache_read 9,000 come out the same from all three. A dashed box is a count that provider's reader does not fill."
        : "Step to “One shape” to fill these.";
    }
    draw();
  }

  /* ============ 05 cost ============ */
  function costs() {
    var MODELS = [
      ["claude-opus-5-5", "anthropic"], ["claude-sonnet-5-5", "anthropic"], ["claude-haiku-5-5", "anthropic"], ["claude-fable-5-2", "anthropic"],
      ["gemini-2.5-pro", "gcp.gemini"], ["gemini-3.7-flash", "gcp.gemini"], ["gpt-6.2-sol", "openai"], ["deepseek-chat", "deepseek"]
    ];
    var calc = $("#calc"), sum = h("div", { class: "sum" }), say = h("p", { class: "cost-say", "aria-live": "polite" });
    var buttons = MODELS.map(function (m) {
      return h("button", { class: priceOf(m[0]) ? "" : "later", "aria-pressed": "false", onclick: function () { pick(m, this); } }, m[0]);
    });
    calc.append(h("div", { class: "models" }, buttons), sum, say);

    function pick(m, button) {
      press(buttons, button);
      var claude = m[1] === "anthropic", p = priceOf(m[0]);
      var t = { input: 12000, output: 800, cache_read: 9000, cache_write: claude ? 1000 : 0 };
      var fresh = t.input - t.cache_read - t.cache_write, d = rate;
      var rows = [
        ["fresh", num(fresh) + " × " + (p ? d(p[0]) : "?"), p && fresh * p[0] / 1e6, "var(--agent)"],
        ["cache read", "9,000 × " + (p ? d(p[2]) : "?"), p && 9000 * p[2] / 1e6, "var(--tool)"],
        ["cache write", num(t.cache_write) + " × 1.25 × " + (p ? d(p[0]) : "?"), p && t.cache_write * WRITE * p[0] / 1e6, "var(--chat)"],
        ["output", "800 × " + (p ? d(p[1]) : "?"), p && 800 * p[1] / 1e6, "var(--agent)"]
      ];
      sum.className = "sum" + (p ? "" : " empty");
      sum.replaceChildren.apply(sum, rows.map(function (r) {
        return h("div", { style: "--c:" + r[3] }, h("span", {}, r[0]), h("span", {}, r[1] + (p ? " / 1M" : "")), h("span", {}, p ? money(r[2]) : "—"));
      }).concat(h("div", { class: "total" }, h("span", {}, "gandalf.cost.usd"), h("span", {}, p ? money(cost(m[0], t)) : "left empty"))));
      say.innerHTML = p
        ? '<span class="mark built">in the code</span> Written on the span, priced at the model that answered.'
          + (claude ? "" : " Gemini's usage has no cache-write count, so those 1,000 tokens are priced as fresh input.")
        : '<span class="mark later">not yet</span> <code>' + m[0] + "</code> is not in prices.py, so <code>cost()</code> returns nothing and no dollars are written. "
          + "Its tokens are stored. Report 01 says to confirm the provider's pricing page before hard-coding, so the cost is left out, never guessed. "
          + "The Watch page's spend leaves these calls out.";
    }
    pick(MODELS[0], buttons[0]);

    /* the ledger: gemini-3.7-flash, whose price changes on 2027-01-01 in prices.LATER */
    var DAYS = ["Dec 29", "Dec 30", "Dec 31", "Jan 1", "Jan 2"], CHANGE = 3;
    var OLD = (40000 * 0.75 + 2000 * 3.75) / 1e6, NEW = (40000 * 1.5 + 2000 * 7.5) / 1e6;
    var mode = "write", today = 2;
    var modes = [["write", "Stored when written"], ["read", "Recomputed when read"]].map(function (m) {
      return h("button", { "aria-pressed": "false", onclick: function () { mode = m[0]; ledger(); } }, m[1]);
    });
    var day = h("b"), range = h("input", { type: "range", min: "0", max: "4", step: "1", value: "2", id: "ledger-day", "aria-label": "Today" });
    range.addEventListener("input", function () { today = +range.value; ledger(); });
    var body = h("tbody"), verdict = h("div", { class: "verdict", "aria-live": "polite" });
    $("#ledger").append(
      h("div", { class: "ledger-top" }, h("div", { class: "seg", role: "group", "aria-label": "When cost is worked out" }, modes)),
      h("div", { class: "range" }, h("label", { "for": "ledger-day" }, h("span", {}, "drag: today is"), day), range),
      h("div", { class: "scroll-x" }, h("table", { class: "ledger" },
        h("thead", {}, h("tr", {}, h("th", {}, "Day"), h("th", { class: "wide" }, "One call a day"), h("th", {}, "Cost shown"))), body)),
      verdict,
      h("p", { class: "note", style: "margin-top:.8rem" }, "One call a day, 40,000 tokens in and 2,000 out. A real case from prices.py: gemini-3.7-flash goes from $0.75 in / $3.75 out to $1.50 / $7.50 on 2027-01-01."));

    function ledger() {
      press(modes, modes[mode === "write" ? 0 : 1]);
      day.textContent = DAYS[today] + (today >= CHANGE ? " · new prices" : " · old prices");
      var now = today >= CHANGE ? NEW : OLD, december = 0;
      body.replaceChildren.apply(body, DAYS.map(function (name, i) {
        var stored = i < CHANGE ? OLD : NEW, shown = mode === "write" ? stored : now, cell = h("td");
        if (i <= today && i < CHANGE) december += shown;
        if (i > today) cell.textContent = "—";
        else if (shown !== stored) cell.append(h("s", {}, money(stored)), h("span", { class: "rew" }, money(shown)));
        else cell.append(h("span", { class: mode === "write" ? "kept" : "" }, money(shown)));
        return h("tr", { class: (i > today ? "future" : "") + (i === CHANGE ? " change" : "") },
          h("td", {}, name), h("td", { class: "wide" }, "40,000 in · 2,000 out"), cell);
      }));
      var rewritten = mode === "read" && today >= CHANGE;
      verdict.className = "verdict" + (rewritten ? " bad" : "");
      verdict.replaceChildren(
        h("span", {}, rewritten ? "December now reads double. Nothing about December changed."
          : mode === "read" ? "The two agree so far. Drag the day past Jan 1."
          : today >= CHANGE ? "What Gandalf does. December still reads what was paid. Only new calls use the new price."
          : "What Gandalf does. Each row keeps the dollars it was written with. Drag the day past Jan 1."),
        h("span", {}, "December ", h("b", {}, money(december))));
    }
    ledger();

    /* the price table */
    var head = h("tr", {}, ["Model", "Input", "Output", "Cache read", "", "Notes"].map(function (t) { return h("th", {}, t); }));
    var lines = Object.keys(PRICES).map(function (name) {
      var p = PRICES[name];
      return h("tr", {}, h("td", {}, name), h("td", {}, rate(p[0])), h("td", {}, rate(p[1])), h("td", {}, rate(p[2])),
        h("td", {}, h("span", { class: "mark built" }, "priced")), h("td", {}, PRICE_NOTES[name] || ""));
    });
    [["OpenAI models · gpt-6.2-sol by default"], ["DeepSeek models · deepseek-chat by default"]].forEach(function (m) {
      lines.push(h("tr", { class: "later" }, h("td", {}, m[0]), h("td", {}, "—"), h("td", {}, "—"), h("td", {}, "—"),
        h("td", {}, h("span", { class: "mark later" }, "not yet")), h("td", {}, "tokens stored · cost left empty until the pricing page is confirmed")));
    });
    $("#ptable").append(h("table", { class: "ptable", style: "min-width:44rem" }, h("thead", {}, head), h("tbody", {}, lines)));
  }

  /* ============ 06 store ============ */
  function store() {
    var ATTRS = [
      ["gen_ai.operation.name", '"execute_tool"', "text"],
      ["gen_ai.tool.name", '"outlook.send"', "text"],
      ["gandalf.rune.app", '"outlook"', "text"],
      ["gandalf.rune.ok", "true", "bool"],
      ["gandalf.rune.chars", "5", "number"],
      ["gandalf.home", '"/Users/…/home"', "route"],
      null,
      ["gen_ai.tool.call.arguments", '{"to": "mira@…", "body": "Thursday at 3…"}', "text"],
      ["gen_ai.tool.call.result", '"Sent."', "text"],
      ["gen_ai.input.messages", '[{"role": "user", …}]', "text"],
      ["outlook.password", '"●●●●●●●●"', "text"]
    ];
    var items = ATTRS.filter(Boolean), at = 0, timer = null;
    var left = h("div", { class: "gate-col" }), keptCol = h("div", { class: "gate-col" }), dropCol = h("div", { class: "gate-col" });
    var mid = h("div", { class: "gate-mid" }, h("code", {}, "kept(name, value)"));
    var count = h("span", { class: "count" });
    var nodes = [];
    ATTRS.forEach(function (a) {
      if (!a) { left.append(h("p", { class: "sep" }, "suppose a later change also set these")); return; }
      var node = h("div", { class: "attr" + (ATTRS.indexOf(a) > 6 ? " what" : "") }, h("span", {}, a[0]), h("span", {}, a[1]));
      nodes.push(node);
      left.append(node);
    });
    var run = h("button", { class: "btn go", onclick: function () { if (at >= items.length) reset(); all(); } }, "Export this span →");
    var one = h("button", { class: "btn", onclick: function () { clearInterval(timer); timer = null; step(); } }, "One attribute");
    var again = h("button", { class: "btn", onclick: reset }, "Reset");

    $("#gate").append(
      h("div", { class: "gate-btns" }, run, one, again, count),
      h("div", { class: "gate" },
        h("div", {}, h("h3", {}, "span.attributes · execute_tool outlook.send"), left),
        mid,
        h("div", { class: "gate-out" },
          h("div", {}, h("h3", {}, "written to spans.attributes"), keptCol),
          h("div", {}, h("h3", { style: "color:var(--drop)" }, "dropped"), dropCol))));

    function tally() {
      var k = $$(".kept", keptCol).length, d = dropCol.children.length;
      count.textContent = at ? k + " kept · " + d + " dropped" : items.length + " attributes waiting";
      one.disabled = at >= items.length;
    }
    function step() {
      if (at >= items.length) return;
      var a = items[at], node = nodes[at++];
      node.classList.add("sent");
      if (a[2] === "route") keptCol.append(h("div", { class: "attr routed" }, h("span", {}, a[0]), h("span", {}, "picks the file · not stored")));
      else if (kept(a[0], a[2])) keptCol.append(h("div", { class: "attr kept" }, h("span", {}, a[0]), h("span", {}, a[1])));
      else dropCol.append(h("div", { class: "attr dropped" }, h("span", {}, a[0]), h("span", {}, "not in KEPT")));
      if (!calm) { mid.classList.add("busy"); setTimeout(function () { mid.classList.remove("busy"); }, 260); }
      tally();
    }
    function all() {
      clearInterval(timer);
      if (calm) { while (at < items.length) step(); return; }
      step();
      timer = setInterval(function () { step(); if (at >= items.length) { clearInterval(timer); timer = null; } }, 430);
    }
    function reset() {
      clearInterval(timer); timer = null; at = 0;
      nodes.forEach(function (n) { n.classList.remove("sent"); });
      keptCol.replaceChildren(); dropCol.replaceChildren();
      tally();
    }
    tally();

    /* try a name */
    var input = h("input", { type: "text", value: "gen_ai.input.messages", spellcheck: "false", autocapitalize: "off", autocomplete: "off",
                             "aria-label": "Attribute name", list: "kept-names" });
    var kind = h("select", { "aria-label": "Its value is" },
      h("option", { value: "text" }, "value: text"), h("option", { value: "number" }, "value: a number"), h("option", { value: "bool" }, "value: true / false"));
    var out = h("div", { class: "try-out", "aria-live": "polite" });
    var QUICK = [["gandalf.cost.usd", "number"], ["gen_ai.input.messages", "text"], ["gandalf.context.runes", "number"], ["gandalf.context.note", "text"],
                 ["error.type", "text"], ["error.message", "text"], ["gen_ai.tool.call.arguments", "text"], ["gandalf.keyhole.given", "bool"]];
    function check() {
      var name = input.value.trim(), ok = kept(name, kind.value), context = name.indexOf("gandalf.context.") === 0 && KEPT.indexOf(name) < 0;
      out.className = "try-out " + (name ? (ok ? "kept" : "dropped") : "");
      out.innerHTML = !name ? "Type an attribute name."
        : ok && context ? "<b>kept</b> · a <code>gandalf.context.*</code> name with a number: the prompt's split by part."
        : ok ? "<b>kept</b> · <code>" + esc(name) + "</code> is in store.KEPT."
        : context ? "<b>dropped</b> · <code>gandalf.context.*</code> is kept only when the value is a number."
        : "<b>dropped</b> · <code>" + esc(name) + "</code> is not in store.KEPT. Storing it would take a code change.";
    }
    function esc(s) { return s.replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
    input.addEventListener("input", check);
    kind.addEventListener("change", check);
    $("#try").append(
      h("div", { class: "try" }, input, kind),
      h("datalist", { id: "kept-names" }, KEPT.map(function (k) { return h("option", { value: k }); })),
      out,
      h("div", { class: "quick" }, QUICK.map(function (q) {
        return h("button", { onclick: function () { input.value = q[0]; kind.value = q[1]; check(); } }, q[0]);
      })),
      h("p", { class: "note", style: "margin-top:.8rem" }, KEPT.length + " names are on the list. This box runs the same rule as store.kept()."));
    check();
  }

  /* ============ 07 watch ============ */
  function watch() {
    var SQL = {
      tiles: "<b>select</b> total(<b>case when</b> date(started, 'localtime') = date('now', 'localtime') <b>then</b> cost <b>end</b>),\n       total(<b>case when</b> <i>this month</i> <b>then</b> cost <b>end</b>)\n<b>from</b> model_calls\n\n<b>select</b> count(*), avg(outcome = 'answered'), avg(ms), avg(moves),\n       total(repeats), total(rejected)\n<b>from</b> turns <b>where</b> started >= ?",
      daily: "<b>select</b> date(started, 'localtime') <b>as</b> day, total(cost), total(input),\n       total(output), total(cache_read), count(*) <b>as</b> calls\n<b>from</b> model_calls\n<b>where</b> date(started, 'localtime') > date('now', 'localtime', '-30 days')\n<b>group by</b> day",
      parts: "<b>select</b> substr(key, 17) <b>as</b> part, avg(value) <b>as</b> tokens\n<b>from</b> (<b>select</b> attributes <b>from</b> spans <b>where</b> name <b>like</b> 'chat %'\n      <b>order by</b> started <b>desc limit</b> 50), json_each(attributes)\n<b>where</b> key <b>like</b> 'gandalf.context.%'\n  <b>and</b> key != 'gandalf.context.used_ratio'\n<b>group by</b> part <b>order by</b> tokens <b>desc</b>",
      turns: "<b>select</b> started, ms, ok, outcome, moves, spell,\n  (<b>select</b> total(cost) <b>from</b> model_calls <b>where</b> trace = turns.trace) <b>as</b> cost,\n  (<b>select</b> total(ms) <b>from</b> model_calls <b>where</b> trace = turns.trace) <b>as</b> model_ms,\n  (<b>select</b> total(ms) <b>from</b> rune_casts <b>where</b> trace = turns.trace)\n    - <i>approval waits inside those casts</i> <b>as</b> rune_ms,\n  (<b>select</b> total(ms) <b>from</b> spans <b>where</b> trace = turns.trace\n    <b>and</b> name = 'approval') <b>as</b> wait_ms\n<b>from</b> turns <b>order by</b> started <b>desc limit</b> 15\n\n<i>-- Gandalf's own time = ms - model_ms - rune_ms - wait_ms, in watch.js</i>",
      runes: "<b>select</b> rune, count(*) <b>as</b> calls, sum(ok = 0) <b>as</b> failures,\n       avg(ms), max(ms) <b>as</b> slowest, avg(chars), total(clipped)\n<b>from</b> rune_casts <b>where</b> started >= ?\n<b>group by</b> rune <b>order by</b> calls <b>desc</b>",
      fires: "<b>select</b> coalesce(json_extract(attributes, '$.\"gandalf.fire.name\"'), substr(name, 6)) <b>as</b> fire,\n       count(*), sum(ok = 0) <b>as</b> failures, avg(ms),\n       avg(json_extract(attributes, '$.\"gandalf.fire.late_s\"')) <b>as</b> late_s,\n       max(started) <b>as</b> last, ok <b>as</b> last_ok\n<b>from</b> spans <b>where</b> name <b>like</b> 'fire %' <b>and</b> started >= ?\n<b>group by</b> fire <b>order by</b> last <b>desc</b>",
      alerts: "<i>-- report.alerts(), over the same rows</i>\nbudget   month > budget, or on course to pass it\ncontext  a chat's gandalf.context.used_ratio > 0.8\nrune     <b>select</b> rune <b>from</b> (<i>each rune's last 3 casts</i>)\n         <b>group by</b> rune <b>having</b> count(*) = 3 <b>and</b> sum(ok) = 0\nfire     a fire whose last lighting has ok = 0"
    };
    var ALERTS = {
      budget: "This month's spend, $21.40, is past the $20.00 budget.",
      context: "Trip planning is 84% full.",
      rune: "browser.click failed its last 3 casts.",
      fire: "Signal Fire morning_brief failed when it was last lit."
    };
    var tripped = {};
    function card(key, title) {
      var sql = h("pre", { class: "sql", html: SQL[key] });
      var button = h("button", { class: "sqlb", "aria-expanded": "false", onclick: function () {
        var open = sql.classList.toggle("open");
        button.setAttribute("aria-expanded", String(open));
      } }, "SQL");
      var box = h("section", { class: "w-card" }, h("header", {}, h("h3", {}, title), button));
      box.append.apply(box, Array.prototype.slice.call(arguments, 2));
      box.append(sql);
      return box;
    }
    function table(heads, rows) {
      return h("div", { class: "scroll-x" }, h("table", { class: "w-table" },
        h("thead", {}, h("tr", {}, heads.map(function (t) { return h("th", {}, t); }))),
        h("tbody", {}, rows.map(function (r) { return h("tr", {}, r.map(function (c) { return h("td", {}, c); })); }))));
    }

    var alertList = h("ul", { class: "w-alerts" }), none = h("p", { class: "w-none" }, "No alerts. Trip one above.");
    var month = h("b", {}, "$9.20"), monthNote = h("small", {}, "of $20.00 · on course for $17.83");
    var meter = h("div", { class: "w-meter" }, h("i", { style: "--share:0.46" }));
    function tile(label, value, note, extra) { return h("div", { class: "w-tile" }, h("small", {}, label), value, note, extra); }
    var tiles = card("tiles", "Spend and turns", h("div", { class: "w-tiles" },
      tile("Today", h("b", {}, "$0.84")), tile("This month", month, monthNote, meter),
      tile("Turns", h("b", {}, "212"), h("small", {}, "96% answered · p95 14.2 s")),
      tile("Thumbs", h("b", {}, "31 up"), h("small", {}, "3 down"))));

    var bars = [];
    for (var i = 0; i < 30; i++) {
      var v = i === 29 ? 0.84 : Math.round((0.12 + 0.95 * Math.abs(Math.sin(i * 1.9 + 0.6)) * (i % 7 > 4 ? 0.35 : 1)) * 100) / 100;
      bars.push(h("i", { style: "--share:" + v / 1.1 + ";--i:" + i, title: (i === 29 ? "today" : 29 - i + " days ago") + ": $" + v.toFixed(2) }));
    }
    var daily = card("daily", "Spend, the last 30 days", h("div", { class: "w-bars" }, bars),
      h("div", { class: "w-cap" }, h("span", {}, "Nov 17"), h("span", {}, "busiest day $1.07"), h("span", {}, "today")));

    var PARTS = [["runes", 3950], ["talk", 1888], ["rules", 1410], ["chronicle", 840], ["soul", 620], ["spells", 190], ["rest", 132], ["fires", 90]];
    var chatUsed = h("td", {}, "41%"), chatRow = h("tr", {}, h("td", {}, "Trip planning"), chatUsed, h("td", {}, "2 min ago"));
    var parts = card("parts", "What fills the window",
      h("div", { class: "w-stack" }, PARTS.map(function (p, n) { return h("i", { style: "--n:" + p[1] + ";--tint:" + (92 - n * 11) + "%", title: p[0] + " " + num(p[1]) }); })),
      h("ul", { class: "w-leg" }, PARTS.map(function (p, n) { return h("li", { style: "--tint:" + (92 - n * 11) + "%" }, p[0] + " " + num(p[1])); })),
      h("div", { class: "scroll-x", style: "margin-top:.8rem" }, h("table", { class: "w-table", style: "min-width:0" },
        h("thead", {}, h("tr", {}, h("th", {}, "Chat"), h("th", {}, "Context used"), h("th", {}, "Last"))),
        h("tbody", {}, chatRow, h("tr", {}, h("td", {}, "Inbox triage"), h("td", {}, "12%"), h("td", {}, "1 h ago"))))));

    var TURNS = [
      { when: "2 min ago", what: "answered", ms: 9400, model: 5330, rune: 1170, wait: 2720, cost: 0.11, me: true },
      { when: "14 min ago", what: "answered", ms: 3100, model: 2700, rune: 280, wait: 0, cost: 0.04 },
      { when: "1 h ago", what: "/morning_brief", ms: 12800, model: 7900, rune: 4500, wait: 0, cost: 0.19 },
      { when: "2 h ago", what: "out of moves", ms: 21400, model: 14100, rune: 6600, wait: 0, cost: 0.47, bad: true },
      { when: "3 h ago", what: "answered", ms: 6200, model: 3300, rune: 900, wait: 1800, cost: 0.07 },
      { when: "5 h ago", what: "answered", ms: 1900, model: 1750, rune: 0, wait: 0, cost: 0.03 }
    ];
    var toast = h("p", { class: "w-toast", role: "status" });
    var turns = card("turns", "Recent turns",
      h("div", { class: "w-turns" }, TURNS.map(function (t) {
        var own = t.ms - t.model - t.rune - t.wait;
        return h("button", { class: "w-turn" + (t.bad ? " bad" : "") + (t.me ? " me" : ""), onclick: function () {
          toast.classList.remove("show");
          void toast.offsetWidth;
          toast.innerHTML = "Rows do not open. One bar per turn is all the page has: a trace viewer is <a href=\"#later\">not built yet</a>."
            + (t.me ? " This bar is the turn from section 03." : "");
          toast.classList.add("show");
        } },
          h("span", {}, t.when + " · " + t.what),
          h("span", { class: "w-track", style: "--share:" + t.ms / 21400 },
            [["chat", t.model, "Model"], ["tool", t.rune, "Runes"], ["wait", t.wait, "Waiting for you"], ["own", own, "Gandalf"]].map(function (p) {
              return p[1] > 0 ? h("i", { style: "--n:" + p[1] + ";--c:var(--" + p[0] + ")", title: p[2] + ": " + num(p[1]) + " ms" }) : null;
            })),
          h("span", {}, (t.ms / 1000).toFixed(1) + " s · $" + t.cost.toFixed(2)));
      })),
      h("ul", { class: "w-leg keys" }, [["chat", "Model"], ["tool", "Runes"], ["wait", "Waiting for you"], ["own", "Gandalf"]].map(function (k) {
        return h("li", { style: "--c:var(--" + k[0] + ")" }, k[1]);
      })),
      toast);

    var runes = card("runes", "Runes", table(["Rune", "Calls", "Failed", "Avg", "Slowest", "Result", "Clipped"], [
      ["outlook.inbox", "48", "0", "0.6 s", "1.9 s", "2.3K chars", "0"],
      ["web.search", "37", "1", "1.2 s", "4.0 s", "3.1K chars", "0"],
      ["browser.read", "22", "0", "0.9 s", "3.3 s", "6.8K chars", "9"],
      ["browser.click", "14", "1", "0.4 s", "2.2 s", "38 chars", "0"],
      ["files.read", "11", "0", "12 ms", "40 ms", "1.4K chars", "2"]
    ]));
    var fires = card("fires", "Signal Fires", table(["Fire", "Lit", "Failed", "Avg", "Late", "Last"], [
      ["morning brief", "16", "0", "12.4 s", "2 s", "1 h ago"],
      ["inbox sweep", "61", "1", "6.1 s", "1 s", "22 min ago"]
    ]));
    var clickRow = $$("tbody tr", runes)[3], fireRow = $$("tbody tr", fires)[0];
    var alertsCard = card("alerts", "Alerts · four kinds, shown as notices and as the sidebar count", alertList, none);

    var buttons = Object.keys(ALERTS).map(function (k) {
      return h("button", { "aria-pressed": "false", onclick: function () {
        tripped[k] = !tripped[k];
        this.setAttribute("aria-pressed", String(!!tripped[k]));
        apply();
      } }, { budget: "budget passed", context: "chat past 80%", rune: "rune fails 3 times", fire: "fire failed" }[k]);
    });

    function apply() {
      var on = Object.keys(ALERTS).filter(function (k) { return tripped[k]; });
      alertList.replaceChildren.apply(alertList, on.map(function (k) { return h("li", {}, ALERTS[k]); }));
      none.hidden = on.length > 0;
      $(".mock-bar span").textContent = on.length ? on.length + (on.length === 1 ? " alert" : " alerts") : "no alerts";
      month.textContent = tripped.budget ? "$21.40" : "$9.20";
      monthNote.textContent = tripped.budget ? "of $20.00 · on course for $41.46" : "of $20.00 · on course for $17.83";
      meter.className = "w-meter" + (tripped.budget ? " over" : "");
      meter.firstChild.style.setProperty("--share", tripped.budget ? 1 : 0.46);
      tiles.classList.toggle("hit", !!tripped.budget);
      chatUsed.textContent = tripped.context ? "84%" : "41%";
      chatRow.classList.toggle("hit", !!tripped.context);
      parts.classList.toggle("hit", !!tripped.context);
      clickRow.children[2].textContent = tripped.rune ? "4" : "1";
      clickRow.classList.toggle("hit", !!tripped.rune);
      runes.classList.toggle("hit", !!tripped.rune);
      fireRow.children[2].textContent = tripped.fire ? "1" : "0";
      fireRow.children[5].textContent = tripped.fire ? "1 h ago · failed" : "1 h ago";
      fireRow.classList.toggle("hit", !!tripped.fire);
      fires.classList.toggle("hit", !!tripped.fire);
    }

    $("#mock").append(
      h("div", { class: "trip" }, h("span", {}, "Trip an alert:"), buttons),
      h("div", { class: "mock" },
        h("div", { class: "mock-bar" }, h("i"), h("i"), h("i"), h("b", {}, "Watch"), "· sample numbers, real queries", h("span", {}, "no alerts")),
        h("div", { class: "mock-body" },
          alertsCard, tiles, h("div", { class: "w-2" }, daily, parts), turns, h("div", { class: "w-2" }, runes, fires),
          h("p", { class: "w-also" }, "Also on the real page: models this month, approvals and average wait, everything else by span name, and the process (memory, CPU, open files, started programs, file sizes, the commit running now)."))));
    apply();
  }

  /* ============ 08 privacy ============ */
  function privacy() {
    var CROSS = [
      ["The user's message", "“Tell Mira that Thursday works for me.”", "invoke_agent gandalf", "moves 3 · casts 2 · outcome answered · 9,400 ms"],
      ["The prompt sent to the model", "Soul, rules, every rune, the Chronicle, the whole conversation so far…", "chat claude-opus-5-5", "input_tokens 8,412 · output_tokens 88 · cost.usd 0.035408"],
      ["Mail read by outlook.inbox", "From Mira: “Are you free Thursday at 3? I can book the small room if so…”", "execute_tool outlook.inbox", "ok true · chars 2,310 · clipped false · 630 ms"],
      ["Arguments to outlook.send", "to: mira@… · body: “Thursday at 3 works. See you then.”", "execute_tool outlook.send · approval", "ok true · approval.granted true · waited 2,720 ms"],
      ["A Strong Box value", "a saved password  ●●●●●●●●●●●●", "", "nothing, in any mode"],
      ["The reply", "“Done. I told Mira that Thursday at 3 works.”", "chat claude-opus-5-5", "output_tokens 61 · finish_reasons end_turn"]
    ];
    var rows = CROSS.map(function (c) {
      var row = h("button", { class: "cross-row", "aria-label": c[0] + ". Telemetry keeps: " + c[3] },
        h("div", { class: "raw" }, h("small", {}, c[0]), h("p", {}, c[1])),
        h("div", { class: "wall" }, h("i", {}, "KEPT")),
        h("div", { class: "got" + (c[2] ? "" : " nil") }, h("small", {}, c[2] || "no span attribute"), c[3]));
      row.addEventListener("click", function () { rows.forEach(function (r) { r.classList.toggle("on", r === row && !row.classList.contains("on")); }); });
      return row;
    });
    put($("#cross"), [
      h("div", { class: "cross-head" }, h("span", {}, "what happened"), h("span"), h("span", {}, "what telemetry.db holds")),
      rows,
      h("p", { class: "note", style: "margin-top:.6rem" }, "Hover or tap a row. The words on the left never cross. Lengths and counts stand in for them.")]);

    var SW = {
      prompts: "Prompts: no switch. The prompt's size is kept as input_tokens and as the split by part.",
      replies: "Replies: no switch. The reply's size is kept as output_tokens.",
      details: "Tool details (file names, URLs, commands): no switch. Only the rune's name is kept.",
      output: "Tool output: no switch. Its length is kept as gandalf.rune.chars."
    };
    var say = $("#sw-say");
    $$("#switches .sw").forEach(function (b) {
      b.addEventListener("click", function () {
        b.classList.remove("nudge");
        void b.offsetWidth;
        b.classList.add("nudge");
        say.textContent = SW[b.dataset.k] + " Plan section 7 still asks whether any content is ever kept.";
      });
    });

    var RULES = [
      [1, "Content capture is off by default", "built", "Only allow-listed counts, timings and names reach the store. Lengths stand in for text, like gandalf.rune.chars."],
      [2, "A separate switch for each kind of content", "later", "No switches exist. Plan section 7 still asks whether any content is ever kept."],
      [3, "Secrets never enter telemetry, in any mode", "part", "The name allow-list is built, and a test proves a secret never reaches the file. The value scrubber for token-shaped strings is not built."],
      [4, "Allow-list attributes, do not deny-list them", "built", "store.KEPT. An attribute is stored only if its name is in the set. A new one needs a code change."],
      [5, "Classify every field by sensitivity", "paper", "Mozilla's four tiers: technical, interaction, activity, highly sensitive. The code has one list, not tiers."],
      [6, "Hash identifiers with a per-install key", "paper", "A keyed hash for contacts, domains and paths. Nothing in watch/ hashes. Rune, thread and fire names are kept as they are."],
      [7, "Opaque ids only in exported fields", "paper", "Nothing is exported today. The chat id on gen_ai.conversation.id is random hex, not a name or an address."],
      [8, "Local only by default", "built", "The only exporter writes SQLite on this machine. There is no network exporter to point anywhere."],
      [9, "Retention limits, enforced by a delete", "built", "sweep.py deletes spans older than 30 days, after summing their model calls into daily. It runs on the first write of each day."],
      [10, "Let the owner see exactly what is recorded", "part", "The Watch page shows sums. Raw recent rows, the active flags and the retention policy are not on a page yet."],
      [11, "Telemetry is not the audit log", "built", "The Record is separate, append-only and never expired. Its entries carry the trace id. Telemetry copies none of their content."],
      [12, "Untrusted config cannot turn telemetry on", "paper", "There is nothing to turn on yet: no content switch and no remote endpoint."],
      [13, "Exceptions leak content", "built", "watch.span() keeps a failure as its kind, the exception's class name, and never its message."],
      [14, "Child processes do not inherit telemetry config", "paper", "The tracer is set up in code by watch.start(), not through OTEL_* environment variables."]
    ];
    var LABEL = { built: "in the code", later: "not yet", part: "part", paper: "rule only" };
    var ruleSay = $("#rule-say");
    var chips = RULES.map(function (r) {
      return h("button", { class: "rule", "aria-pressed": "false", onclick: function () {
        press(chips, this);
        ruleSay.replaceChildren(h("b", {}, "Rule " + r[0] + ". " + r[1] + ". "), r[3]);
      } }, h("span", { class: "n" }, r[0]), h("span", { class: "t" }, r[1]), h("span", { class: "mark " + r[2] }, LABEL[r[2]]));
    });
    put($("#rules"), chips);
    chips[3].click();
  }

  /* ============ 09 record ============ */
  function record() {
    var A = "5b8e0d3a9c1f47e2a6b0d4c8e1f35a79", B = "c07d19e4b2a8436f9d5e0c7a1b3f6e24";
    var LINES = [
      { at: "07:00:02", ev: "signal_fire", body: '"name": "morning_brief"', trace: null },
      { at: "09:14:31", ev: "thread_cast", body: '"app": "notion", "tool": "create_page", "inputs": {…}, "approved": true', trace: B },
      { at: "09:14:36", ev: "casting", body: '"request": "Save these notes to Notion", "wove": ["notion.create_page"], "answer": "Saved…"', trace: B },
      { at: "22:21:09", ev: "casting", body: '"request": "Tell Mira that Thursday works for me.", "wove": ["outlook.inbox", "outlook.send"], "answer": "Done. I told Mira…"', trace: A }
    ];
    var SP = [
      [B, "invoke_agent gandalf", 6180], [B, "chat claude-opus-5-5", 2400], [B, "execute_tool notion.create_page", 1950], [B, "chat claude-opus-5-5", 1700],
      [A, "invoke_agent gandalf", 9400], [A, "chat claude-opus-5-5", 2100], [A, "execute_tool outlook.inbox", 630], [A, "chat claude-opus-5-5", 1840],
      [A, "execute_tool outlook.send", 3260], [A, "approval", 2720], [A, "chat claude-opus-5-5", 1390]
    ];
    var CHATS = [[7950, 70], [8480, 44], [8412, 88], [9120, 142], [9264, 61]];  // the five model calls of that day
    var dayCost = 0, dayIn = 0, dayOut = 0;
    CHATS.forEach(function (c) { dayIn += c[0]; dayOut += c[1]; dayCost += cost("claude-opus-5-5", { input: c[0], output: c[1] }); });

    var swept = false, picked = null;
    var short = function (t) { return t.slice(0, 8) + "…"; };
    var say = h("div", { class: "rec-say", "aria-live": "polite" });
    var when = h("span", { class: "when" });
    var lines = LINES.map(function (l) {
      return h("button", { "aria-pressed": "false", onclick: function () { picked = l; draw(); } },
        '{"at": "2026-12-16T' + l.at + '+00:00", "event": ', h("span", { class: "ev" }, '"' + l.ev + '"'), ", " + l.body + ", ",
        l.trace ? h("span", { class: "tr" }, '"trace": "' + short(l.trace) + '"') : h("span", { class: "notr" }, "no trace field"), "}");
    });
    var rows = SP.map(function (s) {
      return h("tr", {}, h("td", {}, short(s[0])), h("td", {}, s[1]), h("td", {}, num(s[2])), h("td", {}, "1"));
    });
    var dailyRow = h("tr", { class: "daily" }, h("td", { colspan: "4" },
      "daily · 2026-12-16 · claude-opus-5-5 · 5 calls · " + num(dayIn) + " in · " + num(dayOut) + " out · " + money(dayCost)));
    var body = h("tbody", {}, rows);
    var jump = h("button", { class: "btn", "aria-pressed": "false", onclick: function () { swept = !swept; draw(); } }, "Jump 31 days ahead →");

    $("#rec").append(
      h("div", { class: "rec-top" }, jump, when),
      h("div", { class: "rec" },
        h("div", { class: "panel" },
          h("div", { class: "file-h" }, h("b", {}, "{home}/record.jsonl"), h("span", { class: "chip" }, "append-only · never expires")),
          h("div", { class: "jl" }, lines),
          h("p", { class: "note", style: "margin-top:.8rem" }, "Sample lines. The Record keeps the words: it is the audit log.")),
        h("div", { class: "panel" },
          h("div", { class: "file-h" }, h("b", {}, "{home}/telemetry.db · spans"), h("span", { class: "chip" }, "30 days · no words")),
          h("div", { class: "scroll-x" }, h("table", { class: "sp" },
            h("thead", {}, h("tr", {}, h("th", {}, "trace"), h("th", {}, "name"), h("th", {}, "ms"), h("th", {}, "ok"))), body)),
          say)));

    function draw() {
      jump.setAttribute("aria-pressed", String(swept));
      jump.textContent = swept ? "← Back to today" : "Jump 31 days ahead →";
      jump.classList.toggle("go", !swept);
      when.textContent = swept ? "2027-01-16 · the sweep has run" : "2026-12-16 · today";
      press(lines, picked ? lines[LINES.indexOf(picked)] : null);
      var hits = 0;
      SP.forEach(function (s, i) {
        var hit = !swept && picked && picked.trace === s[0];
        hits += hit ? 1 : 0;
        rows[i].className = swept ? "swept" : hit ? "hit" : "";
      });
      if (swept && !dailyRow.parentNode) body.append(dailyRow);
      if (!swept && dailyRow.parentNode) dailyRow.remove();
      if (!picked) say.textContent = swept ? "Every span from that day is gone. The audit lines on the left are all still there." : "Pick a Record line to follow its trace id into the spans.";
      else if (!picked.trace) say.innerHTML = "No trace to follow. <b>signal_fire</b> is noted before the fire's span opens, so there was no current trace to carry.";
      else say.innerHTML = "<b>select</b> name, ms, ok <b>from</b> spans <b>where</b> trace = '" + short(picked.trace) + "'<br>→ "
        + (swept ? "0 rows. The spans were swept after 30 days. The audit line remains, and the day's spend lives on in <b>daily</b>."
                 : hits + " rows: the timings behind that one audit line.");
    }
    picked = LINES[3];
    draw();
  }

  /* ============ 10 not yet ============ */
  function later() {
    var GROUPS = [["all", "All"], ["short", "Stopped short"], ["wait", "Waiting on a decision or a fact"], ["step7", "Plan step 7"], ["principle", "Left out on principle"]];
    var ITEMS = [
      { g: "short", t: "Secret scrubber", code: "scrub.py",
        why: "Step 1 stopped at the allow-list in store.KEPT.",
        has: "The allow-list drops every unlisted attribute. A test proves a Strong Box value never reaches the store.",
        not: "A last-step scrubber that drops any value the Strong Box holds, and token-shaped strings.",
        from: "plan §5, §6 step 1 · report 05 rule 3" },
      { g: "wait", t: "Content-capture switches",
        why: "Plan section 7 still asks whether any content is ever kept. That is Krishna's call.",
        has: "Content is never stored.",
        not: "One switch each for prompts, replies, tool details and tool output, in the home's settings.",
        from: "plan §4, §7 · report 05 rules 1–2" },
      { g: "short", t: "Raw-rows page",
        why: "The Watch page was built as sums. The raw view report 05 asked for was not.",
        has: "The spans exist in telemetry.db. Watch shows aggregates over them.",
        not: "A page of recent raw rows, so the owner sees exactly what is recorded.",
        from: "report 05 rule 10 · plan §4" },
      { g: "principle", t: "OpenTelemetry metrics SDK",
        why: "Report 03: derive dashboards from events. Do not keep a parallel metrics pipeline.",
        has: "Every number on the Watch page is SQL over spans.",
        not: "The gen_ai.client.* counters and histograms from report 01.",
        from: "report 03 principle 8 · plan §2" },
      { g: "step7", t: "Time to first token",
        why: "Plan step 7, and only once streaming exists. The minds wait for the whole reply.",
        has: "Each chat span's whole duration.",
        not: "Time to first token and tokens per second.",
        from: "plan §6 step 7 · report 01 §1.2" },
      { g: "short", t: "Git version on each span",
        why: "process.py shows the live commit on the Watch page. The events themselves are not stamped.",
        has: "The commit running now, read by git when the page loads.",
        not: "service.version on every span, so an old number can be tied to the build that made it.",
        from: "plan §2 principle 7 · report 03 principle 10" },
      { g: "wait", t: "OpenAI and DeepSeek pricing",
        why: "Report 01 read OpenAI's cache pricing through a summarising fetch and says to confirm it on the pricing page before hard-coding.",
        has: "Tokens stored for every call, in the same five buckets.",
        not: "gandalf.cost.usd on those calls. Their spend is missing from the Watch page.",
        from: "report 01 §4.2, §6 · prices.py" },
      { g: "short", t: "Session trace viewer",
        why: "Report 05 stage 2 points at Jaeger or Phoenix for a waterfall, and neither is wired up.",
        has: "The chat fold shows a turn's tool calls. Watch shows one bar per turn.",
        not: "A waterfall you can open for one turn or one chat.",
        from: "report 05 stage 2 · report 02" },
      { g: "step7", t: "Evals on kept traces",
        why: "Plan step 7. Rich evals need content, and content is off.",
        has: "Thumbs up and down on an answer, kept in scores beside the trace.",
        not: "Scorers that run over stored traces.",
        from: "plan §6 step 7 · report 02" },
      { g: "step7", t: "Jaeger or Phoenix OTLP export",
        why: "Plan step 7 and report 05 stage 2. It needs another process and an opt-in endpoint.",
        has: "The SQLite exporter only. Nothing leaves the machine by default.",
        not: "An OTLP exporter as an optional extra, pointed at a local backend.",
        from: "plan §6 step 7 · report 05 stage 2" },
      { g: "short", t: "Browser step measurement on Gandalf's own browser",
        why: "engine/steps.py measures only the Incantation Engine's steps. Native browser runes do not pass through it.",
        has: "Engine steps: a span each, with the action and whether the locator was found. Native browser runes: one execute_tool span each (name, ok, duration, result size).",
        not: "A found-or-missed child span under each native browser rune.",
        from: "engine/steps.py · report 04 §9" }
    ];
    var cards = ITEMS.map(function (it, i) {
      return h("article", { class: "later-card", "data-g": it.g },
        h("div", { class: "top-l" }, h("span", { class: "n" }, (i < 9 ? "0" : "") + (i + 1) + " / 11"), h("span", { class: "mark later" }, "not yet")),
        h("h4", {}, it.t, it.code ? [" ", h("code", {}, it.code)] : null),
        h("p", { class: "why" }, it.why),
        h("dl", {},
          h("div", {}, h("dt", { class: "has", title: "in the code" }), h("dd", {}, it.has)),
          h("div", {}, h("dt", { class: "not", title: "not yet" }), h("dd", {}, it.not))),
        h("p", { class: "from" }, it.from));
    });
    var buttons = GROUPS.map(function (g) {
      var n = g[0] === "all" ? ITEMS.length : ITEMS.filter(function (it) { return it.g === g[0]; }).length;
      return h("button", { "aria-pressed": "false", onclick: function () {
        press(buttons, this);
        cards.forEach(function (c) { c.hidden = g[0] !== "all" && c.dataset.g !== g[0]; });
      } }, g[1], h("span", {}, n));
    });
    put($("#filters"), buttons);
    put($("#laters"), cards);
    buttons[0].click();
  }

  [chrome, reports, stack, spans, tokens, costs, store, watch, privacy, record, later].forEach(function (part) {
    try { part(); } catch (problem) { console.error(part.name, problem); }
  });
})();
