#!/usr/bin/env python3
"""Token ledger for Claude Code, Antigravity and Gemma.

    tools/usage.py report            tokens per passed task, pass rate, escalations, routing advice
    tools/usage.py drift             first-try rate and tokens per pass compared with earlier runs
    tools/usage.py reject <task>     the checks passed but review did not: count the last run as failed
    tools/usage.py void <task>       the check itself was wrong: do not judge the model on its failed runs
    tools/usage.py session <tool>    end-of-session hook, reads the hook's JSON from stdin

Only numbers, model names, task names and session ids are stored, in .usage/ (git-ignored).
Every number is measured by the tool itself. Nothing is estimated.
"""
import fcntl
import json
import os
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import repos

ROOT = Path(os.environ.get("COACH_ROOT", Path(__file__).resolve().parents[1]))
HOME = Path(os.environ.get("COACH_HOME", Path.home()))
LEDGER = repos.MAIN / ".usage" / "runs.jsonl"

ENOUGH_RUNS = 10  # fewer than this and the routing does not change
LOW_PASS_RATE = 0.5


# --- ledger -----------------------------------------------------------------

def load():
    return [json.loads(line) for line in LEDGER.read_text().splitlines()] if LEDGER.exists() else []


def save(records):
    """Add records, replacing older ones for the same session and model."""
    LEDGER.parent.mkdir(exist_ok=True)
    with open(LEDGER.with_suffix(".lock"), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        merged = {(r["id"], r["model"]): r for r in [*load(), *records]}
        fresh = LEDGER.with_suffix(".tmp")
        fresh.write_text("".join(json.dumps(r) + "\n" for r in merged.values()))
        fresh.replace(LEDGER)


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# --- transcripts ------------------------------------------------------------

def read_lines(path):
    with open(path, errors="ignore") as file:
        for line in file:
            try:
                yield json.loads(line)
            except ValueError:
                continue  # a line still being written


def add(totals, model, usage):
    for name, value in usage.items():
        totals[model][name] += value


def new_totals():
    return defaultdict(lambda: {"tokens_in": 0, "tokens_cached": 0, "tokens_out": 0})


def claude_call(usage):
    """Writing the cache is fresh work, reading it is not."""
    return {"tokens_in": usage.get("input_tokens", 0) + usage.get("cache_creation_input_tokens", 0),
            "tokens_cached": usage.get("cache_read_input_tokens", 0),
            "tokens_out": usage.get("output_tokens", 0)}


def agy_call(usage):
    return {"tokens_in": usage.get("input_tokens", 0),
            "tokens_cached": usage.get("cache_read_tokens", 0),
            "tokens_out": usage.get("output_tokens", 0)}


def claude_usage(path):
    """Tokens per model, subagents included, and the session's length in seconds."""
    calls, times = {}, []
    for file in [path, *path.with_suffix("").glob("subagents/*.jsonl")]:
        for line in read_lines(file):
            times.append(line.get("timestamp"))
            message = line.get("message")
            if isinstance(message, dict) and message.get("usage") and message.get("model") != "<synthetic>":
                calls[message["id"]] = (message["model"], claude_call(message["usage"]))  # the last line is the full one
    totals = new_totals()
    for model, usage in calls.values():
        add(totals, model, usage)
    return totals, span(times)


def agy_usage(path):
    totals, times = new_totals(), []
    for line in read_lines(path):
        times.append(line.get("created_at"))
        if "input_tokens" in line:
            add(totals, line.get("model") or "unknown", agy_call(line))
    return totals, span(times)


def span(times):
    known = sorted(datetime.fromisoformat(t) for t in times if t)
    return round((known[-1] - known[0]).total_seconds()) if known else 0


READERS = {"claude": claude_usage, "antigravity": agy_usage}


def claude_transcripts():
    return (HOME / ".claude/projects" / re.sub(r"[^A-Za-z0-9]", "-", str(repos.MAIN))).glob("*.jsonl")


def agy_transcript(session):
    return next(HOME.glob(f".gemini/antigravity*/brain/{session}/.system_generated/logs/transcript.jsonl"), None)


def session_records(tool, session, path):
    totals, seconds = READERS[tool](path)
    return [{"id": session, "at": now(), "kind": "interactive", "tool": tool, "model": model, "task": None,
             **tokens, "seconds": seconds, "sessions": 1, "passed": None} for model, tokens in totals.items()]


def record_session(tool, event):
    if os.environ.get("COACH_SCRIPTED") or os.environ.get("COPILOT_CLI"):
        return  # run_task.py logs its own runs, and Copilot in a terminal keeps no transcript we can read
    session = event.get("session_id") or event.get("conversationId")
    path = Path(event.get("transcript_path") or event.get("transcriptPath") or "")
    if session and path.is_file():
        save(session_records(tool, session, path))


def sync():
    """Refresh interactive sessions, in case one crashed before its hook ran."""
    records = load()
    scripted = {s for r in records for s in r.get("session_ids", [])}
    fresh = []
    for path in claude_transcripts():
        if path.stem not in scripted:
            fresh += session_records("claude", path.stem, path)
    for session in {r["id"] for r in records if r["kind"] == "interactive" and r["tool"] == "antigravity"}:
        if path := agy_transcript(session):
            fresh += session_records("antigravity", session, path)
    known = {(r["id"], r["model"]): r for r in records}
    changed = [r for r in fresh if any(r[k] != known.get((r["id"], r["model"]), {}).get(k) for k in ("tokens_in", "tokens_out"))]
    if changed:
        save(changed)


# --- report -----------------------------------------------------------------

def scripted_runs(records, tool=None):
    return [r for r in records if r["kind"] == "scripted" and tool in (None, r["tool"])]


def judged(runs):
    """Interrupted runs cost tokens but say nothing about the model."""
    return [r for r in runs if r["passed"] is not None]


def pass_rate(runs):
    return sum(r["passed"] for r in judged(runs)) / len(judged(runs)) if judged(runs) else 0


def fresh_tokens(runs):
    """What was really processed: cached tokens are listed apart because they cost far less."""
    return sum(r["tokens_in"] + r["tokens_out"] for r in runs)


def per_pass(runs, cached=False):
    """Tokens of judged runs, failed ones included, divided by the tasks that passed."""
    done = judged(runs)
    passed = sum(r["passed"] for r in done)
    if not passed:
        return None
    tokens = fresh_tokens(done) + (sum(r["tokens_cached"] for r in done) if cached else 0)
    return tokens / passed


def group(records, key=lambda r: (r["tool"], r["model"])):
    groups = defaultdict(list)
    for record in records:
        groups[key(record)].append(record)
    return sorted(groups.items())


def summary(runs):
    return (len(runs), f"{pass_rate(runs):.0%}" if judged(runs) else "not judged",
            f"{per_pass(runs):,.0f}" if per_pass(runs) else "no pass yet",
            f"{sum(r['seconds'] for r in runs) / len(runs):.0f}s")


def out_per_second(runs):
    seconds = sum(r["seconds"] for r in runs)
    return f"{sum(r['tokens_out'] for r in runs) / seconds:.1f}" if seconds else "0.0"


def total(runs, field):
    return f"{sum(r[field] for r in runs):,}"


def table(head, rows):
    lines = [" | ".join(head), " | ".join("---" for _ in head), *(" | ".join(map(str, row)) for row in rows)]
    return "\n".join(f"| {line} |" for line in lines)


def advice(records):
    """What the numbers say about where tasks should start. run_task.py follows the same rules."""
    lines = []
    for tool in ("gemma", "antigravity", "codex", "copilot", "claude"):
        runs = judged(scripted_runs(records, tool))[-20:]
        if len(runs) < ENOUGH_RUNS:
            lines.append(f"- {tool}: {len(runs)} of {ENOUGH_RUNS} runs needed before the routing adapts.")
        elif pass_rate(runs) < LOW_PASS_RATE:
            lines.append(f"- {tool}: passes {pass_rate(runs):.0%}. Write clearer tasks, or start one level higher.")
        else:
            lines.append(f"- {tool}: passes {pass_rate(runs):.0%}. Keep the routing.")
    return "\n".join(lines)


def report(records):
    scripted, interactive = scripted_runs(records), [r for r in records if r["kind"] == "interactive"]
    task_rows = []
    for (tool, model), runs in group(scripted):
        count, rate, cost, average = summary(runs)
        with_cached = per_pass(runs, cached=True)
        credits = [r["credits"] for r in runs if r.get("credits") is not None]
        task_rows.append((tool, model, count, rate, cost,
                          f"{with_cached:,.0f}" if with_cached is not None else "no pass yet",
                          total(runs, "tokens_in"), total(runs, "tokens_cached"),
                          total(runs, "tokens_out"), out_per_second(runs), average, total(runs, "sessions"),
                          sum(bool(r.get("escalated_to")) for r in runs),
                          f"{sum(credits):.2f}" if credits else "-"))
    role_rows = [(role, tool, *summary(runs))
                 for (role, tool), runs in group(scripted, lambda r: (r.get("role") or "none", r["tool"]))]
    session_rows = [(tool, model, len(runs), total(runs, "tokens_in"), total(runs, "tokens_cached"), total(runs, "tokens_out"))
                    for (tool, model), runs in group(interactive)]
    moves = [(r["at"][:10], r["task"], r["tool"], r["escalated_to"], r["stopped"]) for r in scripted if r.get("escalated_to")]
    return "\n\n".join([
        "## Tasks",
        table(["Tool", "Model", "Runs", "Pass rate", "Tokens per passed task", "With cached", "In", "Cached", "Out",
               "Out per second", "Average time", "Sessions", "Escalated", "Credits"], task_rows)
        if task_rows else "No scripted runs yet.",
        "Tokens per passed task counts in plus out of judged runs, failed ones included. "
        "Gemma's tool reports no cache, so compare tools by With cached. "
        "A low Out per second for Gemma means a busy computer, not a bad model.",
        "## Roles",
        table(["Role", "Tool", "Runs", "Pass rate", "Tokens per passed task", "Average time"], role_rows)
        if role_rows else "No scripted runs yet.",
        "## Interactive sessions",
        table(["Tool", "Model", "Sessions", "In", "Cached", "Out"], session_rows) if session_rows else "None logged yet.",
        "## Escalations",
        table(["Date", "Task", "From", "To", "Why"], moves) if moves else "None.",
        "## Routing",
        advice(records),
    ])


def first_try_rate(runs):
    return sum(bool(r["passed"]) and r.get("tries", r.get("sessions")) == 1 for r in runs) / len(runs)


def format_tokens(runs):
    if not runs:
        return "-"
    tokens = per_pass(runs, cached=True)
    return f"{tokens:,.0f}" if tokens is not None else "no pass yet"


def drift_state(recent, before):
    if len(recent) < ENOUGH_RUNS:
        return "too few runs", False
    rate = first_try_rate(recent)
    reasons = [f"first try {rate:.0%}"] if rate < 0.6 else []
    if len(before) >= ENOUGH_RUNS:
        recent_cost, before_cost = per_pass(recent, cached=True), per_pass(before, cached=True)
        if recent_cost is not None and before_cost and recent_cost > 2 * before_cost:
            reasons.append(f"tokens x{recent_cost / before_cost:.1f}")
    return (f"alarm: {', '.join(reasons)}", True) if reasons else ("ok", False)


def drift(records):
    all_scripted = sorted(scripted_runs(records), key=lambda r: r["at"])
    if not all_scripted:
        return "No scripted runs yet.", False
    rows, alarmed = [], False
    for tool in ("gemma", "antigravity", "codex", "copilot", "claude"):
        tool_runs = [r for r in all_scripted if r["tool"] == tool]
        if not tool_runs:
            continue
        done = judged(tool_runs)
        recent, before = done[-ENOUGH_RUNS:], done[:-ENOUGH_RUNS]
        state, is_alarm = drift_state(recent, before)
        alarmed = alarmed or is_alarm
        rows.append((tool, len(done),
                     f"{first_try_rate(recent):.0%}" if recent else "-",
                     f"{first_try_rate(before):.0%}" if before else "-",
                     format_tokens(recent), format_tokens(before), state))
    wrong_all = sum(r.get("stopped") == "check was wrong" for r in all_scripted)
    wrong_recent = sum(r.get("stopped") == "check was wrong" for r in all_scripted[-20:])
    head = ["Tool", "Runs judged", "First try, last 10", "First try before",
            "Tokens per pass, last 10", "Tokens per pass before", "State"]
    line = f"Wrong checks: {wrong_recent} in the last 20 scripted runs, {wrong_all} in all."
    return f"{table(head, rows)}\n\n{line}", alarmed


def reject(task):
    runs = [r for r in scripted_runs(load()) if r["task"] == task and r["passed"]]
    if not runs:
        sys.exit(f"No passed run of {task} in the ledger.")
    save([{**runs[-1], "passed": False, "stopped": "rejected in review"}])
    print(f"The last run of {task} now counts as failed.")


def void(task):
    runs = [r for r in scripted_runs(load()) if r["task"] == task and r["passed"] is False]
    if not runs:
        sys.exit(f"No failed run of {task} in the ledger.")
    save([{**r, "passed": None, "stopped": "check was wrong"} for r in runs])
    print(f"{len(runs)} failed run(s) of {task} are no longer judged. They count neither for nor against the tool.")


def main():
    command, *rest = sys.argv[1:] or ["report"]
    if command == "session":
        record_session(rest[0], json.load(sys.stdin))
        print("{}")
    elif command == "reject" and rest:
        reject(rest[0])
    elif command == "void" and rest:
        void(rest[0])
    elif command == "report":
        sync()
        print(report(load()))
    elif command == "drift":
        text, alarmed = drift(load())
        print(text)
        if alarmed:
            sys.exit(1)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
