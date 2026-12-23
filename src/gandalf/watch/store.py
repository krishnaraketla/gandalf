"""Spans into SQLite: one telemetry.db per home. Counts, timings and names are always kept.
Content — prompts, replies, rune inputs and results — is dropped unless drop_content is off."""

import json
import sqlite3
from datetime import date, datetime, timezone
from pathlib import Path

from opentelemetry.sdk.trace.export import SpanExporter, SpanExportResult

from .usage import NAMES

KEPT = {
    "gen_ai.operation.name", "gen_ai.provider.name", "gen_ai.request.model", "gen_ai.response.model",
    "gen_ai.response.finish_reasons", "gen_ai.conversation.id", "gen_ai.tool.name", "error.type", *NAMES.values(),
    "gandalf.cost.usd", "gandalf.context.used_ratio", "gandalf.spell", "gandalf.away",
    "gandalf.turn.moves", "gandalf.turn.casts", "gandalf.turn.repeats", "gandalf.turn.rejected",
    "gandalf.turn.outcome", "gandalf.turn.unattended", "gandalf.turn.cap",
    "gandalf.harness", "gandalf.git", "gandalf.prompt_hash", "gandalf.price_date", "gandalf.caller",
    "gandalf.rune.app", "gandalf.rune.ok", "gandalf.rune.chars", "gandalf.rune.clipped", "gandalf.rune.outside",
    "gandalf.rune.unknown", "gandalf.approval.granted", "gandalf.keyhole.app", "gandalf.keyhole.given",
    "gandalf.thread.name", "gandalf.thread.tools", "gandalf.thread.withdrawn",
    "gandalf.fire.name", "gandalf.fire.spell", "gandalf.fire.late_s", "gandalf.fire.outcome",
    "gandalf.web.route", "gandalf.web.status", "gandalf.web.first_event_ms", "gandalf.web.messages",
    "gandalf.engine.app", "gandalf.engine.rune", "gandalf.engine.pages", "gandalf.engine.steps", "gandalf.engine.failures",
    "gandalf.engine.runes", "gandalf.engine.retries", "gandalf.engine.step.action", "gandalf.engine.step.found",
    "gandalf.engine.passed", "gandalf.engine.failed", "gandalf.engine.tried", "gandalf.engine.fixed",
}
NUMBERS = "gandalf.context."  # the prompt split by part: kept when the value is a number
CONTENT = "gandalf.content."  # prompts, replies, rune inputs and results: kept only when drop_content is off
drop_content = True  # default: the store keeps no content


def kept(name: str, value) -> bool:
    if name.startswith(CONTENT):
        return not drop_content
    return name in KEPT or (name.startswith(NUMBERS) and isinstance(value, (int, float)) and not isinstance(value, bool))

SCHEMA = """
create table if not exists spans (
    trace text, span text, parent text, name text, started text, ms real, ok integer, attributes text);
create index if not exists spans_started on spans (started);
create index if not exists spans_trace on spans (trace);
create table if not exists scores (trace text primary key, chat text, score integer, at text);  -- thumbs up 1, down -1
drop view if exists model_calls;
create view model_calls as select
    trace, span, parent, started, ms, ok,
    json_extract(attributes, '$."gen_ai.provider.name"') as provider,
    json_extract(attributes, '$."gen_ai.response.model"') as model,
    json_extract(attributes, '$."gen_ai.usage.input_tokens"') as input,
    json_extract(attributes, '$."gen_ai.usage.output_tokens"') as output,
    json_extract(attributes, '$."gen_ai.usage.cache_read.input_tokens"') as cache_read,
    json_extract(attributes, '$."gen_ai.usage.cache_write.input_tokens"') as cache_write,
    json_extract(attributes, '$."gen_ai.usage.reasoning.output_tokens"') as reasoning,
    json_extract(attributes, '$."gandalf.cost.usd"') as cost,
    json_extract(attributes, '$."gandalf.caller"') as caller,
    json_extract(attributes, '$."gen_ai.response.finish_reasons"[0]') as finish,
    json_extract(attributes, '$."error.type"') as error
from spans where json_extract(attributes, '$."gen_ai.operation.name"') = 'chat';
drop view if exists turns;
create view turns as select
    trace, span, started, ms, ok,
    json_extract(attributes, '$."gen_ai.conversation.id"') as chat,
    json_extract(attributes, '$."gandalf.spell"') as spell,
    json_extract(attributes, '$."gandalf.turn.outcome"') as outcome,
    json_extract(attributes, '$."gandalf.turn.moves"') as moves,
    json_extract(attributes, '$."gandalf.turn.casts"') as casts,
    json_extract(attributes, '$."gandalf.turn.repeats"') as repeats,
    json_extract(attributes, '$."gandalf.turn.rejected"') as rejected,
    json_extract(attributes, '$."gandalf.turn.unattended"') as unattended,
    json_extract(attributes, '$."error.type"') as error
from spans where json_extract(attributes, '$."gen_ai.operation.name"') = 'invoke_agent';
drop view if exists rune_casts;
create view rune_casts as select
    trace, span, parent, started, ms, ok,
    json_extract(attributes, '$."gen_ai.tool.name"') as rune,
    json_extract(attributes, '$."gandalf.rune.app"') as app,
    json_extract(attributes, '$."gandalf.rune.chars"') as chars,
    json_extract(attributes, '$."gandalf.rune.clipped"') as clipped,
    json_extract(attributes, '$."gandalf.rune.outside"') as outside,
    json_extract(attributes, '$."error.type"') as error
from spans where json_extract(attributes, '$."gen_ai.operation.name"') = 'execute_tool';
"""


class Store(SpanExporter):
    def __init__(self, home: Path):
        """home: where spans go that name no home of their own."""
        self.home, self.swept = Path(home), {}  # each database's last sweep, by day

    def export(self, spans) -> SpanExportResult:
        for span in spans:
            attributes = dict(span.attributes or {})
            self.write(Path(attributes.pop("gandalf.home", self.home)) / "telemetry.db", row(span, attributes))
        return SpanExportResult.SUCCESS

    def write(self, path: Path, values: tuple) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path)
        try:
            if self.swept.get(path) != (today := date.today()):  # the first write each day keeps the store in bounds
                from .sweep import sweep  # sweep reads this module's schema

                db.execute("pragma journal_mode=wal")
                sweep(path)
                self.swept[path] = today
            with db:
                db.execute("insert into spans values (?, ?, ?, ?, ?, ?, ?, ?)", values)
        finally:
            db.close()


def row(span, attributes: dict) -> tuple:
    chosen = {name: value for name, value in attributes.items() if kept(name, value)}
    started = datetime.fromtimestamp(span.start_time / 1e9, timezone.utc).isoformat(timespec="milliseconds")
    return (
        f"{span.context.trace_id:032x}", f"{span.context.span_id:016x}",
        f"{span.parent.span_id:016x}" if span.parent else None,
        span.name, started, (span.end_time - span.start_time) / 1e6, int(span.status.is_ok),
        json.dumps(chosen, default=list),
    )
