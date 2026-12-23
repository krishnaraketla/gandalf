"""HTML dashboard for the eval ledger — the browser fetches live JSON from the ledger on each load."""

import json
import re
import sqlite3
import threading
import webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from . import ledger as ledger_mod
from .report import BUDGET, finalize_costs, group, pass_at, project, suite_dollars
from .suite import load

TEMPLATE = Path(__file__).with_name("dashboard.html")
COLORS = ("--c1", "--c2", "--c3", "--c4")
DEFAULT_PORT = 8765
_SAFE = re.compile(r"^[A-Za-z0-9._-]+$")
SHOT = re.compile(r"\d{8}-\d{6}-\d{6}\.jpg")  # the names the browser gives its screenshots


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
    # A one-trial sweep leaves pass@3 blank. Once any task was run three times, a task that
    # already passed is a pass@3: another trial cannot take that pass away.
    run_has_three = any(
        len([row for row in trials if row["status"] != "not_run"]) >= 3 for trials in by.values()
    )
    for task in sorted(tasks.values(), key=lambda item: item.order):
        trials = by.get(task.id, [])
        started_trials = [row for row in trials if row["status"] != "not_run"]
        if not started_trials:
            # id, family, status, dollars, pass@1, pass@3
            task_rows.append([task.id, task.family, "not_run", None, None, None, None])
            continue
        ordered = sorted(started_trials, key=lambda row: row["trial"])
        ok = all(row["passed"] for row in ordered)
        first_ok = bool(ordered[0]["passed"])
        window = ordered[:3]
        if len(ordered) >= 3:
            any3 = any(bool(row["passed"]) for row in window)
        elif run_has_three and any(bool(row["passed"]) for row in window):
            any3 = True
        else:
            any3 = None
        # Mean $/task from billable trials only — empty 429s must not pull the slider month to $0
        usable = [row for row in ordered if row["dollars"] is not None and not row.get("empty_cost")]
        mean = (sum(row["dollars"] for row in usable) / len(usable)) if usable else None
        task_rows.append([task.id, task.family, "pass" if ok else "fail", mean, first_ok, any3, task_stats(ordered)])
        if not first_ok:
            failures_pass1.append(fail_item(task, ordered[0]))
        if any3 is not None:
            saw_pass3 = True
            if not any3:
                failed = [row for row in ordered[:3] if not row["passed"]]
                item = fail_item(task, failed[0])
                item["reason"] = "; ".join(dict.fromkeys(fail_reason(row) for row in failed))
                failures_pass3.append(item)
    times = [trial_ms(row) for row in started]
    return {
        "id": f"{harness}-{model}-{run_id}".replace(" ", "-")[:80],
        "harness": harness,
        "model": model,
        "run": run_id,
        "git": next((row.get("git") for row in started if row.get("git")), ""),
        "prompt_hash": next((row.get("prompt_hash") for row in started if row.get("prompt_hash")), ""),
        "when": max((row.get("started") or "") for row in rows),
        "latency": median(times),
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
        "n": sum(1 for row in task_rows if row[2] != "not_run"),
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


def fail_item(task, row) -> dict:
    return {
        "id": task.id, "family": task.family, "reason": fail_reason(row),
        "casts": row.get("casts") or 0, "mines": row.get("mines") or 0,
        "checklist": row.get("checklist"), "cap": row.get("cap") or 0,
    }


def task_stats(trials: list[dict]) -> dict:
    """One task's tokens and model time, summed over its trials: input (cached included), cached input, output, model ms."""
    return {
        "in": sum(row["input"] or 0 for row in trials),
        "cache": sum(row["cache_read"] or 0 for row in trials),
        "out": sum(row["output"] or 0 for row in trials),
        "model_ms": sum(row["model_ms"] or 0 for row in trials),
    }


def trial_ms(row: dict) -> float:
    return (row.get("model_ms") or 0) + (row.get("rune_ms") or 0) + (row.get("other_ms") or 0)


def median(values: list[float]) -> float | None:
    values = sorted(values)
    if not values:
        return None
    mid = len(values) // 2
    return values[mid] if len(values) % 2 else (values[mid - 1] + values[mid]) / 2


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
    cap, casts = row.get("cap") or 0, row.get("casts") or 0
    if cap and casts >= cap:
        bits.append(f"hit {int(cap)}-move cap")
    elif casts <= 1:
        bits.append("stopped early")
    if row.get("status") and row["status"] not in {"fail", "pass", "not_run"}:
        bits.append(row["status"])
    return "; ".join(bits) if bits else (row.get("status") or "fail")


def trial_home(runs_dir: Path, run_id: str, task: str, trial: int) -> Path:
    """Directory for one trial under evals/runs — `{trial}-{task-with-dashes}`."""
    if not _SAFE.fullmatch(run_id) or not _SAFE.fullmatch(task):
        raise ValueError("bad run or task id")
    if not isinstance(trial, int) or trial < 0 or trial > 99:
        raise ValueError("bad trial")
    return Path(runs_dir) / run_id / f"{trial}-{task.replace('.', '-')}"


def casting_from(home: Path, trace: str = "") -> dict:
    """Casting for this trial. A collided home can hold another run's later answer."""
    path = Path(home) / "record.jsonl"
    if not path.is_file():
        return {}
    castings = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("event") == "casting":
            castings.append(event)
    if not castings:
        return {}
    matched = [event for event in castings if trace and event.get("trace") == trace]
    casting = matched[-1] if matched else castings[-1]
    return {
        "request": casting.get("request") or "",
        "wove": list(casting.get("wove") or []),
        "answer": casting.get("answer") or "",
        "at": casting.get("at") or "",
    }


def spans_from(home: Path) -> list[tuple]:
    """Every span of this trial, oldest first: name, ok, attributes."""
    path = Path(home) / "telemetry.db"
    if not path.is_file():
        return []
    db = sqlite3.connect(path)
    try:
        rows = db.execute("select name, ok, attributes from spans order by started").fetchall()
    except sqlite3.Error:
        return []
    finally:
        db.close()
    found = []
    for name, ok, raw in rows:
        try:
            attributes = json.loads(raw or "{}")
        except json.JSONDecodeError:
            attributes = {}
        found.append((name, bool(ok), attributes if isinstance(attributes, dict) else {}))
    return found


def content_of(attributes: dict, key: str) -> str:
    value = attributes.get(f"gandalf.content.{key}")
    return value if isinstance(value, str) else ""


def calls_from(home: Path) -> list[dict]:
    """Each model call of this trial in order: tokens, and the prompt and reply when content was kept."""
    calls = []
    for _, _, attributes in spans_from(home):
        if attributes.get("gen_ai.operation.name") != "chat" or attributes.get("gen_ai.usage.input_tokens") is None:
            continue
        call = {
            "input": int(attributes.get("gen_ai.usage.input_tokens") or 0),
            "cached": int(attributes.get("gen_ai.usage.cache_read.input_tokens") or 0),
            "output": int(attributes.get("gen_ai.usage.output_tokens") or 0),
        }
        if model := attributes.get("gen_ai.response.model") or attributes.get("gen_ai.request.model"):
            call["model"] = str(model)
        for key in ("system", "prompt", "reply"):
            if text := content_of(attributes, key):
                call[key] = text
        if call.get("system") or call.get("prompt"):
            call["parts"] = marked_parts(call.get("system") or "", call.get("prompt") or "", call["cached"], call["input"])
        calls.append(call)
    return calls


def prompt_parts(system: str, prompt: str) -> list[dict]:
    """The kept prompt in the order the model saw it: system, then each message."""
    parts = [{"role": "system", "text": system}] if system else []
    if not prompt:
        return parts
    try:
        messages = json.loads(prompt)
    except json.JSONDecodeError:
        messages = None
    if isinstance(messages, list):
        for message in messages:
            if isinstance(message, dict) and message.get("text"):
                parts.append({"role": str(message.get("source") or "message"), "text": str(message["text"])})
        return parts
    parts.append({"role": "prompt", "text": prompt})
    return parts


def marked_parts(system: str, prompt: str, cached: int, incoming: int) -> list[dict]:
    """Split each prompt part into the cached prefix and the fresh tail. The cut is an estimate:
    providers report a token count, and some of those tokens are framing that the inspect text does not show."""
    parts = prompt_parts(system, prompt)
    counts = [token_count(part["text"]) for part in parts]
    visible = sum(counts)
    fresh = min(visible, max(0, incoming - cached))
    left = max(0, visible - fresh)
    marked = []
    for part, count in zip(parts, counts):
        take = min(count, left)
        cached_text = token_prefix(part["text"], take)
        marked.append({
            "role": part["role"],
            "text": part["text"],
            "cached": cached_text,
            "fresh": part["text"][len(cached_text):],
        })
        left -= take
    return marked


def token_count(text: str) -> int:
    ids = token_ids(text)
    return len(ids) if ids is not None else max(1, (len(text) + 3) // 4) if text else 0


def token_prefix(text: str, tokens: int) -> str:
    if tokens <= 0 or not text:
        return ""
    ids = token_ids(text)
    if ids is None:
        chars = min(len(text), tokens * 4)
        return text[:chars]
    if tokens >= len(ids):
        return text
    return _encoding().decode(ids[:tokens])


def token_ids(text: str) -> list[int] | None:
    encoding = _encoding()
    return None if encoding is None else encoding.encode(text)


_ENCODER = False


def _encoding():
    """GPT's tokenizer when tiktoken is installed; otherwise inspect falls back to characters."""
    global _ENCODER
    if _ENCODER is False:
        try:
            import tiktoken
            _ENCODER = tiktoken.get_encoding("o200k_base")
        except Exception:
            _ENCODER = None
    return _ENCODER


def tools_from(home: Path) -> list[dict]:
    """Each rune cast of this trial: name, whether it worked, and the input and result when content was kept."""
    tools = []
    for name, ok, attributes in spans_from(home):
        if attributes.get("gen_ai.operation.name") != "execute_tool":
            continue
        tool = {
            "rune": attributes.get("gen_ai.tool.name") or name.removeprefix("execute_tool "),
            "ok": bool(attributes["gandalf.rune.ok"]) if "gandalf.rune.ok" in attributes else ok,
        }
        if text := content_of(attributes, "inputs"):
            tool["inputs"] = text
        if text := content_of(attributes, "result"):
            tool["result"] = text
        tools.append(tool)
    return tools


def shots_from(home: Path, trace: str = "") -> list[dict]:
    """Screenshots this trial's browser kept, in the order they were taken."""
    root = Path(home) / "shots"
    if not root.is_dir():
        return []
    found, seen = [], set()
    record = Path(home) / "record.jsonl"
    if record.is_file():
        for line in record.read_text(encoding="utf-8", errors="replace").splitlines():
            if not line.strip():
                continue
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            if event.get("event") != "browser_shot":
                continue
            if trace and event.get("trace") and event.get("trace") != trace:
                continue
            name = Path(str(event.get("shot") or "")).name
            if name in seen or not SHOT.fullmatch(name) or not (root / name).is_file():
                continue
            seen.add(name)
            found.append({"name": name, "url": event.get("url") or ""})
    if found:
        return found
    return [{"name": path.name, "url": ""} for path in sorted(root.iterdir())
            if path.is_file() and SHOT.fullmatch(path.name)]


def shot_path(runs_dir: Path, run_id: str, task: str, trial: int, name: str) -> Path:
    """The JPEG for one trial screenshot. Only the names the browser makes are served."""
    if not SHOT.fullmatch(name):
        raise ValueError("bad shot")
    home = trial_home(runs_dir, run_id, task, trial)
    path = (home / "shots" / name).resolve()
    root = (home / "shots").resolve()
    if path.parent != root or not path.is_file():
        raise FileNotFoundError(name)
    return path


def workspace_names(home: Path, limit: int = 40) -> list[str]:
    root = Path(home) / "workspace"
    if not root.is_dir():
        return []
    names = sorted(str(path.relative_to(root)) for path in root.rglob("*") if path.is_file())
    return names[:limit]


def _rel_home(home: Path, runs_dir: Path) -> str:
    try:
        return str(home.relative_to(Path(runs_dir).parent))
    except ValueError:
        return str(home)


def inspect_task(runs_dir: Path, ledger_path: Path, run_id: str, task: str) -> dict:
    """Ledger rows plus on-disk casting for each trial of one task in a run."""
    if not _SAFE.fullmatch(run_id) or not _SAFE.fullmatch(task):
        raise ValueError("bad run or task id")
    rows = [
        row for row in ledger_mod.rows(Path(ledger_path))
        if row.get("run_id") == run_id and row.get("task") == task
    ]
    rows = sorted(rows, key=lambda row: row.get("trial") or 0)
    trials = []
    for row in rows:
        trial = int(row.get("trial") or 0)
        home = trial_home(runs_dir, run_id, task, trial)
        casting = casting_from(home, row.get("trace") or "") if home.is_dir() else {}
        trials.append({
            "trial": trial,
            "status": row.get("status"),
            "passed": bool(row.get("passed")) if row.get("passed") is not None else None,
            "checklist": row.get("checklist"),
            "mines": row.get("mines") or 0,
            "unknown": row.get("unknown") or 0,
            "casts": row.get("casts"),
            "repeats": row.get("repeats") or 0,
            "dollars": row.get("dollars"),
            "ms": trial_ms(row),
            "reason": fail_reason(row) if not row.get("passed") else "",
            "home": _rel_home(home, runs_dir) if home.is_dir() else "",
            "request": casting.get("request") or "",
            "wove": casting.get("wove") or [],
            "answer": casting.get("answer") or "",
            "at": casting.get("at") or "",
            "files": workspace_names(home) if home.is_dir() else [],
            "calls": calls_from(home) if home.is_dir() else [],
            "tools": tools_from(home) if home.is_dir() else [],
            "shots": shots_from(home, row.get("trace") or "") if home.is_dir() else [],
            "missing": not home.is_dir(),
        })
    return {"run": run_id, "task": task, "trials": trials}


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
    runs_dir: Path = Path("evals/runs")

    def __init__(self, *args, directory: str | None = None, **kwargs):
        super().__init__(*args, directory=directory, **kwargs)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        if path in {"/api/report.json", "/data.json"}:
            return self._json(payload(self.ledger_path))
        if path == "/api/inspect.json":
            query = parse_qs(parsed.query)
            run_id = (query.get("run") or [""])[0]
            task = (query.get("task") or [""])[0]
            try:
                body = inspect_task(self.runs_dir, self.ledger_path, run_id, task)
            except ValueError as err:
                return self._json({"error": str(err)}, status=400)
            return self._json(body)
        if path == "/api/shot":
            query = parse_qs(parsed.query)
            run_id = (query.get("run") or [""])[0]
            task = (query.get("task") or [""])[0]
            name = (query.get("name") or [""])[0]
            try:
                trial = int((query.get("trial") or ["0"])[0])
                file = shot_path(self.runs_dir, run_id, task, trial, name)
            except ValueError as err:
                return self._json({"error": str(err)}, status=400)
            except FileNotFoundError:
                return self._json({"error": "no such shot"}, status=404)
            return self._bytes(file.read_bytes(), "image/jpeg")
        if path in {"/", "/index.html"}:
            self.path = "/report.html"
        return super().do_GET()

    def _json(self, data: dict, status: int = 200):
        body = json.dumps(data, separators=(",", ":"), ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _bytes(self, body: bytes, content_type: str, status: int = 200):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):  # quieter than the default access log
        pass


def serve(ledger_path: Path, static_dir: Path, *, port: int = DEFAULT_PORT, open_browser: bool = False,
          block: bool = True, runs_dir: Path | None = None) -> ThreadingHTTPServer:
    """Serve `static_dir` (with report.html) and live ledger JSON. Returns the server."""
    ledger_path, static_dir = Path(ledger_path), Path(static_dir)
    install(static_dir / "report.html")
    handler = partial(_Handler, directory=str(static_dir))
    _Handler.ledger_path = ledger_path
    _Handler.runs_dir = Path(runs_dir) if runs_dir is not None else ledger_path.parent / "runs"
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
