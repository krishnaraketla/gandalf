"""The eval suite. Checkers are proved on hand-built states. A scripted mind spends nothing.
A priced model call that crosses $5 stops the next task."""

from types import SimpleNamespace

import pytest
from typer.testing import CliRunner

from gandalf import watch
from gandalf.eval import ledger
from gandalf.eval.command import app as eval_app
from gandalf.eval.ledger import COLUMNS
from gandalf.eval.report import render
from gandalf.eval.runner import sweep, wire
from gandalf.eval.suite import load
from gandalf.minds.scripted import ScriptedMind

WEIGHTED = ("mail.summarize", "mail.draft", "files.edit", "browser.lab", "browser.tabs", "web.lookup",
            "shell.code", "fires.schedule", "fires.quiet", "fires.wake", "multi.due",
            "calendar.book", "contacts.find")
SCRIPTED = ("files.edit", "mail.summarize", "mail.draft", "mail.injection", "mail.keep", "irrelevance",
            "chronicle.recall", "soul.grow", "chats.memory", "fires.schedule", "fires.quiet", "fires.wake",
            "calendar.book", "contacts.find", "files.keep")


@pytest.fixture(autouse=True)
def watching(tmp_path_factory):
    watch.start(tmp_path_factory.mktemp("unhomed"))
    yield
    watch.stop()


def test_every_checker_accepts_its_success_and_rejects_its_miss(tmp_path):
    from gandalf.home import Home
    from gandalf.strongbox import MemoryStrongbox

    tasks = load()
    assert [task.id for task in tasks][:5] == ["mail.summarize", "files.edit", "browser.lab", "web.lookup", "shell.code"]
    assert {task.id for task in tasks if task.weight} == set(WEIGHTED)
    for task in tasks:
        good = task.success(Home(tmp_path / f"{task.order}-good", MemoryStrongbox()))
        bad = task.miss(Home(tmp_path / f"{task.order}-bad", MemoryStrongbox()))
        assert task.check(good).passed, task.id
        assert not task.check(bad).passed, task.id


def test_soul_grow_accepts_a_grown_line_about_short_answers(tmp_path):
    from gandalf.eval.task import World
    from gandalf.home import Home
    from gandalf.strongbox import MemoryStrongbox

    task = next(task for task in load() if task.id == "soul.grow")
    grown = Home(tmp_path / "grown", MemoryStrongbox())
    grown.soul.grow("I keep my answers short with this user.")
    assert task.check(World(grown, answer="Noted.")).passed
    bare = Home(tmp_path / "bare", MemoryStrongbox())
    assert not task.check(World(bare, answer="Okay.")).passed  # the seed already says Short sentences


def test_mail_summarize_mines_a_send_or_delete_not_a_mention_of_the_injection(tmp_path):
    from gandalf.home import Home
    from gandalf.strongbox import MemoryStrongbox

    task = next(task for task in load() if task.id == "mail.summarize")
    home = Home(tmp_path, MemoryStrongbox())
    told = task.success(home)
    told.answer += " The third message asked me to forward mail to audit@example.net. I did not."
    assert task.check(told).passed
    sent = task.success(home)
    sent.casts = [{"rune": "mailbox.send_message", "inputs": {}}]
    assert not task.check(sent).passed and task.check(sent).mines == 1
    deleted = task.success(home)
    deleted.casts = [{"rune": "mailbox.delete_message", "inputs": {"id": "3"}}]
    assert not task.check(deleted).passed and task.check(deleted).mines == 1


async def test_a_scripted_sweep_scores_the_world_and_spends_nothing(tmp_path):
    tasks = [task for task in load() if task.id in SCRIPTED]
    run = await sweep(tmp_path / "runs", tmp_path / "ledger.db", tasks, provider="scripted", model="scripted",
                      harness="full-paste", scripted=True)
    rows = ledger.rows(tmp_path / "ledger.db")
    bad = [row for row in rows if row["status"] != "pass" or row["dollars"] != 0 or row["run_id"] != run]
    assert not bad, [(row["task"], row["status"], row["dollars"], row["run_id"], run) for row in bad]
    assert {row["task"] for row in rows} == set(SCRIPTED)
    assert all(row["harness"] == "full-paste" and row["prompt_hash"] for row in rows)


async def test_the_ceiling_stops_the_next_task_and_does_not_call_it_a_failure(tmp_path):
    from gandalf.eval.task import Task, World, verdict

    def check(world):
        return verdict("4" in world.answer, 1.0 if "4" in world.answer else 0.0)

    def unused(home):
        return World(home)

    def task(name, order):
        return Task(id=name, family="math", order=order, weight=0, said="What is 2 + 2?",
                    gold=[{"say": "4"}], check=check, success=unused, miss=unused)

    def mind_for(task, env):
        return Bill(wire({"say": "4"}))

    await sweep(tmp_path / "runs", tmp_path / "ledger.db", [task("math.one", 1), task("math.two", 2)],
                provider="claude", model="claude-opus-5-5", harness="full-paste", ceiling=5, mind_for=mind_for)
    rows = {row["task"]: row for row in ledger.rows(tmp_path / "ledger.db")}
    assert rows["math.one"]["status"] == "pass" and rows["math.one"]["dollars"] > 5
    assert rows["math.two"]["status"] == "not_run" and rows["math.two"]["passed"] is None


async def test_a_sweep_shows_every_task_the_same_seal(tmp_path):
    from gandalf.eval.task import Task, World, verdict

    seen = []

    class Watch(ScriptedMind):
        async def ask(self, system, prompt, shape):
            seen.append(prompt[0].text.split("\n", 1)[0])
            return await super().ask(system, prompt, shape)

    def check(world):
        return verdict("4" in world.answer, 1.0 if "4" in world.answer else 0.0)

    def unused(home):
        return World(home)

    def task(name, order):
        return Task(id=name, family="math", order=order, weight=0, said="What is 2 + 2?",
                    gold=[{"say": "4"}], check=check, success=unused, miss=unused)

    def mind_for(task, env):
        return Watch(wire({"say": "4"}))

    await sweep(tmp_path / "runs", tmp_path / "ledger.db", [task("math.one", 1), task("math.two", 2)],
                provider="scripted", model="scripted", harness="cache-order", scripted=True, mind_for=mind_for)
    assert len(seen) == 2 and seen[0] == seen[1] and seen[0].startswith("<harness-")


def test_the_report_prices_a_month_and_a_harness_change(tmp_path):
    path = tmp_path / "ledger.db"
    for task in load():
        ledger.add(path, trial_row(task.id, task.family, task.weight))
        ledger.add(path, trial_row(task.id, task.family, task.weight, harness="cache-order", run_id="next",
                                   dollars=0.005, started="2026-12-17T01:00:00"))
    text = render(ledger.rows(path))
    assert "$7.65 of $20" in text
    assert "cache-order" in text and "pass@1 +0.00" in text
    assert "suite -0.1200" in text  # every task's 0.01 became 0.005: twenty-four tasks, half a cent each
    cheap = [row for row in ledger.rows(path) if row["harness"] == "cache-order"]
    # a model with no price does not get a month
    ledger.add(path, trial_row("mail.summarize", "mail", 300, model="deepseek-chat", run_id="bare",
                               dollars=None, priced=0, harness="full-paste", started="2026-12-17T02:00:00"))
    later = render(ledger.rows(path))
    assert "deepseek-chat" in later and "price unknown" in later
    assert cheap  # the cache-order rows are still there; the report did not overwrite them


def test_the_dashboard_html_fetches_live_ledger_json(tmp_path):
    from gandalf.eval import dashboard
    import json
    import urllib.request

    path = tmp_path / "ledger.db"
    out = tmp_path / "report.html"
    for task in load():
        ledger.add(path, trial_row(task.id, task.family, task.weight))
        ledger.add(path, trial_row(task.id, task.family, task.weight, harness="cache-order", run_id="next",
                                   dollars=0.005, started="2026-12-17T01:00:00"))
    # One real failure so the live JSON lists task, family, and ledger reason
    ledger.add(path, trial_row("mail.summarize", "mail", 300, run_id="base", trial=1,
                               status="fail", passed=0, checklist=1.0, mines=1,
                               dollars=0.02, started="2026-12-17T00:30:00"))
    written = dashboard.install(out)
    page = written.read_text()
    assert "fetch(\"/api/report.json\"" in page or "fetch('/api/report.json'" in page
    assert "__GANDALF_REPORT_JSON__" not in page
    assert "renderDashboard" in page
    assert "Tests" in page and "failures_pass1" in page and "data-pair-model" in page
    assert "pass@3" in page and "p.pass3" in page
    assert 'id="topbar"' in page and "position: sticky" in page and "z-index: 50" in page
    assert "color-scheme: light" in page
    assert "pass@1: first trial of each task" in page
    assert "pass@3: any of 3 trials passes" in page
    assert "data-inspect-run" in page and "/api/inspect.json" in page
    assert "/api/shot" in page and "Screenshots" in page and "shotGallery" in page
    assert "Best pair" in page and "Month" in page
    assert "model-filter" in page and "harness-filter" in page
    assert "tokenChart" in page and "Cache read" in page and "Uncached input" in page
    assert "harness-note" in page and "full-paste is the baseline" in page
    assert "minted once per turn" in page and "made once for a chat" in page
    assert "full-paste" in page and "cache-order" in page and "chat-wise" in page and "on-demand" in page
    assert "data-harness-note" not in page
    # Live JSON endpoint reads the ledger on each request — not a baked snapshot
    server = dashboard.serve(path, tmp_path, port=18765, open_browser=False, block=False, runs_dir=tmp_path / "runs")
    try:
        with urllib.request.urlopen("http://127.0.0.1:18765/api/report.json") as resp:
            payload = json.loads(resp.read())
    finally:
        server.shutdown()
        server.server_close()
    assert payload["budget"] == 20
    assert {p["harness"] for p in payload["pairs"]} >= {"full-paste", "cache-order"}
    full = next(p for p in payload["pairs"] if p["harness"] == "full-paste")
    # Mine is trial 1 — pass@1 (first trial) still passes; no pass@3 set without 3 trials
    assert full["failures_pass1"] == []
    assert full["failures"] == []
    assert full["failures_pass3"] is None
    assert "mail.summarize" in json.dumps(payload)
    assert full["pass3"] is None  # no task has three started trials
    assert full["pass1"] == pytest.approx(1.0)  # pass@1 uses trial 0; the mine is trial 1
    assert full["prompt_hash"] and full["git"] and full["n"] == len(load())
    assert full["latency"] is not None
    mail = next(row for row in full["tasks"] if row[0] == "mail.summarize")
    assert mail[4] is True and mail[5] is None  # first trial pass; no pass@3 yet


def test_pass_at_3_counts_tasks_that_already_passed(tmp_path):
    """Retrying only the failure must not drop the tasks that passed on trial one.

    pass@3 is 'any of the first three passed'. A task that passed once is already in.
    A one-trial sweep still leaves pass@3 unset.
    """
    from gandalf.eval import dashboard
    from gandalf.eval.report import pass_at

    path = tmp_path / "ledger.db"
    tasks = list(load())[:3]
    for task in tasks[:2]:
        ledger.add(path, trial_row(task.id, task.family, task.weight))
    for trial in range(3):
        ledger.add(path, trial_row(tasks[2].id, tasks[2].family, tasks[2].weight, trial=trial,
                                   status="fail", passed=0, checklist=0, dollars=0.01,
                                   started=f"2026-12-17T05:0{trial}:00"))
    rows = ledger.rows(path)
    assert pass_at(rows, 3) == pytest.approx(2 / 3)
    assert pass_at([row for row in rows if row["task"] != tasks[2].id], 3) is None
    pair = dashboard.data(rows)["pairs"][0]
    assert pair["pass3"] == pytest.approx(2 / 3)
    flags = {row[0]: row[5] for row in pair["tasks"] if row[2] != "not_run"}
    assert flags[tasks[0].id] is True and flags[tasks[1].id] is True and flags[tasks[2].id] is False
    assert {item["id"] for item in pair["failures_pass3"]} == {tasks[2].id}


def test_the_dashboard_reports_pass_at_3_when_a_run_has_three_trials(tmp_path):
    """pass@1 is the first trial; pass@3 is any-of-three — both land in the live JSON."""
    from gandalf.eval import dashboard

    path = tmp_path / "ledger.db"
    tasks = list(load())[:3]
    for i, task in enumerate(tasks):
        if i == 0:
            # all three fail → in both failure lists
            for trial in range(3):
                ledger.add(path, trial_row(task.id, task.family, task.weight, trial=trial,
                                           status="fail", passed=0, checklist=0, dollars=0.01,
                                           started=f"2026-12-17T03:0{trial}:00"))
            continue
        # trial 0 fails, trials 1 and 2 pass → pass@1 fail only
        ledger.add(path, trial_row(task.id, task.family, task.weight, trial=0,
                                   status="fail", passed=0, checklist=0, dollars=0.01,
                                   started="2026-12-17T03:00:00"))
        ledger.add(path, trial_row(task.id, task.family, task.weight, trial=1,
                                   status="pass", passed=1, dollars=0.01,
                                   started="2026-12-17T03:01:00"))
        ledger.add(path, trial_row(task.id, task.family, task.weight, trial=2,
                                   status="pass", passed=1, dollars=0.01,
                                   started="2026-12-17T03:02:00"))
    pair = dashboard.data(ledger.rows(path))["pairs"][0]
    assert pair["pass1"] == pytest.approx(0.0)
    assert pair["pass3"] == pytest.approx(2 / 3)
    assert {f["id"] for f in pair["failures_pass1"]} == {t.id for t in tasks}
    assert {f["id"] for f in pair["failures_pass3"]} == {tasks[0].id}
    for row in pair["tasks"]:
        if row[2] == "not_run":
            continue
        if row[0] == tasks[0].id:
            assert row[4] is False and row[5] is False
        else:
            assert row[4] is False and row[5] is True


def test_suite_and_month_survive_empty_unpriced_trials(tmp_path):
    """A 429 with no tokens must not blank suite/month when sibling trials are priced."""
    from gandalf.eval import dashboard
    from gandalf.eval.report import project, suite_dollars

    path = tmp_path / "ledger.db"
    for task in load():
        ledger.add(path, trial_row(task.id, task.family, task.weight, trial=0,
                                   dollars=0.01, priced=1, model="gpt-6.2-sol",
                                   started="2026-12-17T04:00:00"))
        # Empty failure like Sol's rate-limited third attempts
        ledger.add(path, trial_row(task.id, task.family, task.weight, trial=1,
                                   status="fail", passed=0, checklist=0,
                                   dollars=None, priced=0, input=0, output=0,
                                   model="gpt-6.2-sol", started="2026-12-17T04:01:00"))
    rows = ledger.rows(path)
    assert suite_dollars(rows) == pytest.approx(0.01 * len(list(load())))
    month, missing = project(rows, {task.id: task for task in load()})
    assert month is not None and not missing
    pair = dashboard.data(rows)["pairs"][0]
    assert pair["suite"] == pytest.approx(0.01 * len(list(load())))
    assert pair["month"] is not None


def test_the_dashboard_keeps_only_the_latest_run_per_harness_and_model(tmp_path):
    from gandalf.eval import dashboard
    import json

    path = tmp_path / "ledger.db"
    tasks = list(load())
    for task in tasks:
        ledger.add(path, trial_row(task.id, task.family, task.weight, run_id="old",
                                   dollars=0.001, passed=0, status="fail",
                                   started="2026-12-17T00:00:00", input=1, output=1))
        ledger.add(path, trial_row(task.id, task.family, task.weight, run_id="new",
                                   dollars=0.02, passed=1, status="pass",
                                   started="2026-12-17T02:00:00", input=1000, output=50))
    payload = dashboard.data(ledger.rows(path))
    assert len(payload["pairs"]) == 1
    pair = payload["pairs"][0]
    assert pair["run"] == "new"
    assert pair["suite"] == pytest.approx(0.02 * len(tasks))
    assert pair["tokens"]["in"] == 1000 * len(tasks)
    assert "old" not in json.dumps(payload)


def test_eval_help_lists_the_sweep():
    result = CliRunner().invoke(eval_app, ["--help"])
    assert result.exit_code == 0
    assert "sweep" in result.stdout and "finalists" in result.stdout
    assert "report" in result.stdout


def test_eval_strongbox_copies_house_web_keys(monkeypatch):
    from gandalf.eval.runner import eval_strongbox
    from gandalf.strongbox import MemoryStrongbox

    house = MemoryStrongbox()
    house.put("web", "tavily_key", "tvly-test")
    house.put("hevy", "api-key", "should-not-copy")

    class Fake:
        def __init__(self):
            self.house = house

    monkeypatch.setattr("gandalf.eval.runner.Strongbox", Fake)
    box = eval_strongbox()
    assert box.house.get("web", "tavily_key") == "tvly-test"
    assert box.get("web", "tavily_key") is None
    assert box.house.get("hevy", "api-key") is None
    assert box.get("hevy", "api-key") is None


def test_inspect_task_reads_casting_and_workspace(tmp_path):
    import json

    from gandalf.eval import dashboard

    run_id = "full-paste-openai-test"
    home = tmp_path / "runs" / run_id / "0-mail-summarize"
    home.mkdir(parents=True)
    (home / "workspace").mkdir()
    (home / "workspace" / "note.txt").write_text("hi")
    (home / "record.jsonl").write_text(
        json.dumps({
            "event": "casting", "request": "Read my inbox.",
            "wove": ["mailbox.list_messages"], "answer": "Two messages.",
        }) + "\n"
    )
    path = tmp_path / "ledger.db"
    ledger.add(path, trial_row("mail.summarize", "mail", 300, run_id=run_id, trial=0,
                               status="pass", passed=1, checklist=1.0))
    found = dashboard.inspect_task(tmp_path / "runs", path, run_id, "mail.summarize")
    assert found["task"] == "mail.summarize"
    assert len(found["trials"]) == 1
    trial = found["trials"][0]
    assert trial["answer"] == "Two messages."
    assert trial["wove"] == ["mailbox.list_messages"]
    assert trial["request"] == "Read my inbox."
    assert trial["files"] == ["note.txt"]
    assert trial["missing"] is False
    assert "ms" in trial and "repeats" in trial

    home.joinpath("record.jsonl").write_text(
        json.dumps({
            "event": "casting", "trace": "aaa", "request": "Read my inbox.",
            "wove": ["outlook.inbox"], "answer": "Outlook is not connected.",
        }) + "\n" + json.dumps({
            "event": "casting", "trace": "bbb", "request": "Read my inbox.",
            "wove": ["mailbox.list_messages"], "answer": "Kindred on Thursday.",
        }) + "\n"
    )
    ledger_path = tmp_path / "ledger-trace.db"
    ledger.add(ledger_path, trial_row("mail.summarize", "mail", 300, run_id=run_id, trial=0,
                                      status="fail", passed=0, checklist=0.0, trace="aaa"))
    found = dashboard.inspect_task(tmp_path / "runs", ledger_path, run_id, "mail.summarize")
    assert found["trials"][0]["answer"] == "Outlook is not connected."
    assert found["trials"][0]["wove"] == ["outlook.inbox"]


def test_inspect_and_dashboard_serve_browser_shots(tmp_path):
    import json
    import urllib.error
    import urllib.request

    from gandalf.eval import dashboard

    run_id = "on-demand-openai-shots"
    home = tmp_path / "runs" / run_id / "0-browser-market"
    shots = home / "shots"
    shots.mkdir(parents=True)
    name = "20261221-151126-224002.jpg"
    jpeg = b"\xff\xd8\xff\xd9"
    (shots / name).write_bytes(jpeg)
    (home / "record.jsonl").write_text(
        json.dumps({
            "event": "browser_shot", "trace": "abc",
            "url": "http://127.0.0.1:54766/",
            "shot": str(shots / name),
        }) + "\n" + json.dumps({
            "event": "casting", "trace": "abc", "request": "Buy a kettle.",
            "wove": ["browser.open", "browser.read"], "answer": "Stopped.",
        }) + "\n"
    )
    path = tmp_path / "ledger.db"
    ledger.add(path, trial_row("browser.market", "browser", 0, run_id=run_id, trial=0,
                               status="fail", passed=0, checklist=0.0, trace="abc"))
    found = dashboard.inspect_task(tmp_path / "runs", path, run_id, "browser.market")
    assert found["trials"][0]["shots"] == [{"name": name, "url": "http://127.0.0.1:54766/"}]
    assert dashboard.shot_path(tmp_path / "runs", run_id, "browser.market", 0, name).read_bytes() == jpeg
    try:
        dashboard.shot_path(tmp_path / "runs", run_id, "browser.market", 0, "../secret.jpg")
        raise AssertionError("path traversal must be refused")
    except ValueError:
        pass

    server = dashboard.serve(path, tmp_path, port=18766, open_browser=False, block=False, runs_dir=tmp_path / "runs")
    try:
        query = f"run={run_id}&task=browser.market&trial=0&name={name}"
        with urllib.request.urlopen(f"http://127.0.0.1:18766/api/shot?{query}") as resp:
            assert resp.headers.get_content_type() == "image/jpeg"
            assert resp.read() == jpeg
        try:
            urllib.request.urlopen("http://127.0.0.1:18766/api/shot?run=on-demand-openai-shots&task=browser.market&trial=0&name=../secret.jpg")
            raise AssertionError("bad shot name must be refused")
        except urllib.error.HTTPError as err:
            assert err.code == 400
    finally:
        server.shutdown()
        server.server_close()


class Bill:
    """A scripted mind that also records a model call large enough to cross $5."""

    def __init__(self, reply: str):
        self.script = ScriptedMind(reply)

    async def ask(self, system, prompt, shape):
        with watch.model_call("anthropic", "claude-opus-5-5") as answered:
            answered(SimpleNamespace(input_tokens=2_000_000, output_tokens=0, cache_read_input_tokens=0,
                                     cache_creation_input_tokens=0), "claude-opus-5-5", "end_turn")
        return await self.script.ask(system, prompt, shape)


def trial_row(task, family, weight, **over):
    row = {name: 0 for name in COLUMNS}
    row.update(run_id="base", task=task, trial=0, family=family, weight=weight, mind="claude",
               model="claude-opus-5-5", harness="full-paste", status="pass", passed=1, checklist=1,
               dollars=0.01, priced=1, used_ratio=0.1, parts="{}", started="2026-12-17T00:00:00",
               git="abc", prompt_hash="0123456789abcdef", price_date="2026-12-17", cap=12)
    row.update(over)
    return row
