"""The commands for mithril threads to apps that already speak MCP: find one, connect it, cut it."""

import shlex

import typer
from pydantic import ValidationError

from ..gate import Doorkeeper, TerminalGate
from ..home import home
from ..keyhole import TerminalKeyhole
from .admit import connect, cut as cut_thread
from .outside import Thread, brief
from .registry import resolve, seek as seek_registry, starters, way


async def seek(word: str = typer.Argument("")):
    """Find apps that already speak MCP: the maker's own server if there is one, otherwise third-party ones from the MCP Registry."""
    if official := starters(word):
        for line in official:
            typer.echo(line)
        return
    for server in await seek_registry(word) if word else []:
        typer.echo(f"third-party registry {brief(server['name'])}: {brief(server.get('description'), 90)} [{brief(way(server))}]")


async def thread(name: str, found: str = "", url: str = "", run: str = "", cut: bool = False,
                 setting: list[str] = typer.Option([], "--set", help="NAME=value, a plain setting the server needs"),
                 scope: list[str] = typer.Option([], help="ask for only this at its sign-in, not all it offers")):
    """Connect an app that already speaks MCP: a starter by NAME, a Registry server with --found,
    an address with --url, or a program with --run. You approve it, then its tools. Or --cut it."""
    if cut:
        return [cut_thread(home, card) for card in home.threads.all() if card.name == name]
    settings = dict(pair.split("=", 1) for pair in setting)
    try:
        card = Thread(name=name, url=url, command=shlex.split(run), env=settings) if url or run else await resolve(name, found or name, settings)
    except ValidationError as problem:
        raise typer.BadParameter(problem.errors()[0]["msg"]) from None
    except ValueError as problem:
        raise typer.BadParameter(str(problem)) from None
    typer.echo(await connect(home, Doorkeeper(TerminalGate(), TerminalKeyhole()), card.model_copy(update={"scopes": scope})))


def threads():
    """List the outside threads and how many of each one's tools ask before they run."""
    for card in home.threads.all():
        asking = sum(not pin.reads for pin in card.tools.values())
        typer.echo(f"{card.name}: {card.where} ({len(card.tools)} tools, {asking} ask first)")
