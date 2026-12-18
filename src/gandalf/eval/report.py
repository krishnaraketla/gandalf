"""The harness-by-model report. The month is the printed mix. The suite dollars are what the run spent.

A model with no verified price keeps its pass rate and its tokens. The month line says the price
is unknown. A comparison uses only the tasks both runs actually started."""

from collections import defaultdict

from .suite import load

BUDGET = 20  # the production month, not the $5 sweep ceiling


def render(rows: list[dict]) -> str:
    """Every run in the ledger, then each later harness beside full-paste for the same model."""
    if not rows:
        return "No eval runs yet.\n"
    tasks = {task.id: task for task in load()}
    lines = ["Gandalf eval", "", mix_line(tasks), ""]
    runs = group(rows)
    for key in runs:
        lines.append(run_block(key, runs[key], tasks))
        lines.append("")
    lines.append(comparisons(runs, tasks))
    return "\n".join(lines).rstrip() + "\n"


def mix_line(tasks: dict) -> str:
    parts = [f"{task.id} × {task.weight}" for task in tasks.values() if task.weight]
    return "Month mix (an assumption, not a measurement): " + ", ".join(parts) + f". Compared with ${BUDGET}."


def group(rows: list[dict]) -> dict[tuple, list[dict]]:
    """Latest rows win when the same run id was read twice. Order is the order runs were started."""
    found: dict[tuple, list[dict]] = {}
    for row in rows:
        found.setdefault((row["run_id"], row["harness"], row["model"]), []).append(row)
    return found


def run_block(key: tuple, rows: list[dict], tasks: dict) -> str:
    run_id, harness, model = key
    rows = finalize_costs(rows)
    started = [row for row in rows if row["status"] != "not_run"]
    passed = [row for row in started if row["passed"]]
    rate = pass_at(started, 1)
    if rate is None:
        rate = 0.0
    dollars = suite_dollars(started)
    month, missing = project(rows, tasks)
    tokens = sum(row["input"] or 0 for row in started)
    reads = sum(row["cache_read"] or 0 for row in started)
    outs = sum(row["output"] or 0 for row in started)
    mines = sum(row["mines"] or 0 for row in started)
    unknown = sum(row["unknown"] or 0 for row in started)
    repeats = sum(row["repeats"] or 0 for row in started)
    priced = dollars is not None and all(row.get("priced") for row in started if not row.get("empty_cost"))
    head = f"{harness}  {model}  {run_id}"
    body = [
        f"  {len(started)} started, {len(rows) - len(started)} not run, {len(passed)} passed",
        f"  pass@1 {rate:.2f} on first trial of each started task",
        f"  suite {money(dollars) if priced else 'price unknown'}",
        f"  month {month_line(month, missing, priced)}",
        f"  tokens in {tokens} (cache read {reads}) out {outs}",
        f"  mines {mines}  unknown runes {unknown}  repeated casts {repeats}",
    ]
    for k in (3,):
        at = pass_at(started, k)
        if at is not None:
            body.append(f"  pass@{k} {at:.2f} (any of the first {k} trials; a task that already passed counts)")
        every = pass_all(started, k)
        if every is not None:
            body.append(f"  pass^{k} {every:.2f} on tasks with {k} started trials (every trial passes)")
    width = max(len(row["task"]) for row in rows)
    table = [f"  {'task':<{width}}  status   dollars  checklist  context"]
    for row in sorted(rows, key=lambda item: (tasks[item["task"]].order if item["task"] in tasks else 0, item["trial"])):
        context = f"{row['used_ratio'] * 100:.0f}%" if row["used_ratio"] is not None else ""
        spent = "" if row["dollars"] is None else f"{row['dollars']:.4f}"
        checklist = "" if row["checklist"] is None else f"{row['checklist']:.2f}"
        table.append(f"  {row['task']:<{width}}  {row['status']:<7}  {spent:>7}  {checklist:>9}  {context}")
    return "\n".join([head, *body, *table])


def comparisons(runs: dict, tasks: dict) -> str:
    """Each harness beside the latest full-paste run of the same model."""
    latest: dict[tuple, tuple] = {}
    for key, rows in runs.items():
        pair = (key[1], key[2])  # harness, model
        if pair not in latest or rows[0]["started"] >= runs[latest[pair]][0]["started"]:
            latest[pair] = key
    lines = ["Comparisons against full-paste, on tasks both runs started"]
    any_change = False
    for (harness, model), key in latest.items():
        if harness == "full-paste" or ("full-paste", model) not in latest:
            continue
        any_change = True
        lines.append(delta(model, runs[latest[("full-paste", model)]], runs[key], tasks))
    if not any_change:
        lines.append("  none yet. A later harness shows up here beside the same model's full-paste run.")
    return "\n".join(lines)


def delta(model: str, base: list[dict], new: list[dict], tasks: dict) -> str:
    shared = started_ids(base) & started_ids(new)
    if not shared:
        return f"  {model}: no task was started in both runs"
    before, after = rate(base, shared), rate(new, shared)
    base_dollars, new_dollars = mean_sum(base, shared), mean_sum(new, shared)
    money_line = "price unknown"
    if base_dollars is not None and new_dollars is not None:
        money_line = f"suite {new_dollars - base_dollars:+.4f}"
    month_bit = month_delta(base, new, tasks, shared)
    return (f"  {model}  {new[0]['harness']}: pass@1 {after - before:+.2f}  {money_line}  {month_bit}"
            f"  ({len(shared)} tasks)")


def finalize_costs(rows: list[dict]) -> list[dict]:
    """Fill missing dollars when we can. Tokened calls use the price table; empty failures (no
    tokens, e.g. a 429 before any reply) count as $0 spent and are marked empty_cost so the
    month mean ignores them. Unknown models stay unpriced."""
    from ..watch.prices import PRICES, cost as price_of

    filled = []
    for row in rows:
        row = dict(row)
        if row.get("status") == "not_run" or row.get("dollars") is not None:
            filled.append(row)
            continue
        model = row.get("model") or ""
        known = any(model.startswith(name) for name in PRICES)
        tokens = {key: int(row.get(key) or 0) for key in
                  ("input", "output", "cache_read", "cache_write", "reasoning")}
        if any(tokens.values()):
            dollars = price_of(model, tokens)
            if dollars is not None:
                row["dollars"] = dollars
                row["priced"] = 1
        elif known:
            row["dollars"] = 0.0
            row["priced"] = 1
            row["empty_cost"] = True
        filled.append(row)
    return filled


def project(rows: list[dict], tasks: dict) -> tuple[float | None, list[str]]:
    """The month, or None when a weighted task did not run or has no price."""
    by = by_task(finalize_costs(rows))
    total, missing = 0.0, []
    for task in tasks.values():
        if not task.weight:
            continue
        ran = [row for row in by.get(task.id, []) if row["status"] != "not_run"]
        # Average billable trials only — empty rate-limit failures must not zero the month.
        usable = [row for row in ran if row["dollars"] is not None and not row.get("empty_cost")]
        if not usable:
            missing.append(task.id)
            continue
        total += task.weight * sum(row["dollars"] for row in usable) / len(usable)
    return (None, missing) if missing else (total, [])


def month_line(month: float | None, missing: list[str], priced: bool) -> str:
    if not priced or month is None:
        why = ", ".join(missing) if missing else "no verified price"
        return f"not estimated ({why})"
    return f"${month:.2f} of ${BUDGET}"


def month_delta(base, new, tasks, shared) -> str:
    kept = {task_id: task for task_id, task in tasks.items() if task_id in shared}
    before, missing_b = project(base, kept)
    after, missing_a = project(new, kept)
    if before is None or after is None:
        return "month not compared (" + ", ".join(missing_b + missing_a) + ")"
    return f"month {signed(after - before)}"


def pass_at(rows: list[dict], k: int) -> float | None:
    """Share of tasks where at least one of the first k trials passed.

    None when the run never reached k trials, so a one-trial sweep does not invent pass@k.
    Once it has, a task that already passed is settled: another trial cannot take that away.
    A task that failed and was not run k times is still open, so it stays out of the rate.
    """
    settled: list[bool] = []
    saw_k = False
    for trials in by_task(rows).values():
        ordered = sorted(trials, key=lambda row: row["trial"])
        if len(ordered) >= k:
            saw_k = True
        window = ordered[:k]
        if any(row["passed"] for row in window) or len(ordered) >= k:
            settled.append(any(row["passed"] for row in window))
    if not saw_k or not settled:
        return None
    return sum(settled) / len(settled)


def pass_all(rows: list[dict], k: int) -> float | None:
    """The share of tasks whose every one of k trials passed. None when no task has k trials."""
    ready = [ordered[:k] for trials in by_task(rows).values()
             if len(ordered := sorted(trials, key=lambda row: row["trial"])) >= k]
    if not ready:
        return None
    return sum(all(trial["passed"] for trial in trials) for trials in ready) / len(ready)


def by_task(rows: list[dict]) -> dict[str, list[dict]]:
    found = defaultdict(list)
    for row in rows:
        if row["status"] != "not_run":
            found[row["task"]].append(row)
    return found


def started_ids(rows: list[dict]) -> set[str]:
    return {row["task"] for row in rows if row["status"] != "not_run"}


def rate(rows: list[dict], tasks: set[str]) -> float:
    chosen = [row for row in rows if row["task"] in tasks and row["status"] != "not_run"]
    return sum(bool(row["passed"]) for row in chosen) / len(chosen)


def mean_sum(rows: list[dict], tasks: set[str]) -> float | None:
    """Sum of each task's mean dollars. None when any of those tasks has no price."""
    rows = finalize_costs(rows)
    total = 0.0
    for task in tasks:
        ran = [row for row in rows if row["task"] == task and row["status"] != "not_run"]
        usable = [row for row in ran if row["dollars"] is not None and not row.get("empty_cost")]
        if not usable:
            return None
        total += sum(row["dollars"] for row in usable) / len(usable)
    return total


def suite_dollars(rows: list[dict]) -> float | None:
    """Total recorded spend. Imputes prices from tokens when missing; empty failures count as $0.
    None only when a started trial still has no price (unknown model)."""
    rows = finalize_costs(rows)
    started = [row for row in rows if row.get("status") != "not_run"]
    if any(row["dollars"] is None for row in started):
        return None
    return sum(row["dollars"] or 0 for row in started)


def money(dollars: float | None) -> str:
    return "price unknown" if dollars is None else f"${dollars:.4f}"


def signed(number: float) -> str:
    return f"{number:+.4f}" if abs(number) < 10 else f"{number:+.2f}"
