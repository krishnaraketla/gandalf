"""Outlook for your own Microsoft account (Outlook.com, Hotmail, Live), through Microsoft Graph.
Each person signs in as themselves (delegated OAuth 2 with PKCE); the tokens stay in the Strong Box.
Reads are free. A draft or a sent message asks the user first, showing the exact message."""

import httpx2

from ...mithril.signed import KEPT, Signed

GRAPH = "https://graph.microsoft.com/v1.0"
DESK = {  # Microsoft's sign-in for personal accounts; its v2 endpoints take no `resource`
    "authorization_endpoint": "https://login.microsoftonline.com/consumers/oauth2/v2.0/authorize",
    "token_endpoint": "https://login.microsoftonline.com/consumers/oauth2/v2.0/token",
    "resource": "https://graph.microsoft.com",
    "resource_param": False,
}
SCOPES = ["offline_access", "Mail.Read", "Mail.ReadWrite", "Mail.Send"]
TRANSPORT = None  # tests put a mock transport here


def connected(kit) -> bool:
    """True once the user has signed Outlook in. Until then only outlook.connect is listed."""
    return bool(kit.home.strongbox.get("outlook", KEPT))


SUGGESTION = {"name": "outlook", "site": "https://outlook.live.com", "icon": "https://outlook.live.com/mail/favicon.ico",  # offered on the threads page until signed in
              "about": "Your own Outlook.com, Hotmail or Live mail, through Microsoft Graph. You sign in as yourself; Gandalf reads mail freely and asks before any draft or send."}


async def call(kit, method: str, path: str, **options) -> httpx2.Response:
    """One Graph request as the signed-in person. Not connected yet is a plain message, not a Graph error."""
    if not kit.home.strongbox.get("outlook", KEPT):
        raise ValueError("Outlook is not connected yet: cast outlook.connect so the user can sign in.")
    async with httpx2.AsyncClient(auth=Signed(kit.home.strongbox, "outlook"), transport=TRANSPORT) as web:
        reply = await web.request(method, f"{GRAPH}{path}", **options)
    if reply.status_code == 401:
        raise ValueError("Outlook refused the sign-in: the user must connect it again.")
    reply.raise_for_status()
    return reply


def recipients(to: str) -> list[dict]:
    return [{"emailAddress": {"address": address.strip()}} for address in to.split(",") if address.strip()]


def message(to: str, subject: str, body: str) -> dict:
    return {"subject": subject, "body": {"contentType": "Text", "content": body}, "toRecipients": recipients(to)}


def sender(item: dict) -> str:
    return ((item.get("from") or {}).get("emailAddress") or {}).get("address", "")
