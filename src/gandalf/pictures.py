"""Pictures: images drawn by an image model. The key comes from OPENAI_API_KEY, as for the mind."""

import base64
from pathlib import Path

from openai import OpenAI

MODEL = "gpt-image-2.6-flare"  # the best of the image models on the account, by comparing the same wizard prompt across them


def edit(prompt: str, reference: Path, to: Path, model: str = MODEL) -> Path:
    """Draws a square picture from the prompt, keeping the figure and the look of the reference picture, and writes it as a PNG."""
    with reference.open("rb") as image:
        reply = OpenAI().images.edit(model=model, image=image, prompt=prompt, size="1024x1024", quality="high", n=1)
    to.parent.mkdir(parents=True, exist_ok=True)
    to.write_bytes(base64.b64decode(reply.data[0].b64_json))
    return to


def draw(prompt: str, to: Path, model: str = MODEL) -> Path:
    """Draws a square picture from the prompt, and writes it to `to` as a PNG."""
    reply = OpenAI().images.generate(model=model, prompt=prompt, size="1024x1024", quality="high", n=1)
    to.parent.mkdir(parents=True, exist_ok=True)
    to.write_bytes(base64.b64decode(reply.data[0].b64_json))
    return to
