"""Dashboard for the live Tuesday ledger. The official eval dashboard stays on its own port."""

import json
import re
import socket
import threading
import time
import webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from . import ledger as ledger_mod
from . import live, scenes
from .dashboard import fail_reason
from .report import BUDGET, finalize_costs, project, suite_dollars

TEMPLATE = Path(__file__).with_name("live_dashboard.html")
DEFAULT_PORT = 8766
WEB_FROM = 8701
_SAFE = re.compile(r"^[A-Za-z0-9._-]+$")
_OPEN: dict[str, dict] = {}


def install(path: Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(TEMPLATE.read_text())
    return path


def payload(ledger_path: Path, homes: Path | None = None) -> dict:
    return data(ledger_mod.rows(Path(ledger_path)), homes or live.HOMES)


def data(rows: list[dict], homes: Path) -> dict:
    turns = {task.id: task for task in scenes.load()}
    runs = []
    grouped: dict[str, list[dict]] = {}
    for row in rows:
        grouped.setdefault(row["run_id"], []).append(row)
    for run_id, run_rows in grouped.items():
        run_rows = finalize_costs(run_rows)
        started = [row for row in run_rows if row["status"] != "not_run"]
        home = Path(homes) / run_id
        chats = chat_titles(home) if home.is_dir() else []
        ordered = []
        for task in sorted(turns.values(), key=lambda item: item.order):
            found = [row for row in run_rows if row["task"] == task.id]
            if not found:
                continue
            row = sorted(found, key=lambda item: item.get("trial") or 0)[0]
            ordered.append({
                "id": task.id,
                "chat": task.chat,
                "family": task.family,
                "status": row["status"],
                "passed": bool(row["passed"]) if row.get("passed") is not None else None,
                "checklist": row.get("checklist"),
                "dollars": row.get("dollars"),
                "casts": row.get("casts") or 0,
                "input": row.get("input") or 0,
                "cache": row.get("cache_read") or 0,
                "output": row.get("output") or 0,
                "reasoning": row.get("reasoning") or 0,
                "reason": "" if row.get("passed") else fail_reason(row),
            })
        dollars = suite_dollars(started)
        month, missing = project(run_rows, turns)
        runs.append({
            "run": run_id,
            "model": next((row.get("model") for row in run_rows), ""),
            "harness": next((row.get("harness") for row in run_rows), ""),
            "when": max((row.get("started") or "") for row in run_rows),
            "started": len(started),
            "passed": sum(1 for row in started if row.get("passed")),
            "suite": dollars,
            "month": month,
            "month_missing": missing,
            "home": str(home) if home.is_dir() else "",
            "chats": len(chats),
            "past": max(0, len(chats) - len({task.chat for task in turns.values()})),
            "turns": ordered,
            "misses": [turn["id"] for turn in ordered if turn["passed"] is False],
        })
    runs.sort(key=lambda item: item["when"], reverse=True)
    weights = {task.id: task.weight for task in turns.values() if task.weight}
    return {"budget": BUDGET, "weights": weights, "runs": runs}


def chat_titles(home: Path) -> list[str]:
    root = Path(home) / "chats"
    if not root.is_dir():
        return []
    titles = []
    for file in root.glob("*.jsonl"):
        found = [json.loads(line) for line in file.read_text().splitlines() if line.strip()]
        names = [event["text"] for event in found if event.get("type") == "title"]
        if names:
            titles.append(names[-1])
    return titles


def inspect_turn(homes: Path, ledger_path: Path, run_id: str, task_id: str) -> dict:
    if not _SAFE.fullmatch(run_id) or not _SAFE.fullmatch(task_id):
        raise ValueError("bad run or turn id")
    turns = {task.id: task for task in scenes.load()}
    if task_id not in turns:
        raise ValueError("no such turn")
    task = turns[task_id]
    rows = [row for row in ledger_mod.rows(Path(ledger_path)) if row.get("run_id") == run_id and row.get("task") == task_id]
    row = rows[0] if rows else {}
    home = Path(homes) / run_id
    events, chat_id, title = [], "", task.chat
    if home.is_dir():
        chat_id, title = chat_for(home, task_id, task.chat)
        if chat_id:
            events = turn_events(home, chat_id, task_id)
    return {
        "run": run_id,
        "task": task_id,
        "chat": title,
        "chat_id": chat_id,
        "status": row.get("status"),
        "passed": bool(row.get("passed")) if row.get("passed") is not None else None,
        "checklist": row.get("checklist"),
        "dollars": row.get("dollars"),
        "reason": "" if row.get("passed") else fail_reason(row) if row else "no ledger row",
        "home": str(home) if home.is_dir() else "",
        "events": events,
        "files": workspace_files(home) if home.is_dir() else [],
    }


def chat_for(home: Path, task_id: str, fallback: str) -> tuple[str, str]:
    path = Path(home) / "eval-chats.json"
    if path.is_file():
        data = json.loads(path.read_text())
        for item in data.get("chats") or []:
            if item.get("task") == task_id:
                return item.get("id") or "", item.get("chat") or fallback
    return "", fallback


def turn_events(home: Path, chat_id: str, task_id: str) -> list[dict]:
    """The slice of the chat that belongs to this turn: from its user message to the next one."""
    from ..home import Home

    kept = Home(home).chats.read(chat_id)
    users = [index for index, event in enumerate(kept) if event.get("type") == "user"]
    order = [task.id for task in scenes.load() if task.chat == _chat_title(home, task_id)]
    if task_id not in order or not users:
        return [_show(event) for event in kept if event.get("type") in {"user", "say", "cast", "result", "error"}]
    which = order.index(task_id)
    if which >= len(users):
        return []
    start = users[which]
    end = users[which + 1] if which + 1 < len(users) else len(kept)
    return [_show(event) for event in kept[start:end] if event.get("type") in {"user", "say", "cast", "result", "error"}]


def _chat_title(home: Path, task_id: str) -> str:
    path = Path(home) / "eval-chats.json"
    if path.is_file():
        for item in json.loads(path.read_text()).get("chats") or []:
            if item.get("task") == task_id:
                return item.get("chat") or ""
    return ""


def _show(event: dict) -> dict:
    kind = event.get("type")
    if kind == "cast":
        return {"type": "cast", "rune": event.get("rune") or "", "inputs": event.get("inputs") or {}}
    return {"type": kind, "text": str(event.get("text") or "")[:4000], "ok": event.get("ok")}


def port_free(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.2)
        return sock.connect_ex(("127.0.0.1", port)) != 0


def free_port(start: int = WEB_FROM) -> int:
    for port in range(start, start + 40):
        if port_free(port):
            return port
    raise RuntimeError("no free port for the web app")


def launch_home(homes: Path, run_id: str, ledger_path: Path | None = None) -> dict:
    """Start Gandalf's web app on this sweep's home, or reuse the one already running."""
    if not _SAFE.fullmatch(run_id):
        raise ValueError("bad run id")
    live.home_for(run_id, homes)
    ledger_path = Path(ledger_path) if ledger_path is not None else live.LEDGER
    mind, model = live.sweep_mind(run_id, ledger_path)
    effort = live.sweep_effort(run_id, homes)
    kept = _OPEN.get(run_id)
    if (kept and kept["proc"].poll() is None and not port_free(kept["port"])
            and kept.get("mind") == mind and kept.get("model") == model and kept.get("effort") == effort):
        return {"run": run_id, "port": kept["port"], "url": kept["url"], "home": kept["home"],
                "mind": mind, "model": model, "effort": effort}
    if kept and kept["proc"].poll() is None:
        kept["proc"].terminate()
    port = free_port()
    proc = live.start_web(run_id, port, homes, ledger_path)
    deadline = time.time() + 40  # about 5 seconds as a rule, 16 on a busy machine
    while time.time() < deadline:
        if proc.poll() is not None:
            raise RuntimeError(f"the web app exited before it listened on {port}")
        if not port_free(port):
            url = f"http://127.0.0.1:{port}/"
            home = str(live.home_for(run_id, homes))
            _OPEN[run_id] = {"proc": proc, "port": port, "url": url, "home": home,
                             "mind": mind, "model": model, "effort": effort}
            return {"run": run_id, "port": port, "url": url, "home": home,
                    "mind": mind, "model": model, "effort": effort}
        time.sleep(0.1)
    proc.terminate()
    raise RuntimeError(f"the web app did not start on {port}")


def workspace_files(home: Path) -> list[str]:
    root = Path(home) / "workspace"
    if not root.is_dir():
        return []
    return sorted(str(path.relative_to(root)) for path in root.rglob("*") if path.is_file())[:80]


class _Handler(SimpleHTTPRequestHandler):
    ledger_path: Path = live.LEDGER
    homes: Path = live.HOMES

    def __init__(self, *args, directory: str | None = None, **kwargs):
        super().__init__(*args, directory=directory, **kwargs)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        if path in {"/api/report.json", "/data.json"}:
            return self._json(payload(self.ledger_path, self.homes))
        if path == "/api/inspect.json":
            query = parse_qs(parsed.query)
            try:
                body = inspect_turn(self.homes, self.ledger_path, (query.get("run") or [""])[0], (query.get("task") or [""])[0])
            except ValueError as err:
                return self._json({"error": str(err)}, status=400)
            return self._json(body)
        if path == "/api/open.json":
            query = parse_qs(parsed.query)
            try:
                body = launch_home(self.homes, (query.get("run") or [""])[0], self.ledger_path)
            except ValueError as err:
                return self._json({"error": str(err)}, status=400)
            except RuntimeError as err:
                return self._json({"error": str(err)}, status=500)
            return self._json(body)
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

    def log_message(self, format, *args):
        pass


def serve(ledger_path: Path, static_dir: Path, *, port: int = DEFAULT_PORT, open_browser: bool = False,
          block: bool = True, homes: Path | None = None) -> ThreadingHTTPServer:
    ledger_path, static_dir = Path(ledger_path), Path(static_dir)
    install(static_dir / "report.html")
    handler = partial(_Handler, directory=str(static_dir))
    _Handler.ledger_path = ledger_path
    _Handler.homes = Path(homes) if homes is not None else live.HOMES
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
