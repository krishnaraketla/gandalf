from pydantic import BaseModel


class App(BaseModel):
    """An app Gandalf reaches through runes."""

    name: str
    base_url: str
    pace: float = 1.0         # seconds between actions, so we browse at human speed
    patience: float = 5.0     # seconds to wait for the page before a rune fails
    probes: list[str] = []    # words the Explorer may type into search boxes
    seeds: list[str] = []   # paths the user wants mapped first, such as /search?q=dune
