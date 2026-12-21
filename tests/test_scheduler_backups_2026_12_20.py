"""Scheduler backups (hub H-OPS-188; Research H-RES-111 and H-RES-113).

On 2026-12-18 a GitHub network failure at checkout broke the self-chain after
the 15:00 ET tick. The `*/30` backup ran 111+ minutes late, so the 15:30 slot
ran for no arm, and the day's EOD rows exist only because the hub authorized a
manual dispatch: the `0 22` cron has fired 3 to 13 hours late since 12-07.
H-RES-111's requirement: a single network failure at checkout must not cost a
slot.

Three changes in .github/workflows/intraday.yml, pinned here:

  1. Checkout retry in `run`, `gate` and `chain`: four attempts, each after the
     previous failed, the last one failing the job loud. `run`'s waits stay
     inside the slot guard's 10-minute start window.
  2. An external per-slot trigger, repository_dispatch `slot-kick`, from
     cron-job.org. It relies on the boundary ledger and the slot guard to
     dedupe: a kick in a slot already taken is a no-op.
  3. External EOD dispatches, repository_dispatch `eod-kick`, resolved to
     mode end-of-day; the chain and the probe never run on one. A second EOD
     pass is a no-op: _eod_skip_reason stops it before any book loads.

The pipeline cases run the real run_pipeline against the real NYSE calendar,
every path sandboxed, with the same harness as tests/test_calendar_fail_closed.py.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import src.pipeline as pipeline  # noqa: E402
from src.logging import boundary_ledger, decision_log, tick_admission, tick_spacing  # noqa: E402

WORKFLOW = ROOT / ".github" / "workflows" / "intraday.yml"
ET = ZoneInfo("America/New_York")
BOOKS = ("claude", "claude_opus", "gpt", "gemini", "grok", "deepseek")
DAY = "2026-12-01"                                   # a normal full session (EST)
SLOT_1100 = datetime(2026, 12, 1, 11, 1, 30, tzinfo=ET)


# ===================================================================== workflow

@pytest.fixture(scope="module")
def wf() -> str:
    return WORKFLOW.read_text(encoding="utf-8")


def _job_block(text: str, name: str) -> str:
    """One top-level job's text, sliced on indentation (PyYAML is not in the lock)."""
    lines = text.splitlines()
    start = next(i for i, ln in enumerate(lines) if ln == f"  {name}:")
    end = next((j for j in range(start + 1, len(lines))
                if re.match(r"^  [A-Za-z_][\w-]*:", lines[j])), len(lines))
    return "\n".join(lines[start:end])


def _steps(job: str) -> list[str]:
    """The job's steps, each as its own text block (a step starts at `      - `)."""
    out: list[str] = []
    for ln in job.splitlines():
        if ln.startswith("      - "):
            out.append(ln)
        elif out and (ln.startswith("        ") or not ln.strip()):
            out[-1] += "\n" + ln
    return out


def _checkout_ladder(job: str) -> tuple[list[str], list[int]]:
    """The job's checkout attempts and the waits between them, in order."""
    steps = _steps(job)
    first = next(i for i, s in enumerate(steps) if "actions/checkout@" in s)
    ladder = steps[first:first + 7]                  # 4 attempts, 3 waits, interleaved
    attempts = [s for s in ladder if "actions/checkout@" in s]
    waits = [int(m.group(1)) for s in ladder for m in [re.search(r"run: sleep (\d+)", s)] if m]
    return attempts, waits


def test_repository_dispatch_takes_the_slot_and_eod_kicks(wf):
    assert re.search(r"^  repository_dispatch:\n    types: \[market-open-kick, slot-kick, eod-kick\]$",
                     wf, re.M)


@pytest.mark.parametrize("job,max_total_wait", [("run", 180), ("gate", 180), ("chain", 600)])
def test_checkout_is_retried_four_times_then_fails_loud(wf, job, max_total_wait):
    attempts, waits = _checkout_ladder(_job_block(wf, job))
    assert len(attempts) == 4 and len(waits) == 3
    for k, step in enumerate(attempts, 1):
        assert f"id: checkout{k}" in step
        if k > 1:                                    # only after the previous one failed
            assert f"if: steps.checkout{k - 1}.outcome == 'failure'" in step
        # attempts 1-3 may fail without failing the job; the 4th fails it loud
        assert ("continue-on-error: true" in step) == (k < 4)
    assert waits == sorted(waits) and sum(waits) <= max_total_wait


def test_run_retries_fit_inside_the_slot_start_window(wf):
    """A retried `run` must still decide its own slot: the waits, plus four
    attempts of up to a minute each, stay under the 10-minute window."""
    _, waits = _checkout_ladder(_job_block(wf, "run"))
    window_s = tick_spacing.start_window_minutes({"tick_spacing": {"min_minutes": 20}}) * 60
    assert window_s == 600
    assert sum(waits) + 4 * 60 < window_s


def test_every_run_checkout_attempt_reads_the_branch_tip_with_full_history(wf):
    """test_intraday_checkout_freshness pins the first attempt; a retry that
    dropped `ref: main` would trade a stale book."""
    attempts, _ = _checkout_ladder(_job_block(wf, "run"))
    for step in attempts:
        assert re.search(r"^\s*ref:\s*main\s*$", step, re.M)
        assert re.search(r"^\s*fetch-depth:\s*0\s*$", step, re.M)


def test_eod_kick_type_is_bound_to_env_never_interpolated_into_script(wf):
    step = next(s for s in _steps(_job_block(wf, "run")) if "id: mode" in s)
    assert "DISPATCH_TYPE: ${{ github.event.action }}" in step
    script = step[step.index("run: |"):]
    assert "github.event.action" not in script
    assert '[ "$DISPATCH_TYPE" = "eod-kick" ]' in script


@pytest.mark.parametrize("job", ["chain", "probe-dispatch"])
def test_chain_and_probe_never_run_on_an_eod_kick(wf, job):
    cond = _job_block(wf, job).split("if: >-", 1)[1].split("steps:", 1)[0]
    assert "github.event.action != 'eod-kick'" in cond
    assert "github.event.inputs.mode != 'end-of-day'" in cond


def _bash() -> str | None:
    """A POSIX bash, not WSL's System32 launcher (which cannot read Windows paths)."""
    if sys.platform == "win32":
        for p in (r"C:\Program Files\Git\bin\bash.exe", r"C:\Program Files\Git\usr\bin\bash.exe"):
            if os.path.isfile(p):
                return p
        return None
    return shutil.which("bash")


@pytest.mark.parametrize("event_name,schedule,action,inputs_mode,expected", [
    ("schedule", "*/30 13-20 * * 1-5", "", "", "intraday"),
    ("schedule", "0 22 * * 1-5", "", "", "end-of-day"),
    ("repository_dispatch", "", "slot-kick", "", "intraday"),
    ("repository_dispatch", "", "market-open-kick", "", "intraday"),
    ("repository_dispatch", "", "eod-kick", "", "end-of-day"),
    ("workflow_dispatch", "", "", "end-of-day", "end-of-day"),
    ("workflow_dispatch", "", "", "intraday", "intraday"),
])
def test_resolve_run_mode_step_executed(wf, tmp_path, event_name, schedule, action,
                                        inputs_mode, expected):
    """Runs the workflow's own `Resolve run mode` script with the GitHub
    expressions substituted as GitHub would."""
    bash = _bash()
    if bash is None:
        pytest.skip("no POSIX bash on this machine")
    step = next(s for s in _steps(_job_block(wf, "run")) if "id: mode" in s)
    body = step[step.index("run: |") + len("run: |"):]
    script = "\n".join(ln[10:] if ln.startswith(" " * 10) else ln.strip()
                       for ln in body.splitlines())
    for expr, val in (("${{ github.event_name }}", event_name),
                      ("${{ github.event.schedule }}", schedule),
                      ("${{ github.event.inputs.mode }}", inputs_mode)):
        script = script.replace(expr, val)
    assert "${{" not in script
    out = tmp_path / "github_output"
    out.write_text("", encoding="utf-8")
    env = {**os.environ, "GITHUB_OUTPUT": out.as_posix(), "INPUT_FORCE": "",
           "DISPATCH_TYPE": action}
    subprocess.run([bash, "-c", script], env=env, check=True, capture_output=True)
    got = dict(ln.split("=", 1) for ln in out.read_text(encoding="utf-8").splitlines() if ln)
    assert got == {"mode": expected, "force": "false"}


# ===================================================================== pipeline

class Reached(Exception):
    """The run passed every guard and reached the data fetch or the model loop."""


@pytest.fixture
def tick(monkeypatch, tmp_path):
    """Run one real run_pipeline at `when`, every path sandboxed."""
    state, trades, data, perf = (tmp_path / d for d in ("state", "trades", "data", "perf"))
    for d in (state, trades, data, perf):
        d.mkdir()

    def run(when: datetime, mode: str = "intraday"):
        calls = {k: [] for k in ("alerts", "fetch", "model", "adapter", "executor")}

        class Frozen(datetime):
            @classmethod
            def now(cls, tz=None):
                return when if tz is None else when.astimezone(tz)

        settings = {
            "mode": "broker_paper", "phase": "test", "benchmark_ticker": "SPY",
            "models": {b: {"provider": "fake", "model": f"fake-{b}", "enabled": True}
                       for b in BOOKS},
            "tick_spacing": {"enabled": True, "min_minutes": 20},
        }
        sp = monkeypatch.setattr
        sp(boundary_ledger, "STATE_DIR", state)
        sp(tick_spacing, "TRADES_DIR", trades)
        sp(tick_spacing, "STATE_DIR", state)
        sp(tick_admission, "DATA_DIR", data)
        sp(decision_log, "PERFORMANCE_DIR", perf)
        sp(pipeline, "datetime", Frozen)
        sp(pipeline, "load_env", lambda: None)
        sp(pipeline, "ensure_dirs", lambda: None)
        sp(pipeline, "configure_logging", lambda: pipeline.logging.getLogger("t"))
        sp(pipeline, "load_settings", lambda: settings)
        sp(pipeline, "alert_preflight", lambda **k: None)

        def reached(key):
            def f(*a, **k):
                calls[key].append(1)
                raise Reached()
            return f
        sp(pipeline, "fetch_intraday_data", reached("fetch"))
        sp(pipeline, "fetch_universe_data", reached("fetch"))
        sp(pipeline, "universe_symbols", lambda: ["KO"])
        sp(pipeline, "run_one_model", reached("model"))
        sp(pipeline, "get_adapter", reached("adapter"))
        sp(pipeline, "Executor", reached("executor"))
        sp(pipeline, "send_heartbeat", lambda **k: None)
        sp(pipeline, "send_alert",
           lambda sev, title, *a, **k: calls["alerts"].append((sev, title)))
        try:
            rc = pipeline.run_pipeline(mode=mode)
        except Reached:
            rc = "PROCEEDED"
        return rc, calls
    run.dirs = {"state": state, "trades": trades, "perf": perf}
    return run


def _nothing_ran(calls) -> bool:
    return all(calls[k] == [] for k in ("fetch", "model", "adapter", "executor"))


def test_first_trigger_in_a_slot_proceeds(tick):
    """Control: the guards do not stop a slot nobody has taken."""
    rc, calls = tick(SLOT_1100)
    assert rc == "PROCEEDED"


def test_duplicate_trigger_after_the_slot_committed_is_a_noop(tick):
    """The chain's run took 11:00 and committed its boundary key; a slot-kick
    queued behind it runs in the same slot and does nothing."""
    # Into the sandbox ledger, the file the pipeline reads under the fixture.
    # Never the default path: that is the repository's committed ledger.
    ledger = tick.dirs["state"] / boundary_ledger.LEDGER_FILENAME
    assert boundary_ledger.mark_boundary_handled(DAY, "11:00", path=ledger)
    rc, calls = tick(SLOT_1100 + timedelta(minutes=4))
    assert rc == 0 and _nothing_ran(calls)
    assert calls["alerts"] == []


def test_duplicate_trigger_after_decisions_without_a_boundary_key_is_a_noop(tick):
    """The second line of dedupe: every arm already has a model-call record for
    11:00 (the key itself absent), so the slot guard skips the kick."""
    start = SLOT_1100
    for m in BOOKS:
        row = {"model_key": m,
               "timestamp": (start + timedelta(minutes=3)).astimezone(timezone.utc)
               .replace(tzinfo=None).isoformat(),
               "fetch_started_at": start.astimezone(timezone.utc).isoformat(),
               **tick_spacing.slot_fields(start)}
        with open(tick.dirs["trades"] / f"{m}_2026-12.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
    rc, calls = tick(start + timedelta(minutes=5))
    assert rc == 0 and _nothing_ran(calls)
    skips = (tick.dirs["state"] / tick_spacing.SKIP_LOG_FILENAME).read_text(encoding="utf-8")
    assert "spacing_guard_skip" in skips


def test_eod_kick_with_no_rows_yet_runs_the_pass(tick):
    """Control: the external EOD backup does run when the chain's EOD did not."""
    rc, calls = tick(datetime(2026, 12, 1, 16, 20, tzinfo=ET), mode="end-of-day")
    assert rc == "PROCEEDED"


@pytest.mark.parametrize("hh,mm", [(16, 20), (17, 30)])
def test_second_eod_dispatch_is_a_noop(tick, hh, mm):
    """The chain's EOD (or the first kick) wrote every book's row for the day; a
    later eod-kick skips before any book loads, any price fetch or any order."""
    for b in BOOKS:
        (tick.dirs["perf"] / f"{b}.jsonl").write_text(
            json.dumps({"date": DAY, "total_value": 2000.0}) + "\n", encoding="utf-8")
    rc, calls = tick(datetime(2026, 12, 1, hh, mm, tzinfo=ET), mode="end-of-day")
    assert rc == 0 and _nothing_ran(calls)


def test_eod_kick_before_the_close_does_nothing(tick):
    """An early or mistimed kick cannot book a closing row for an open session."""
    rc, calls = tick(datetime(2026, 12, 1, 15, 50, tzinfo=ET), mode="end-of-day")
    assert rc == 0 and _nothing_ran(calls)
