"""A fixture calendar. Stands in for Google Calendar until a live calendar MCP is connected."""

from mcp.server import MCPServer
from mcp.types import ToolAnnotations

READS = ToolAnnotations(read_only_hint=True)
EVENTS = [
    {"id": 1, "title": "Book club", "when": "2027-06-03 19:00", "where": "Ada's"},
]


def build() -> MCPServer:
    cal, events, next_id = MCPServer("calendar"), {event["id"]: dict(event) for event in EVENTS}, 2

    @cal.tool(annotations=READS)
    def list_events() -> list[dict]:
        """List every event: id, title, when, and where."""
        return list(events.values())

    @cal.tool()
    def create_event(title: str, when: str, where: str = "") -> dict:
        """Add an event to the calendar."""
        nonlocal next_id
        event = {"id": next_id, "title": title, "when": when, "where": where}
        events[next_id] = event
        next_id += 1
        return event

    @cal.tool()
    def delete_event(id: int) -> str:
        """Remove an event."""
        return f"Deleted {events.pop(id)['title']}."

    return cal
