"""What a turn carries so a later harness can be compared with this one.

The harness id is the only thing a context change is meant to move. The git commit, the hash of
the rules, and the price-table date say whether anything else moved too."""

import hashlib
import os
import subprocess
from pathlib import Path

from . import prices

HARNESS = "full-paste"  # today's loop still counts as full-paste: the sheet is pasted in full, with each message kept by who said it
RULES = Path(__file__).parents[1] / "agent" / "prompt.md"


def facts(cap: int) -> dict:
    """The stamp written on a turn. cap is the most moves that turn may take."""
    return {
        "gandalf.harness": os.environ.get("GANDALF_HARNESS", HARNESS),
        "gandalf.git": git(),
        "gandalf.prompt_hash": prompt_hash(),
        "gandalf.price_date": prices.AS_OF,
        "gandalf.turn.cap": cap,
    }


def prompt_hash() -> str:
    """The rules file, so a changed prompt is visible even when the harness id was left as it was."""
    return hashlib.sha256(RULES.read_bytes()).hexdigest()[:16]


def git() -> str:
    """The short commit, or empty when git cannot say. A missing commit is left blank, never invented."""
    try:
        return subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=True, timeout=5,
            cwd=RULES.parent,
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""
