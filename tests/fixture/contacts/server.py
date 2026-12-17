"""A fixture address book. Stands in for Google Contacts until a live contacts MCP is connected."""

from mcp.server import MCPServer
from mcp.types import ToolAnnotations

READS = ToolAnnotations(read_only_hint=True)
PEOPLE = [
    {"id": 1, "name": "Ada Lovelace", "email": "ada@example.com", "note": "book club Thursdays"},
    {"id": 2, "name": "Library Desk", "email": "library@example.org", "note": "returns"},
]


def build() -> MCPServer:
    book, people, next_id = MCPServer("contacts"), {row["id"]: dict(row) for row in PEOPLE}, 3

    @book.tool(annotations=READS)
    def list_people() -> list[dict]:
        """List every contact: id, name, email, and note."""
        return list(people.values())

    @book.tool(annotations=READS)
    def find_person(words: str) -> list[dict]:
        """Find contacts whose name, email, or note mentions the words."""
        low = words.lower()
        return [row for row in people.values()
                if low in row["name"].lower() or low in row["email"].lower() or low in row["note"].lower()]

    @book.tool()
    def add_person(name: str, email: str, note: str = "") -> dict:
        """Add a contact."""
        nonlocal next_id
        row = {"id": next_id, "name": name, "email": email, "note": note}
        people[next_id] = row
        next_id += 1
        return row

    @book.tool()
    def delete_person(id: int) -> str:
        """Remove a contact."""
        return f"Deleted {people.pop(id)['name']}."

    return book
