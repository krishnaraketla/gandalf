"""gandalf eval: smoke, sweep, finalists, report."""

import asyncio

import typer

from ..minds import DEFAULT_MODEL
from ..watch.stamp import HARNESS
from . import dashboard, ledger
from .report import render
from .runner import CEILING, sweep
from .suite import ROOT, load

app = typer.Typer(no_args_is_help=True, help="Score Gandalf on the eval suite and price the run.")
LEDGER = ROOT / "evals" / "ledger.db"
RUNS = ROOT / "evals" / "runs"
REPORT = ROOT / "evals" / "report.html"
DASH_PORT = 8765


def show(*, open_dashboard: bool = False) -> None:
    """Print the text report and install the live dashboard shell beside the ledger.

    The HTML fetches `/api/report.json` from a local server that reads the ledger on each load —
    nothing is baked into the page at write time."""
    rows = ledger.rows(LEDGER)
    typer.echo(render(rows))
    path = dashboard.install(REPORT)
    typer.echo(f"Dashboard shell: {path}")
    if open_dashboard:
        typer.echo(f"Serving live ledger at http://127.0.0.1:{DASH_PORT}/  (Ctrl-C to stop)")
        dashboard.serve(LEDGER, REPORT.parent, port=DASH_PORT, open_browser=True, block=True, runs_dir=RUNS)
    else:
        typer.echo(f"Open live view: gandalf eval report --open  →  http://127.0.0.1:{DASH_PORT}/")


@app.command()
def smoke(task: str = "files.edit", open: bool = typer.Option(False, "--open", help="Open the HTML dashboard")):
    """One task on the scripted mind. Spends nothing."""
    chosen = [item for item in load() if item.id == task]
    if not chosen:
        raise typer.BadParameter(f"no task named {task}")
    asyncio.run(sweep(RUNS, LEDGER, chosen, provider="scripted", model="scripted", harness=HARNESS, scripted=True))
    show(open_dashboard=open)


@app.command("sweep")
def sweep_cmd(mind: str = typer.Option(..., help="claude, openai, deepseek, gemini or ollama"),
              harness: str = HARNESS, ceiling: float = CEILING, trials: int = 1,
              pass_at: int | None = typer.Option(
                  None, "--pass-at",
                  help="Attempts per task for pass@k (overrides --trials). Report shows pass@1 and pass@k when k>1.",
              ),
              model: str = "",
              open: bool = typer.Option(False, "--open", help="Open the HTML dashboard")):
    """One provider. Stops between tasks at the ceiling. A task already started is finished."""
    if mind not in DEFAULT_MODEL:
        raise typer.BadParameter(f"mind is one of {', '.join(DEFAULT_MODEL)}")
    attempts = pass_at if pass_at is not None else trials
    if attempts < 1:
        raise typer.BadParameter("--pass-at / --trials must be at least 1")
    asyncio.run(sweep(
        RUNS, LEDGER, load(), provider=mind, model=model or DEFAULT_MODEL[mind], harness=harness,
        trials=attempts, ceiling=ceiling,
    ))
    show(open_dashboard=open)


@app.command()
def finalists(mind: str = typer.Option(..., help="claude, openai, deepseek, gemini or ollama"),
              harness: str = HARNESS, ceiling: float = CEILING, model: str = "",
              open: bool = typer.Option(False, "--open", help="Open the HTML dashboard")):
    """Three trials of one harness and one model, with its own ceiling."""
    if mind not in DEFAULT_MODEL:
        raise typer.BadParameter(f"mind is one of {', '.join(DEFAULT_MODEL)}")
    asyncio.run(sweep(
        RUNS, LEDGER, load(), provider=mind, model=model or DEFAULT_MODEL[mind], harness=harness,
        trials=3, ceiling=ceiling,
    ))
    show(open_dashboard=open)


@app.command("report")
def report_cmd(open: bool = typer.Option(True, "--open/--no-open",
                                         help="Serve the live dashboard and open it in a browser")):
    """Print the text report and serve the live harness-by-model dashboard from the ledger."""
    show(open_dashboard=open)
