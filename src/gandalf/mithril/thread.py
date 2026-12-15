import asyncio
import json
from dataclasses import replace

from mcp.server.lowlevel import Server
from mcp.types import CallToolResult, InputRequiredResult, ListToolsResult, TextContent, Tool

from ..engine.caster import cast
from ..engine.rune import Rune
from ..engine.session import Session
from ..errors import RuneFailed
from ..grimoire import Grimoire
from .approval import AwaitingApproval, ClientGate, ask_client


def thread_for(grimoire: Grimoire, session: Session) -> Server:
    def runes() -> dict[str, Rune]:
        """Read afresh each time, so a rune that breaks is withdrawn and a mended one returns."""
        return {rune.name: rune for rune in grimoire.runes(session.app.name, "proven")}

    one_at_a_time = asyncio.Lock()  # one browser page, one cast at a time

    async def list_tools(context, params) -> ListToolsResult:
        return ListToolsResult(tools=[as_tool(rune) for rune in runes().values()])

    async def call_tool(context, params) -> CallToolResult | InputRequiredResult:
        gated = replace(session, gate=ClientGate(context.session, params))
        try:
            async with one_at_a_time:
                inputs = {name: str(value) for name, value in (params.arguments or {}).items()}  # a rune's inputs are words
                result = await cast(runes()[params.name], gated, **inputs)
        except AwaitingApproval as question:
            return ask_client(question, params)
        except (RuneFailed, KeyError) as failure:
            return CallToolResult(content=[TextContent(type="text", text=str(failure))], is_error=True)
        return CallToolResult(content=[TextContent(type="text", text=json.dumps(result, ensure_ascii=False))])

    return Server(f"mithril-{session.app.name}", on_list_tools=list_tools, on_call_tool=call_tool)


def as_tool(rune: Rune) -> Tool:
    kind = "write rune, asks for approval" if rune.kind == "write" else "read rune"
    if rune.secrets:
        kind += f"; uses the user's stored {', '.join(rune.secrets)}, which you never supply"
    return Tool(
        name=rune.name,
        description=f"{rune.description} ({kind})",
        input_schema={
            "type": "object",
            "properties": {name: {"type": "string", "description": what} for name, what in rune.inputs.items()},
            "required": list(rune.inputs),
            "additionalProperties": False,
        },
    )
