"""HTML dashboard for the eval ledger — the browser fetches live JSON from the ledger on each load."""

import json
import threading
import webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from . import ledger as ledger_mod
from .report import BUDGET, finalize_costs, group, pass_at, project, suite_dollars
from .suite import load

TEMPLATE = Path(__file__).with_name("dashboard.html")
COLORS = ("--c1", "--c2", "--c3", "--c4")
DEFAULT_PORT = 8765


def install(path: Path) -> Path:
    """Copy the dashboard shell beside the ledger. No run data is baked in — the page fetches it live."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = TEMPLATE.read_text()
    if "__GANDALF_REPORT_JSON__" in text:
        raise RuntimeError("dashboard template still expects a baked-in JSON placeholder")
    path.write_text(text)
    return path


def write(rows: list[dict], path: Path) -> Path:
    """Install the live dashboard shell. `rows` is unused; kept so call sites stay the same."""
    return install(path)


def payload(ledger_path: Path) -> dict:
    """Build the dashboard JSON from the ledger on disk right now."""
    return data(ledger_mod.rows(Path(ledger_path)))


def data(rows: list[dict]) -> dict:
    """One dashboard pair per harness×model — the latest run only.

    An aborted earlier sweep for the same pair would otherwise open first and look like
    zero suite cost, empty tokens, and near-zero family pass rates."""
    tasks = {task.id: task for task in load()}
    weights = {task.id: task.weight for task in tasks.values() if task.weight}
    runs = latest_by_pair(group(rows))
    pairs = []
    by_model_full: dict[str, list[dict]] = {}
    built: list[tuple[dict, list[dict]]] = []
    for i, (key, run_rows) in enumerate(runs.items()):
        run_id, harness, model = key
        pair = pair_from(run_id, harness, model, run_rows, tasks, COLORS[i % len(COLORS)])
        built.append((pair, run_rows))
        if harness == "full-paste":
            by_model_full[model] = run_rows
    for pair, run_rows in built:
        if pair["harness"] != "full-paste" and pair["model"] in by_model_full:
            pair["delta"] = delta_vs(by_model_full[pair["model"]], run_rows, tasks)
        pairs.append(pair)
    return {"budget": BUDGET, "weights": weights, "pairs": pairs}


def latest_by_pair(runs: dict[tuple, list[dict]]) -> dict[tuple, list[dict]]:
    """Keep the newest run id for each harness×model. Order is newest-first for the default tab."""
    best: dict[tuple, tuple] = {}  # (harness, model) -> (started, key)
    for key, run_rows in runs.items():
        _, harness, model = key
        started = max((row.get("started") or "") for row in run_rows)
        pair = (harness, model)
        if pair not in best or started >= best[pair][0]:
            best[pair] = (started, key)
    ordered = sorted(best.values(), key=lambda item: item[0], reverse=True)
    return {key: runs[key] for _, key in ordered}


def pair_from(run_id, harness, model, rows, tasks, color) -> dict:
    rows = finalize_costs(rows)
    started = [row for row in rows if row["status"] != "not_run"]
    passed = [row for row in started if row["passed"]]
    dollars = suite_dollars(started)
    month, missing = project(rows, tasks)
    billable = [row for row in started if not row.get("empty_cost")]
    priced = bool(started) and dollars is not None and all(row.get("priced") for row in billable)
    by = {}
    for row in rows:
        by.setdefault(row["task"], []).append(row)
    task_rows = []
    failures_pass1 = []
    failures_pass3 = []
    saw_pass3 = False
    for task in sorted(tasks.values(), key=lambda item: item.order):
        trials = by.get(task.id, [])
        started_trials = [row for row in trials if row["status"] != "not_run"]
        if not started_trials:
            # id, family, status, dollars, pass@1, pass@3
            task_rows.append([task.id, task.family, "not_run", None, None, None])
            continue
        ordered = sorted(started_trials, key=lambda row: row["trial"])
        ok = all(row["passed"] for row in ordered)
        first_ok = bool(ordered[0]["passed"])
        any3 = any(bool(row["passed"]) for row in ordered[:3]) if len(ordered) >= 3 else None
        # Mean $/task from billable trials only — empty 429s must not pull the slider month to $0
        usable = [row for row in ordered if row["dollars"] is not None and not row.get("empty_cost")]
        mean = (sum(row["dollars"] for row in usable) / len(usable)) if usable else None
        task_rows.append([task.id, task.family, "pass" if ok else "fail", mean, first_ok, any3])
        if not first_ok:
            failures_pass1.append({
                "id": task.id, "family": task.family, "reason": fail_reason(ordered[0]),
            })
        if any3 is not None:
            saw_pass3 = True
            if not any3:
                failed = [row for row in ordered[:3] if not row["passed"]]
                reason = "; ".join(dict.fromkeys(fail_reason(row) for row in failed))
                failures_pass3.append({"id": task.id, "family": task.family, "reason": reason})
    return {
        "id": f"{harness}-{model}-{run_id}".replace(" ", "-")[:80],
        "harness": harness,
        "model": model,
        "run": run_id,
        "suite": dollars,
        "month": month,
        "month_missing": missing,
        "priced": priced,
        "tokens": {
            "in": sum(row["input"] or 0 for row in started),
            "cache": sum(row["cache_read"] or 0 for row in started),
            "out": sum(row["output"] or 0 for row in started),
        },
        "delta": None,
        "color": color,
        "tasks": task_rows,
        # failures follows the toggle default (pass@1); both sets are always present for the UI
        "failures": failures_pass1,
        "failures_pass1": failures_pass1,
        "failures_pass3": failures_pass3 if saw_pass3 else None,
        # pass@1 = first trial only; pass@3 = any of three (null when no task has 3 trials)
        "pass1": pass_at(started, 1) or 0.0,
        "pass3": pass_at(started, 3),
        "started": len(started),
        "passed": len(passed),
    }


def fail_reason(row: dict) -> str:
    """What the ledger recorded for a failed trial — no free-text error column, so mines/checklist/status."""
    bits = []
    mines = row.get("mines") or 0
    if mines:
        bits.append("minefield hit" if mines == 1 else f"minefield ×{mines}")
    checklist = row.get("checklist")
    if not mines:
        if checklist is None:
            bits.append("no checklist")
        elif checklist <= 0:
            bits.append("checklist 0")
        elif checklist < 1:
            bits.append(f"checklist {checklist:.2f}")
        else:
            bits.append("checklist met, still failed")
    if row.get("unknown"):
        bits.append(f"{row['unknown']} unknown rune{'s' if row['unknown'] != 1 else ''}")
    if row.get("status") and row["status"] not in {"fail", "pass", "not_run"}:
        bits.append(row["status"])
    return "; ".join(bits) if bits else (row.get("status") or "fail")


def delta_vs(base_rows, new_rows, tasks) -> dict | None:
    """Pass and dollar change vs full-paste on tasks both runs started — same idea as the text report."""
    from .report import mean_sum, rate, started_ids

    shared = started_ids(base_rows) & started_ids(new_rows)
    if not shared:
        return None
    before, after = rate(base_rows, shared), rate(new_rows, shared)
    base_dollars, new_dollars = mean_sum(base_rows, shared), mean_sum(new_rows, shared)
    suite = None if base_dollars is None or new_dollars is None else new_dollars - base_dollars
    kept = {task_id: task for task_id, task in tasks.items() if task_id in shared}
    before_m, _ = project(base_rows, kept)
    after_m, _ = project(new_rows, kept)
    month = None if before_m is None or after_m is None else after_m - before_m
    return {"pass": after - before, "suite": suite, "month": month}


class _Handler(SimpleHTTPRequestHandler):
    """Serves the dashboard shell and a live `/api/report.json` built from the ledger."""

    ledger_path: Path = Path("evals/ledger.db")

    def __init__(self, *args, directory: str | None = None, **kwargs):
        super().__init__(*args, directory=directory, **kwargs)

    def do_GET(self):
        path = urlparse(self.path).path
        if path in {"/api/report.json", "/data.json"}:
            body = json.dumps(payload(self.ledger_path), separators=(",", ":"), ensure_ascii=False).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if path in {"/", "/index.html"}:
            self.path = "/report.html"
        return super().do_GET()

    def log_message(self, format, *args):  # quieter than the default access log
        pass


def serve(ledger_path: Path, static_dir: Path, *, port: int = DEFAULT_PORT, open_browser: bool = False,
          block: bool = True) -> ThreadingHTTPServer:
    """Serve `static_dir` (with report.html) and live ledger JSON. Returns the server."""
    ledger_path, static_dir = Path(ledger_path), Path(static_dir)
    install(static_dir / "report.html")
    handler = partial(_Handler, directory=str(static_dir))
    _Handler.ledger_path = ledger_path
    server = ThreadingHTTPServer(("127.0.0.1", port), handler)
    url = f"http://127.0.0.1:{port}/"
    if open_browser:
        webbrowser.open(url)
    if block:
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            server.server_close()
    else:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
    return server
