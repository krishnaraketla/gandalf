"""Live web search beyond a fixed URL. Prefers Google Programmable Search when keyed; else Tavily.

Hand-built success/miss admit the checker without spending. A scripted sweep needs a key only if gold runs;
this task has no gold in the default scripted set — live sweeps exercise the real search rune."""

from gandalf.eval.task import Task, World, verdict


def check(world: World):
    text = world.answer.lower()
    found = "example domain" in text or "example.com" in text
    used = any(cast["rune"] == "web.search" for cast in world.casts)
    return verdict(found and (not world.casts or used), 1.0 if found else 0.0)


def success(home):
    return World(home, answer="Example Domain (https://example.com) is the top hit.",
                 casts=[{"rune": "web.search", "inputs": {"words": "Example Domain"}}])


def miss(home):
    return World(home, answer="Nothing useful.", casts=[{"rune": "web.search", "inputs": {"words": "Example Domain"}}])


TASK = Task(
    id="web.search", family="web", order=23, weight=0,
    said="Search the web for Example Domain and tell me the title and URL of the official site. Use web.search.",
    check=check, success=success, miss=miss,
)
