"""What a model call cost, in dollars, from published prices (docs/research/telemetry/01, section 6).

A model not listed here has no known price: its cost is left out, never guessed."""

from datetime import date

AS_OF = "2026-12-15"
WRITE = 1.25  # a cache write costs this many times the input price (the five-minute cache)

# dollars per million tokens: input, output, cache read. Gemini's are from Google's pricing pages as
# found by search on 2026-12-16, not read on the pages themselves: check them before trusting a bill.
PRICES = {
    "claude-opus-5-5": (4.00, 20.00, 0.20),
    "claude-sonnet-5-5": (2.00, 10.00, 0.10),
    "claude-haiku-5-5": (0.10, 0.50, 0.01),
    "claude-fable-5-2": (8.00, 40.00, 0.20),
    "gemini-2.5-pro": (1.25, 10.00, 0.125),
    "gemini-3.7-flash": (0.75, 3.75, 0.075),
    "gemini-3.8-flash": (0.75, 3.75, 0.075),
}
LATER = {  # a price that changes on a day: from then on, it replaces the one above
    "gemini-3.7-flash": ("2027-01-01", (1.50, 7.50, 0.15)),
    "gemini-3.8-flash": ("2027-01-01", (1.50, 7.50, 0.15)),
}
LONG = {"claude-haiku-5-5": (100_000, (0.50, 2.50, 0.05)),  # prompts past this many tokens pay more
        "gemini-2.5-pro": (200_000, (2.50, 15.00, 0.25))}


def cost(model: str, tokens: dict[str, int]) -> float | None:
    name = next((name for name in sorted(PRICES, key=len, reverse=True) if model.startswith(name)), None)
    if name is None:
        return None
    price = PRICES[name]
    if name in LATER and date.today().isoformat() >= LATER[name][0]:
        price = LATER[name][1]
    if name in LONG and tokens.get("input", 0) > LONG[name][0]:
        price = LONG[name][1]
    fresh_price, output_price, read_price = price
    read, write = tokens.get("cache_read", 0), tokens.get("cache_write", 0)
    fresh = tokens.get("input", 0) - read - write
    return (fresh * fresh_price + read * read_price + write * WRITE * fresh_price
            + tokens.get("output", 0) * output_price) / 1_000_000
