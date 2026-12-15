"""Threads made from an OpenAPI spec, against a fake API: no network."""

import httpx
from mcp import Client

from gandalf.mithril.openapi import operations, serve
from gandalf.mithril.outside import Thread, reads

SPEC = {
    "servers": [{"url": "https://api.example.com"}],
    "paths": {
        "/v1/workouts": {"get": {"summary": "List workouts", "parameters": [{"name": "page", "in": "query", "schema": {"type": "integer"}}]}},
        "/v1/workouts/{workoutId}": {"get": {"summary": "One workout", "parameters": [{"name": "workoutId", "in": "path", "required": True}]}},
        "/v1/routines": {"post": {"summary": "Create a routine", "requestBody": {"content": {"application/json": {"schema": {"$ref": "#/components/schemas/Routine"}}}}}},
        "/v1/photos": {"post": {"summary": "Upload", "requestBody": {"content": {"multipart/form-data": {}}}}},
    },
    "components": {"schemas": {"Routine": {"properties": {"title": {"type": "string"}, "sets": {"type": "array", "items": {"properties": {"type": {"enum": ["warmup", "normal"]}}}}}}}},
}
CARD = Thread(name="gym", url="https://docs.example.com/openapi.json", api=True, secrets={"api-key": "the key"})


def test_each_operation_is_a_tool_and_only_a_get_is_a_read():
    tools = {name: tool for name, (tool, _) in operations(SPEC).items()}
    assert sorted(tools) == ["get_workouts", "get_workouts_by_workout_id", "post_routines"]  # the upload takes no JSON
    assert [reads(tool) for tool in tools.values()] == [True, True, False]
    assert tools["post_routines"].description == "Create a routine Body: {title: string, sets: [{type: warmup|normal}]}"
    assert tools["get_workouts_by_workout_id"].input_schema["required"] == ["workoutId"]


async def test_calls_go_to_the_api_with_the_key_and_a_failure_says_so():
    seen = []

    def api(request: httpx.Request) -> httpx.Response:
        if request.url.host == "docs.example.com":
            return httpx.Response(200, json=SPEC)
        seen.append((request.method, str(request.url), request.headers.get("api-key"), request.content))
        return httpx.Response(404 if "missing" in str(request.url) else 200, json={"ok": True})

    async with Client(serve(CARD, {"api-key": "k3y"}, httpx.MockTransport(api))) as gym:
        listed = await gym.call_tool("get_workouts", {"page": 2})
        one = await gym.call_tool("get_workouts_by_workout_id", {"workoutId": "a/b"})
        made = await gym.call_tool("post_routines", {"body": {"title": "Legs"}})
        missing = await gym.call_tool("get_workouts_by_workout_id", {"workoutId": "missing"})
    assert not (listed.is_error or one.is_error or made.is_error) and missing.is_error
    assert missing.content[0].text.startswith("404: ")
    assert seen[:3] == [("GET", "https://api.example.com/v1/workouts?page=2", "k3y", b""),
                        ("GET", "https://api.example.com/v1/workouts/a%2Fb", "k3y", b""),  # a path input cannot add to the path
                        ("POST", "https://api.example.com/v1/routines", "k3y", b'{"title":"Legs"}')]
