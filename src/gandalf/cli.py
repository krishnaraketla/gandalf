"""The gandalf command: teach Gandalf an app (add, explore, forge, prove), then talk to him (chat, web)."""

import asyncio
import json
from functools import wraps

import typer
from httpx import HTTPError
from mcp.server.stdio import stdio_server

from . import watch
from .agent import commands
from .eval.command import app as eval_app
from .app import App
from .engine.caster import cast as cast_rune
from .engine.explorer import explore as explore_app
from .engine.forge import forge as forge_runes
from .engine.session import open_session
from .errors import MindFailed, RuneFailed
from .gate import TerminalGate
from .home import home
from .keyhole import ClosedKeyhole, TerminalKeyhole
from .minds import summon
from .mithril import commands as threads, thread_for
from .proving.health import check_health
from .proving.prove import admit
from .proving.repair import repair as repair_runes

app = typer.Typer(no_args_is_help=True, help=__doc__)
app.add_typer(eval_app, name="eval")
grimoire, record = home.grimoire, home.record


@app.callback()
def measure(
    keep_content: bool = typer.Option(
        False, "--keep-content/--drop-content",
        help="Keep prompts, replies, rune inputs and results in telemetry.db. Dropped by default.",
    ),
):
    """Every command's model calls are measured into the home's telemetry.db."""
    watch.start(home.root, drop_content=not keep_content)


def command(work):
    """Register an async function as a command."""

    @wraps(work)
    def run(*args, **kwargs):
        try:
            return asyncio.run(work(*args, **kwargs))
        except (RuneFailed, MindFailed, HTTPError) as problem:
            typer.echo(f"Stopped: {problem}", err=True)
            raise typer.Exit(1)

    app.command()(run)
    return work


def session(name: str, headless: bool = True):
    return open_session(grimoire.app(name), TerminalGate(), record, home.profiles / name, headless,
                        strongbox=home.strongbox, keyhole=TerminalKeyhole())


def report(verdicts) -> None:
    for verdict in verdicts:
        typer.echo(f"{'proven' if verdict.proven else 'BROKEN':7} {verdict.rune}  {'; '.join(verdict.failures)}")


@app.command()
def add(name: str, base_url: str, pace: float = 1.0, probe: list[str] = [], seed: list[str] = []):
    """Register an app. --probe words may be typed into search boxes; --seed paths are mapped first."""
    grimoire.add(App(name=name, base_url=base_url, pace=pace, probes=probe, seeds=seed))


@command
async def signin(name: str):
    """Open the app in a visible browser so you can sign in by hand. The sign-in is kept."""
    async with session(name, headless=False) as s:
        await s.page.goto(s.app.base_url)
        await asyncio.to_thread(input, "Sign in in the browser window, then press Enter here. ")


@command
async def explore(name: str, budget: int = 12):
    """Map the app's screens, read-only."""
    async with session(name) as s:
        atlas = await explore_app(s, budget)
    grimoire.save_atlas(atlas)
    typer.echo("\n".join(atlas.screens))


@command
async def forge(name: str, wish: list[str] = typer.Option(..., help="rune_name: what it should do")):
    """Forge candidate runes for the actions you wish for."""
    wishes = {rune.strip(): what.strip() for rune, what in (w.split(":", 1) for w in wish)}
    for rune in await forge_runes(grimoire.atlas(name), summon(), wishes):
        grimoire.save(rune)
        typer.echo(f"forged {rune.name} ({rune.kind})")


@command
async def prove(name: str, runs: int = 3):
    """Prove every candidate and broken rune. Writes ask for your approval."""
    async with session(name) as s:
        runes = [rune for rune in grimoire.runes(name) if rune.status != "proven"]
        report([await admit(grimoire, rune, s, runs) for rune in runes])


@command
async def health(name: str, writes: bool = False):
    """Re-prove the trusted runes and flag any that broke."""
    async with session(name) as s:
        report(await check_health(grimoire, s, writes=writes))


@command
async def repair(name: str):
    """Re-explore, re-forge and re-prove the broken runes."""
    async with session(name) as s:
        report(await repair_runes(grimoire, s, summon()))


@command
async def cast(name: str, rune: str, inputs: list[str] = typer.Argument(None, help="name=value")):
    """Cast one proven rune by hand."""
    proven = {r.name: r for r in grimoire.runes(name, "proven")}
    if rune not in proven:
        raise RuneFailed(f"{name} has no proven rune named {rune}; it has {sorted(proven)}")
    async with session(name) as s:
        result = await cast_rune(proven[rune], s, **dict(pair.split("=", 1) for pair in inputs or []))
    typer.echo(json.dumps(result, indent=2, ensure_ascii=False))


@command
async def serve(name: str):
    """Serve the app's proven runes over a mithril thread (MCP on stdio)."""
    async with session(name) as s, stdio_server() as (reader, writer):
        s.keyhole = ClosedKeyhole()  # the terminal belongs to the client here; use `gandalf keyhole` beforehand
        server = thread_for(grimoire, s)
        await server.run(reader, writer, server.create_initialization_options())


for talk in (commands.chat, commands.keyhole, commands.light, threads.seek, threads.thread):
    command(talk)
for plain in (commands.web, commands.link, commands.customers, commands.runes, commands.spell, commands.fire, threads.threads):
    app.command()(plain)
