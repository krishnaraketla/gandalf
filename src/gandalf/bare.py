"""The environment a child program gets: only what it needs to run, never Gandalf's keys or anything else in ours."""

import os

INHERITED = ("HOME", "LOGNAME", "PATH", "SHELL", "TERM", "USER")  # the same six the MCP client passes its programs


def bare(**extra: str) -> dict[str, str]:
    return {name: os.environ[name] for name in INHERITED if name in os.environ} | extra
