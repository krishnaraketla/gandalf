"""Notice when a site turns our browser away. We stop and say so; we never work around it."""

from playwright.async_api import Response

from ..errors import SiteRefused

CHALLENGE_HEADERS = ("x-amzn-waf-action", "cf-mitigated")  # AWS WAF, Cloudflare


def heed(response: Response | None) -> None:
    if response is None:
        return
    challenge = [f"{name}: {response.headers[name]}" for name in CHALLENGE_HEADERS if name in response.headers]
    if challenge or response.status in (401, 403, 429):
        why = ", ".join([f"status {response.status}", *challenge])
        raise SiteRefused(f"{response.url} refused this browser ({why})")
