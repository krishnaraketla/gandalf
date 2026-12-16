"""An outside thread as Gandalf sees it: only the tools the user admitted, and every write waits at the gate."""

import json

from mcp import Client
from mcp.shared.exceptions import MCPError
from mcp.types import CallToolResult, ListToolsResult, TextContent, Tool

from .. import watch
from ..gate import Doorkeeper
from ..seeing_stone import Record
from .outside import Thread, brief, mark


class Guarded:
    def __init__(self, client: Client, card: Thread, door: Doorkeeper, record: Record):
        self.client, self.card, self.door, self.record = client, card, door, record

    async def list_tools(self) -> ListToolsResult:
        """A tool that is new, or no longer matches its pin, is not offered until it is admitted again."""
        pins = self.card.tools
        with watch.span(f"thread.list_tools {self.card.name}", **{"gandalf.thread.name": self.card.name}) as span:
            offered = (await self.client.list_tools()).tools
            tools = [shown(tool, pins[tool.name].reads) for tool in offered
                     if tool.name in pins and pins[tool.name].mark == mark(tool)]
            span.set_attributes({"gandalf.thread.tools": len(tools), "gandalf.thread.withdrawn": len(offered) - len(tools)})
        return ListToolsResult(tools=tools)

    async def call_tool(self, name: str, inputs: dict) -> CallToolResult:
        if name not in {tool.name for tool in (await self.list_tools()).tools}:
            return failed(f"{self.card.name} has no admitted tool named {name}")
        ask = f"Approve this write?\n{self.card.name}.{name} {json.dumps(inputs, ensure_ascii=False)}"
        approved = self.card.tools[name].reads or await self.door.approve(ask)
        self.record.note("thread_cast", app=self.card.name, tool=name, inputs=inputs, approved=approved)
        if not approved:
            return failed("refused at the approval gate")
        try:
            return await self.client.call_tool(name, inputs)
        except MCPError as problem:
            return failed(brief(str(problem)))


def shown(tool: Tool, reads: bool) -> Tool:
    kind = "read" if reads else "write, asks for approval"
    return Tool(name=tool.name, description=f"{brief(tool.description)} (outside tool: {kind})", input_schema=tool.input_schema)


def failed(why: str) -> CallToolResult:
    return CallToolResult(content=[TextContent(type="text", text=why)], is_error=True)
