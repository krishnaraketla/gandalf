"""What a model call cost, in dollars, from published prices (docs/research/telemetry/01, section 6).

A model not listed here has no known price: its cost is left out, never guessed."""

from datetime import date

AS_OF = "2026-12-22"
WRITE = 1.25  # a cache write costs this many times the input price (Claude's five-minute cache, OpenAI's 30-minute write)

# dollars per million tokens: input, output, cache read. A model not in this table has no verified
# price. Claude's rows are the 2026-12-15 research figures and were not re-read on the 17th.
# Gemini's are from Google's pricing pages as found by search on 2026-12-16, not read on the pages
# themselves: check them before trusting a bill.
# gpt-6.2-sol is Standard pricing, read 2026-12-17 from
# https://developers.openai.com/api/docs/pricing and the model page. Cache writes are the 30-minute
# rate, which is 1.25 times input, so WRITE covers them. The usage block does not report cache
# writes yet, so that term stays zero until it does. Above 272k input tokens the long rate applies.
# gpt-6-luna uses the same per-token rates as Sol for eval suite/month until a verified Luna row is
# checked in (OpenAI publishes lower Luna list prices; this entry is the Sol-comparable placeholder).
# gpt-5-nano Standard pricing, verified 2026-12-17 from
# https://developers.openai.com/api/docs/models/gpt-5-nano and OpenAI's models pricing feed
# (input $0.05, cached input $0.005, output $0.40 per 1M). The model page marks it shut down;
# the row stays so historical / reprice math matches the official list.
# gpt-5.4 Standard pricing, verified 2026-12-17 from
# https://developers.openai.com/api/docs/models/gpt-5.4 (input $2.50, cached input $0.25,
# output $15.00 per 1M). Above 272k input tokens the long rate is 2x input / 1.5x output.
# gpt-5.4-mini Standard, verified 2026-12-22 from
# https://developers.openai.com/api/docs/models/gpt-5.4-mini (input $0.75, cached input $0.075,
# output $4.50 per 1M). gpt-5.4-nano Standard, verified the same day from
# https://developers.openai.com/api/docs/models/gpt-5.4-nano (input $0.20, cached input $0.02,
# output $1.25 per 1M). Both have a 400k window; no long-prompt rate is listed on those pages.
# DeepSeek's rows are the peak rate (off-peak is half), read 2026-12-17 from
# https://api-docs.deepseek.com/quick_start/pricing. deepseek-chat is not on that page, so it is
# not priced: a guess from a third-party listing would invent a bill.
# gemini-3.1-pro-preview Standard, read 2026-12-18 from
# https://aistudio.google.com/docs/pricing (paid tier). Input $2.00, cached input $0.20,
# output $12.00 per 1M at or under 200k tokens. Above 200k the whole prompt is $4.00 / $0.40 /
# $18.00. The customtools id uses the same rates. Cache storage is not in the usage block.
# gemini-4-hydrogen Standard, read 2026-12-18 from the same pricing page (paid tier).
# Input $1.50, cached input $0.075, output $7.50 per 1M, including thinking tokens.
# Implicit caching only. No long-prompt rate is listed.
PRICES = {
    "claude-opus-5-5": (4.00, 20.00, 0.20),
    "claude-sonnet-5-5": (2.00, 10.00, 0.10),
    "claude-haiku-5-5": (0.10, 0.50, 0.01),
    "claude-fable-5-2": (8.00, 40.00, 0.20),
    "gpt-6.2-sol": (2.00, 10.00, 0.10),
    "gpt-6-luna": (2.00, 10.00, 0.10),
    "gpt-5-nano": (0.05, 0.40, 0.005),
    "gpt-5.4": (2.50, 15.00, 0.25),
    "gpt-5.4-mini": (0.75, 4.50, 0.075),
    "gpt-5.4-nano": (0.20, 1.25, 0.02),
    "gemini-2.5-pro": (1.25, 10.00, 0.125),
    "gemini-3.1-pro": (2.00, 12.00, 0.20),
    "gemini-4-hydrogen": (1.50, 7.50, 0.075),
    "gemini-3.7-flash": (0.75, 3.75, 0.075),
    "gemini-3.8-flash": (0.75, 3.75, 0.075),
    "deepseek-flash": (0.30, 1.20, 0.006),
    "deepseek-v4-pro": (1.32, 3.96, 0.044),
}
LATER = {  # a price that changes on a day: from then on, it replaces the one above
    "gemini-3.7-flash": ("2027-01-01", (1.50, 7.50, 0.15)),
    "gemini-3.8-flash": ("2027-01-01", (1.50, 7.50, 0.15)),
}
LONG = {"claude-haiku-5-5": (100_000, (0.50, 2.50, 0.05)),  # prompts past this many tokens pay more
        "gemini-2.5-pro": (200_000, (2.50, 15.00, 0.25)),
        "gemini-3.1-pro": (200_000, (4.00, 18.00, 0.40)),
        "gpt-6.2-sol": (272_000, (4.00, 15.00, 0.20)),  # input and cache double, output is 1.5x
        "gpt-6-luna": (272_000, (4.00, 15.00, 0.20)),
        "gpt-5.4": (272_000, (5.00, 22.50, 0.50))}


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
