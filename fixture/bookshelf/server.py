"""Run the bookshelf site on a free local port, in the background."""

from ..serving import serving
from .app import build


def serve(layout: int = 1, port: int = 0, locked: bool = False):
    return serving(lambda base: build(layout, locked), port)
