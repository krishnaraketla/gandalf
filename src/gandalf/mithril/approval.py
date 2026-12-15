"""The approval gate over a mithril thread: the connected MCP client asks its user.

Older clients are asked mid-call. Newer ones (MCP 2026-07-28) are sent the question as the
call's result and call again with the answer, so that answer is sealed to the exact request.
"""

import hmac
import json
import os

from mcp.shared.exceptions import MCPError, NoBackChannelError
from mcp.types import CallToolRequestParams, ElicitRequest, ElicitRequestFormParams, InputRequiredResult

SECRET = os.urandom(32)
NO_FIELDS = {"type": "object", "properties": {}}


class AwaitingApproval(Exception):
    """The question has to go back to the client; the cast starts over when the answer arrives."""


class ClientGate:
    def __init__(self, client, params: CallToolRequestParams):
        self.client, self.params = client, params

    async def approve(self, request: str) -> bool:
        question = f"Approve this write?\n{request}"
        if answer := (self.params.input_responses or {}).get("approval"):
            sealed = hmac.compare_digest(self.params.request_state or "", seal(self.params))
            return sealed and getattr(answer, "action", "") == "accept"
        try:
            return (await self.client.elicit_form(question, NO_FIELDS)).action == "accept"
        except NoBackChannelError:
            raise AwaitingApproval(question) from None
        except MCPError:
            return False  # a client that cannot ask its user cannot approve


def ask_client(question: AwaitingApproval, params: CallToolRequestParams) -> InputRequiredResult:
    ask = ElicitRequest(params=ElicitRequestFormParams(message=str(question), requested_schema=NO_FIELDS))
    return InputRequiredResult(input_requests={"approval": ask}, request_state=seal(params))


def seal(params: CallToolRequestParams) -> str:
    """Ties an approval to one rune and one set of inputs. Change either and it must be asked again."""
    asked = json.dumps([params.name, params.arguments], sort_keys=True)
    return hmac.new(SECRET, asked.encode(), "sha256").hexdigest()
