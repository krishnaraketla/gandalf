"""The Watch: what Gandalf does, measured, as OpenTelemetry spans kept in each home's telemetry.db.

The plan is docs/observability-plan.md. Until `start` (and in tests that never call it) spans go nowhere and trace ids are None."""

from contextlib import contextmanager
from contextvars import ContextVar
from pathlib import Path

from opentelemetry import trace
from opentelemetry.sdk.trace import SpanProcessor, TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor

from . import context, prices, usage
from .store import Store

here: ContextVar[Path | None] = ContextVar("here", default=None)        # the home this work belongs to
parts: ContextVar[dict[str, int]] = ContextVar("parts", default={})      # the prompt's parts by characters
latest: ContextVar[dict] = ContextVar("latest", default={})              # what the last model call measured
caller: ContextVar[str] = ContextVar("caller", default="")               # turn, title, or forge: who asked the model
tracer = trace.NoOpTracer()  # until `start`, spans are made and dropped


class Stamp(SpanProcessor):
    """Marks each span with the home it belongs to, so the store files it there."""

    def on_start(self, span, parent_context=None):
        if home := here.get():
            span.set_attribute("gandalf.home", str(home))


def start(home: Path) -> None:
    """Keep spans from now on. Those made outside any home's work go to this home."""
    provider = TracerProvider()
    provider.add_span_processor(Stamp())
    provider.add_span_processor(SimpleSpanProcessor(Store(home)))
    global tracer
    tracer = provider.get_tracer("gandalf")


def stop() -> None:
    global tracer
    tracer = trace.NoOpTracer()


@contextmanager
def span(name: str, kind=trace.SpanKind.INTERNAL, **attributes):
    """A span around one piece of work; a failure is kept as its kind, never its message."""
    with tracer.start_as_current_span(name, kind=kind, attributes=attributes) as current:
        try:
            yield current
        except BaseException as error:
            current.set_attribute("error.type", type(error).__name__)
            raise


def fail(current) -> None:
    """Marks work that went wrong without raising, like a rune that answered with an error."""
    current.set_status(trace.Status(trace.StatusCode.ERROR))


def marks() -> dict:
    """What an answer carries for the page: its trace, for thumbs up or down, and the context gauge."""
    found = {"trace": trace_id(), "context": latest.get()}
    return {name: value for name, value in found.items() if value}


def trace_id() -> str | None:
    """The trace the current work belongs to, to link a Record entry or a chat answer to it."""
    found = trace.get_current_span().get_span_context()
    return f"{found.trace_id:032x}" if found.is_valid else None


@contextmanager
def model_call(provider: str, model: str):
    """A span around one call to a model. Yields `answered`, which the mind calls with what came back."""
    with span(f"chat {model}", trace.SpanKind.CLIENT, **{
        "gen_ai.operation.name": "chat", "gen_ai.provider.name": provider, "gen_ai.request.model": model,
        **({"gandalf.caller": who} if (who := caller.get()) else {}),
    }) as current:

        def answered(block, served: str = "", finish: str = "") -> None:
            """served: the model that answered, which a fallback can change; the bill follows it."""
            counts, served = usage.tokens(provider, block), served or model
            current.set_attributes({usage.NAMES[kind]: number for kind, number in counts.items()})
            current.set_attribute("gen_ai.response.model", served)
            if finish:
                current.set_attribute("gen_ai.response.finish_reasons", [finish])
            measured = {"model": served, "tokens": counts.get("input", 0) + counts.get("output", 0)}
            if (dollars := prices.cost(served, counts)) is not None:
                current.set_attribute("gandalf.cost.usd", dollars)
                measured["cost"] = dollars
            if (share := context.used(served, counts)) is not None:
                current.set_attribute("gandalf.context.used_ratio", share)
                measured["used"] = share
            if parts.get():
                split = context.split(parts.get(), counts.get("input", 0))
                current.set_attributes({f"gandalf.context.{name}": tokens for name, tokens in split.items()})
                measured["parts"] = split
            latest.set(measured)

        yield answered
