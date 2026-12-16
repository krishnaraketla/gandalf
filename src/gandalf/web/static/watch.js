// The Watch page: spend, tokens, context, timings and alerts, from the home's telemetry (GET /watch).
// The charts are plain elements: each bar carries its share as --share and the stylesheet sizes it.
import { $, ago, el, icon, json, pairs } from "./dom.js";

const money = dollars => `$${(dollars || 0).toFixed(2)}`;
const number = n => new Intl.NumberFormat([], { notation: "compact", maximumFractionDigits: 1 }).format(n || 0);
const time = ms => (ms == null ? "–" : ms < 1000 ? `${Math.round(ms)} ms` : `${(ms / 1000).toFixed(1)} s`);
const share = part => (part == null ? "–" : `${Math.round(part * 100)}%`);
const date = day => new Date(`${day}T00:00`).toLocaleDateString([], { day: "numeric", month: "short" });

function bar(cls, fraction, title = "") {
  const node = el("span", cls);
  node.style.setProperty("--share", Math.max(0, fraction || 0));
  node.title = title;
  return node;
}

function tile(label, value, note, fraction) {
  const node = el("div", "watch-tile");
  node.append(el("small", "", label), el("b", "", value), el("small", "", note));
  if (fraction !== undefined) node.append(bar(`watch-meter${fraction > 1 ? " over" : ""}`, Math.min(fraction, 1)));
  return node;
}

function costs(daily) {
  const most = Math.max(...daily.map(day => day.cost)) || 1, chart = el("figure", "watch-chart"), axis = el("figcaption");
  chart.append(el("div", "watch-bars"), axis);
  chart.firstChild.append(...daily.map(day => bar("", day.cost / most,
    `${date(day.day)}: ${money(day.cost)} · ${day.calls} calls · ${number(day.input)} in (${number(day.cache_read)} cached), ${number(day.output)} out`)));
  axis.append(el("span", "", date(daily[0].day)), el("span", "", `busiest day ${money(most)}`), el("span", "", "today"));
  return chart;
}

// What fills the window: each part a shade of the stone, the biggest the darkest.
function fills(parts) {
  const total = parts.reduce((sum, part) => sum + part.tokens, 0) || 1, stack = el("div", "watch-stack"), legend = el("ul", "watch-legend");
  parts.forEach((part, nth) => {
    const tint = `${90 - nth * 10}%`, text = `${part.part} ${number(part.tokens)}`;
    stack.append(bar("", part.tokens / total, text));
    legend.append(el("li", "", text));
    for (const node of [stack.lastChild, legend.lastChild]) node.style.setProperty("--tint", tint);
  });
  return [stack, legend];
}

// Each recent turn as one bar, as long as it took: model, runes, waiting for the user, and Gandalf's own time between.
function waterfall(turns) {
  const longest = Math.max(...turns.map(turn => turn.ms)) || 1, list = el("ul", "watch-turns");
  for (const turn of turns) {
    const row = el("li", turn.ok && turn.outcome === "answered" ? "" : "bad"), track = bar("watch-track", turn.ms / longest);
    const own = turn.ms - turn.model_ms - turn.rune_ms - turn.wait_ms;
    for (const [cls, ms, name] of [["model", turn.model_ms, "Model"], ["rune", turn.rune_ms, "Runes"], ["wait", turn.wait_ms, "Waiting for you"], ["own", own, "Gandalf"]]) {
      if (ms > 0) track.append(bar(cls, ms / turn.ms, `${name}: ${time(ms)}`));
    }
    const what = turn.spell ? `/${turn.spell}` : (turn.outcome || "failed").replaceAll("_", " ");
    row.append(el("span", "", `${ago(new Date(turn.started))} · ${what}`), track, el("span", "", `${time(turn.ms)} · ${money(turn.cost)}`));
    list.append(row);
  }
  return list;
}

function legend(...names) {
  const list = el("ul", "watch-legend keys");
  list.append(...names.map(([cls, name]) => el("li", cls, name)));
  return list;
}

// columns: [heading, value of a row]. A table scrolls sideways inside its card on a narrow screen.
function table(items, columns) {
  const wrap = el("div", "watch-table"), grid = wrap.appendChild(el("table")), head = grid.createTHead().insertRow();
  for (const [name] of columns) head.append(el("th", "", name));
  for (const item of items) {
    const row = grid.insertRow();
    for (const [, value] of columns) row.insertCell().textContent = value(item);
  }
  return wrap;
}

const section = (title, ...parts) => [el("h3", "sub", title), ...parts];

export function watchView() {
  const root = $("#watch");

  function render({ spend, daily, models, turns, recent, runes, context, approvals, thumbs, other, fires, alerts, process }) {
    const measured = daily.some(day => day.calls) || turns.count || runes.length || other.length || fires.length;
    const parts = [];
    if (alerts.length) {
      const list = el("ul", "watch-alerts");
      list.append(...alerts.map(alert => { const item = el("li", alert.kind); item.append(icon("alert"), el("span", "", alert.text)); return item; }));
      parts.push(list);
    }
    if (!measured) parts.push(el("p", "page-empty", "Nothing measured yet."));
    else {
      const tiles = el("div", "watch-tiles");
      tiles.append(
        tile("Today", money(spend.today)),
        tile("This month", money(spend.month), `of ${money(spend.budget)} · on course for ${money(spend.projected)}`, spend.budget ? spend.month / spend.budget : undefined),
        tile("Turns", String(turns.count), `${share(turns.answered)} answered · p95 ${time(turns.p95)}`),
        tile("Thumbs", `${thumbs.up} up`, `${thumbs.down} down`));
      parts.push(tiles, ...section("Spend, the last 30 days", costs(daily)));
      if (context.parts.length) parts.push(...section("What fills the window", ...fills(context.parts)));
      if (context.chats.length) parts.push(table(context.chats, [["Chat", chat => chat.title], ["Context used", chat => share(chat.used)], ["Last", chat => ago(new Date(chat.at))]]));
      if (recent.length) {
        parts.push(...section("Recent turns", waterfall(recent), legend(["model", "Model"], ["rune", "Runes"], ["wait", "Waiting for you"], ["own", "Gandalf"])));
        parts.push(table([turns], [["Average", t => time(t.ms)], ["Moves", t => (t.moves || 0).toFixed(1)], ["Out of moves", t => t.out_of_moves],
          ["Failed", t => t.failed], ["Repeats", t => t.repeats], ["Rejected", t => t.rejected],
          ["Approvals", () => `${approvals.granted} of ${approvals.asked}`], ["Avg wait", () => time(approvals.wait)]]));
      }
      if (models.length) parts.push(...section("Models this month", table(models, [["Model", m => m.model || "no answer"], ["Calls", m => m.calls],
        ["In", m => number(m.input)], ["Cached", m => number(m.cache_read)], ["Written", m => number(m.cache_write)], ["Out", m => number(m.output)],
        ["Cost", m => money(m.cost)], ["Avg", m => time(m.ms)], ["Errors", m => m.errors]])));
      if (runes.length) parts.push(...section("Runes", table(runes, [["Rune", r => r.rune], ["Calls", r => r.calls], ["Failed", r => r.failures],
        ["Avg", r => time(r.ms)], ["Slowest", r => time(r.slowest)], ["Result", r => `${number(r.chars)} chars`], ["Clipped", r => r.clipped]])));
      if (fires.length) parts.push(...section("Signal Fires", table(fires, [["Fire", f => f.fire.replaceAll("_", " ")], ["Lit", f => f.count],
        ["Failed", f => f.failures], ["Avg", f => time(f.ms)], ["Late", f => (f.late_s == null ? "–" : `${Math.round(f.late_s)} s`)],
        ["Last", f => `${ago(new Date(f.last))}${f.last_ok ? "" : " · failed"}`]])));
      if (other.length) parts.push(...section("Everything else", table(other, [["Kind", o => o.kind], ["Count", o => o.count],
        ["Failed", o => o.failures], ["Avg", o => time(o.ms)], ["Slowest", o => time(o.slowest)]])));
    }
    const measures = Object.entries(process || {}).map(([name, value]) => [name, typeof value === "number" ? +value.toFixed(2) : value]);
    if (measures.length) parts.push(...section("The process", pairs(Object.fromEntries(measures))));
    root.replaceChildren(...parts);
  }

  return {
    async refresh() {  // the number of alerts, for the sidebar's count
      const found = await json("/watch");
      if (!found) return 0;
      render(found);
      return found.alerts.length;
    },
  };
}
