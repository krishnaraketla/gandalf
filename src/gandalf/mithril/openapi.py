"""Mithril threads to apps that publish an OpenAPI spec instead of an MCP server. Each operation
becomes a tool, served in-process: a GET is a read, anything else waits at the approval gate like
any outside write. Calls go only to the API's own https address, with the card's secrets as headers."""

import json
import re
from urllib.parse import quote

import httpx
from mcp.server.lowlevel import Server
from mcp.types import CallToolResult, ListToolsResult, TextContent, Tool, ToolAnnotations

from .outside import Thread, brief

SHOWN, KINDS = 12_000, {"integer": "integer", "number": "number", "boolean": "boolean"}


def serve(card: Thread, secrets: dict[str, str], transport=None) -> Server:
    """transport stands in for the network in tests."""
    known = {}  # the spec, read once: tools by name, and where to call

    async def spec() -> dict:
        if not known:
            async with httpx.AsyncClient(timeout=20, transport=transport) as web:
                document = (await web.get(card.url)).raise_for_status().json()
            base = document["servers"][0]["url"].rstrip("/")
            if not base.startswith("https://"):
                raise ValueError(f"{card.name}'s API is not at an https address")
            known.update(base=base, tools=operations(document))
        return known

    async def list_tools(context, params) -> ListToolsResult:
        return ListToolsResult(tools=[tool for tool, _ in (await spec())["tools"].values()])

    async def call_tool(context, params) -> CallToolResult:
        found = await spec()
        tool, (method, path, places) = found["tools"][params.name]
        given = dict(params.arguments or {})
        body = given.pop("body", None)
        url = found["base"] + re.sub(r"\{(\w+)\}", lambda m: quote(str(given.pop(m[1], "")), safe=""), path)
        query = {name: value for name, value in given.items() if places.get(name) == "query"}
        try:
            async with httpx.AsyncClient(timeout=30, follow_redirects=False, transport=transport) as web:
                reply = await web.request(method, url, params=query, headers=secrets,
                                          json=json.loads(body) if isinstance(body, str) else body)
            ok, text = reply.is_success, reply.text[:SHOWN] if reply.is_success else f"{reply.status_code}: {reply.text[:500]}"
        except (httpx.HTTPError, ValueError) as problem:
            ok, text = False, f"Not done: {problem}"
        return CallToolResult(content=[TextContent(type="text", text=text)], is_error=not ok)

    return Server(f"api-{card.name}", on_list_tools=list_tools, on_call_tool=call_tool)


def operations(document: dict) -> dict:
    """name -> (tool, (method, path, where each input goes)), for every operation that takes JSON or nothing."""
    found = {}
    for path, methods in document["paths"].items():
        for method, op in methods.items():
            content = op.get("requestBody", {}).get("content", {})
            if method not in ("get", "post", "put", "patch", "delete") or (content and "application/json" not in content):
                continue
            params = [p for p in op.get("parameters", []) if p.get("in") in ("path", "query")]
            inputs = {p["name"]: {"type": KINDS.get(p.get("schema", {}).get("type"), "string"), "description": brief(p.get("description"), 120)} for p in params}
            needed = [p["name"] for p in params if p.get("required") or p["in"] == "path"]
            about = brief(op.get("summary") or op.get("description"), 200)
            if content:
                inputs["body"] = {"type": "object", "description": "the JSON body"}
                needed.append("body")
                about += f" Body: {shape(content['application/json'].get('schema', {}), document)}"
            name = "_".join([method, *(part if not part.startswith("{") else "by_" + snake(part[1:-1]) for part in path.strip("/").split("/")[1:])])
            tool = Tool(name=name, description=about[:1800], input_schema={"type": "object", "properties": inputs, "required": needed},
                        annotations=ToolAnnotations(read_only_hint=method == "get"))
            found[name] = (tool, (method.upper(), path, {p["name"]: p["in"] for p in params}))
    return found


def shape(schema: dict, document: dict, depth: int = 0) -> str:
    """A schema as a short JSON-like outline, so the mind knows what to send."""
    if "$ref" in schema:
        schema = document["components"]["schemas"][schema["$ref"].rsplit("/", 1)[-1]]
    if depth > 8:
        return "..."
    if "enum" in schema:
        return "|".join(map(str, schema["enum"]))
    if schema.get("type") == "array" or "items" in schema:
        return f"[{shape(schema.get('items', {}), document, depth + 1)}]"
    if "properties" in schema:
        return "{" + ", ".join(f"{key}: {shape(value, document, depth + 1)}" for key, value in schema["properties"].items()) + "}"
    for options in ("oneOf", "anyOf", "allOf"):
        if schema.get(options):
            return shape(schema[options][0], document, depth)
    return schema.get("type", "any")


def snake(word: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "_", word).lower()
