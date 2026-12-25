"""Casting a rune: find it on its thread, type the inputs, and bring back what it said."""

from opentelemetry import trace

from .. import watch
from ..native import TRUSTED
from .moves import typed
from .talk import SHOWN


async def cast(threads: dict, rune: str, inputs: dict) -> tuple[bool, str]:
    app = rune.partition(".")[0]
    with watch.span(f"execute_tool {rune}", **{"gen_ai.operation.name": "execute_tool", "gen_ai.tool.name": rune,
                                               "gandalf.rune.app": app, "gandalf.rune.outside": app not in TRUSTED}) as span:
        watch.content(span, inputs=inputs)
        ok, text = await reach(threads, rune, inputs)
        span.set_attributes({"gandalf.rune.ok": ok, "gandalf.rune.chars": len(text), "gandalf.rune.clipped": len(text) > SHOWN})
        watch.content(span, result=text)
        if not ok:
            watch.fail(span)
        return ok, text


async def reach(threads: dict, rune: str, inputs: dict) -> tuple[bool, str]:
    app, _, name = rune.partition(".")
    if app not in threads:
        trace.get_current_span().set_attribute("gandalf.rune.unknown", True)
        return False, f"there is no rune named {rune}"
    tools = (await threads[app].list_tools()).tools
    schema = next((tool.input_schema for tool in tools if tool.name == name), {})
    result = await threads[app].call_tool(name, typed(schema, inputs))
    return not result.is_error, " ".join(part.text for part in result.content if hasattr(part, "text")) or "(nothing)"
