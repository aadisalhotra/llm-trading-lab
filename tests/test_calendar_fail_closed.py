"""The market calendar fails CLOSED (hub H-OPS-43; design and conditions H-OPS-57).

Until 2026-12-01 the pipeline's market check failed OPEN when the calendar
package would not import (every weekday a 09:30-16:00 session, holidays
included) and crashed, unannounced, when the calendar raised. Now:

  (a) a tick whose calendar cannot be read is SKIPPED: no model call, no order,
      a TICK_SKIPPED admission record with skip_reason "calendar_unavailable",
      which the slot watcher and the EOD sweep read as a deliberate skip;
  (b) one CRITICAL "Market calendar unavailable" per ET day, under one dedup
      key shared by the pipeline and the chain gate; the gate keeps dispatching;
  (c) settlement's weekday fallback stays, flagged calendar_fallback: true with
      a WARN, and settlement places and cancels no orders;
  (d) the four cases below, through the real run_pipeline and the real
      calendar code: import fails, calendar raises, holiday, normal session.
"""
from __future__ import annotations

import ast
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import src.pipeline as pipeline  # noqa: E402
from src import cycle_watch, nyse_calendar  # noqa: E402
from src.alerts import alert_state  # noqa: E402
from src.data import market_data  # noqa: E402
from src.logging import boundary_ledger, tick_admission, tick_spacing  # noqa: E402
from src.portfolio import settlement  # noqa: E402

ET = ZoneInfo("America/New_York")
UTC = timezone.utc
BOOKS = ("claude", "claude_opus", "gpt", "gemini", "grok", "deepseek")
DEC01_1105 = datetime(2026, 12, 1, 11, 5, tzinfo=ET)       # a normal session
THANKSGIVING_1105 = datetime(2026, 11, 26, 11, 5, tzinfo=ET)  # NYSE holiday


class Reached(Exception):
    """The tick passed the market gate (and Gate A) and reached the data fetch."""


# ------------------------------------------------------------ calendar faults

def break_import(monkeypatch):
    """`import pandas_market_calendars` raises ImportError."""
    monkeypatch.setitem(sys.modules, "pandas_market_calendars", None)


def break_calendar(monkeypatch):
    """The package imports, but reading the NYSE calendar raises."""
    import pandas_market_calendars as mcal

    def boom(*a, **k):
        raise RuntimeError("induced calendar failure")
    monkeypatch.setattr(mcal, "get_calendar", boom)


# ------------------------------------------------------------ pipeline harness

@pytest.fixture
def tick(monkeypatch, tmp_path):
    """Run one real run_pipeline at `when`; every path sandboxed, the market
    check left REAL (only the calendar underneath it is broken per case)."""
    state, trades, data = (tmp_path / d for d in ("state", "trades", "data"))
    for d in (state, trades, data):
        d.mkdir()

    def run(when: datetime, mode: str = "intraday"):
        calls = {k: [] for k in ("alerts", "heartbeat", "fetch", "model", "adapter", "executor")}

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
        sp(pipeline, "datetime", Frozen)
        sp(pipeline, "load_env", lambda: None)
        sp(pipeline, "ensure_dirs", lambda: None)
        sp(pipeline, "configure_logging", lambda: pipeline.logging.getLogger("t"))
        sp(pipeline, "load_settings", lambda: settings)
        sp(pipeline, "alert_preflight", lambda **k: None)

        def fetch(**k):
            calls["fetch"].append(1)
            raise Reached()
        sp(pipeline, "fetch_intraday_data", fetch)
        sp(pipeline, "fetch_universe_data", fetch)
        sp(pipeline, "universe_symbols", lambda: ["KO"])
        sp(pipeline, "run_one_model", lambda *a, **k: calls["model"].append(a))
        sp(pipeline, "get_adapter", lambda *a: calls["adapter"].append(a))
        sp(pipeline, "Executor", lambda *a, **k: calls["executor"].append(1))
        sp(pipeline, "send_heartbeat", lambda **k: calls["heartbeat"].append(k.get("success")))
        sp(pipeline, "send_alert",
           lambda sev, title, *a, **k: calls["alerts"].append((sev, title, k.get("dedup_key"))))
        if mode == "end-of-day":
            # Past the gate an EOD pass loads books; stop it at the first step after.
            def eod_reached(*a, **k):
                calls["fetch"].append(1)
                raise Reached()
            sp(pipeline, "_eod_skip_reason", eod_reached)
        try:
            rc = pipeline.run_pipeline(mode=mode)
        except Reached:
            rc = "PROCEEDED"
        events = []
        for f in sorted(data.glob("admission/*.jsonl")):
            events += [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x]
        return rc, calls, events
    return run


def _assert_skipped(rc, calls, events, when, scope):
    assert rc == 0                                           # exits 0: the record commits
    assert calls["fetch"] == [] and calls["model"] == []     # no data, no model loop
    assert calls["adapter"] == [] and calls["executor"] == []  # no model call, no order path
    assert calls["alerts"] == [("CRITICAL", "Market calendar unavailable",
                                f"calendar_unavailable:{when.date().isoformat()}")]
    assert calls["heartbeat"] == []                          # one page, not a /fail per tick
    assert len(events) == 1
    ev = events[0]
    assert (ev["event"], ev["skip_reason"], ev["scope"]) == ("TICK_SKIPPED", "calendar_unavailable", scope)
    assert (ev["models_prompted"], ev["orders_submitted"]) == (0, 0)
    assert ev["books"] == sorted(BOOKS)
    return ev


# ---------------------------------------------------------- (d) the four cases

@pytest.mark.parametrize("mode,scope", [("intraday", "intraday"), ("end-of-day", "EOD")])
def test_d1_calendar_import_fails_no_trade_and_a_critical(tick, monkeypatch, mode, scope):
    break_import(monkeypatch)
    when = DEC01_1105 if mode == "intraday" else DEC01_1105.replace(hour=17, minute=5)
    ev = _assert_skipped(*tick(when, mode), when, scope)
    assert "pandas_market_calendars" in ev["detail"]      # ModuleNotFoundError (an ImportError)


@pytest.mark.parametrize("mode,scope", [("intraday", "intraday"), ("end-of-day", "EOD")])
def test_d2_calendar_raises_no_trade_and_a_critical(tick, monkeypatch, mode, scope):
    break_calendar(monkeypatch)
    when = DEC01_1105 if mode == "intraday" else DEC01_1105.replace(hour=17, minute=5)
    ev = _assert_skipped(*tick(when, mode), when, scope)
    assert "induced calendar failure" in ev["detail"]


def test_d3_calendar_works_holiday_is_closed(tick):
    rc, calls, events = tick(THANKSGIVING_1105)
    assert rc == 0
    assert calls["fetch"] == [] and calls["model"] == [] and calls["executor"] == []
    assert calls["alerts"] == [] and events == []            # closed, not a failure
    assert market_data.is_market_open_today(THANKSGIVING_1105) is False
    assert market_data.is_market_open_now(THANKSGIVING_1105) is False


def test_d4_calendar_works_normal_session_is_open(tick):
    rc, calls, events = tick(DEC01_1105)
    assert rc == "PROCEEDED"                                  # through the gate to the fetch
    assert calls["alerts"] == [] and events == []
    assert market_data.is_market_open_today(DEC01_1105) is True
    assert market_data.is_market_open_now(DEC01_1105) is True


def test_the_old_weekday_fallback_is_gone(monkeypatch):
    """Before 2026-12-01 a missing package made Thanksgiving a trading day."""
    break_import(monkeypatch)
    for fn in (market_data.is_market_open_today, market_data.is_market_open_now,
               market_data.session_bounds):
        with pytest.raises(nyse_calendar.CalendarUnavailable):
            fn(THANKSGIVING_1105)


def test_force_trade_never_reads_the_calendar():
    # --force-trade is a manual override that bypasses the market gate, as before;
    # the calendar is only consulted when it is not set.
    src = (ROOT / "src" / "pipeline.py").read_text(encoding="utf-8")
    assert "if not force_trade and not is_market_open_today(run_date):" in src
    assert "if not force_trade and not is_market_open_now(run_date):" in src


# ------------------------------------------------- (a) the monitors read a skip

SLOT = datetime(2026, 12, 1, 16, 0, tzinfo=UTC)               # 11:00 ET


def _skip_line(at: datetime, scope: str = "intraday") -> str:
    return json.dumps(tick_admission.build_skip_event(
        skip_reason="calendar_unavailable", now_utc=at, books=BOOKS,
        detail="ImportError: x", scope=scope))


def test_the_slot_watcher_does_not_page_a_deliberate_skip():
    import check_slot_cycle as watcher
    sent = []
    clock = {"t": SLOT + timedelta(seconds=40)}

    def sleep(s):
        clock["t"] += timedelta(seconds=s)
    code = watcher.watch(SLOT, list(BOOKS), lambda books, slot: {b: [] for b in books},
                         lambda *a: sent.append(a) or True,
                         now=lambda: clock["t"], sleep=sleep,
                         admission=lambda slot: [_skip_line(SLOT + timedelta(seconds=20))])
    assert code == 0 and sent == []


def test_the_slot_watcher_still_pages_a_real_miss():
    import check_slot_cycle as watcher
    sent = []
    clock = {"t": SLOT + timedelta(seconds=40)}

    def sleep(s):
        clock["t"] += timedelta(seconds=s)
    watcher.watch(SLOT, list(BOOKS), lambda books, slot: {b: [] for b in books},
                  lambda *a: sent.append(a) or True, now=lambda: clock["t"], sleep=sleep,
                  admission=lambda slot: [_skip_line(SLOT - timedelta(minutes=30))])  # other slot
    assert [s[0] for s in sent] == ["CRITICAL"]


def test_the_eod_sweep_records_a_skip_not_a_miss(tmp_path):
    adm = tmp_path / "admission"
    adm.mkdir()
    (adm / "2026-12.jsonl").write_text(_skip_line(SLOT + timedelta(seconds=20)) + "\n", encoding="utf-8")
    events = cycle_watch.day_events(tmp_path / "trades", list(BOOKS), SLOT.date(),
                                    datetime(2026, 12, 1, 16, 0).time(), detected_by="t",
                                    admission_dir=adm)
    at_slot = [e for e in events if e["slot_utc"] == "2026-12-01T16:00:00Z"]
    assert len(at_slot) == 1
    assert at_slot[0]["kind"] == "TICK_SKIPPED" and at_slot[0]["skip_reason"] == "calendar_unavailable"
    assert all(e["kind"] == cycle_watch.MISSED_CYCLE for e in events if e not in at_slot)


def test_an_eod_skip_never_explains_an_intraday_slot():
    assert cycle_watch.skip_in_slot([_skip_line(SLOT + timedelta(seconds=20), "EOD")], SLOT) is None


def test_skip_is_not_a_registered_withhold_class():
    assert "TICK_SKIPPED" not in tick_admission.REGISTERED_WITHHOLD_CLASSES
    assert not "TICK_SKIPPED".startswith(cycle_watch.WITHHELD_PREFIX)
    with pytest.raises(ValueError):
        tick_admission.build_skip_event(skip_reason="other", now_utc=SLOT, books=BOOKS)


# ------------------------------------------------- (b) one alert per ET day

def test_one_key_per_et_day_shared_by_pipeline_and_gate():
    import calendar_unavailable_alert as gate_alert
    late = datetime(2026, 12, 2, 4, 30, tzinfo=UTC)          # 23:30 ET on 12-01
    assert nyse_calendar.calendar_dedup_key(late) == "calendar_unavailable:2026-12-01"
    src = (ROOT / "src" / "pipeline.py").read_text(encoding="utf-8")
    assert "dedup_key=calendar_dedup_key(run_date)" in src
    assert "calendar_dedup_key(et_now)" in (ROOT / "scripts" / "calendar_unavailable_alert.py").read_text(encoding="utf-8")
    # The gate reads the pipeline's own state format.
    state = alert_state._default_state()
    alert_state.ensure_daily(state, "2026-12-01")["dedup_keys"].append("calendar_unavailable:2026-12-01")
    assert gate_alert.already_paged(state, "calendar_unavailable:2026-12-01", "2026-12-01")
    assert not gate_alert.already_paged(state, "calendar_unavailable:2026-12-02", "2026-12-02")
    assert gate_alert._default_daily("d") == alert_state._default_daily("d")


def test_the_pipeline_dedups_on_the_key(monkeypatch, tmp_path):
    """Second dispatch of the key on the same ET day is deduped (real dispatch)."""
    from src.alerts import events
    monkeypatch.setattr(alert_state, "STATE_FILE", tmp_path / "state.json")
    sent = []
    monkeypatch.setattr(events, "send_email", lambda subject, html, *a, **k: sent.append(subject) or True)
    monkeypatch.setattr(events, "ASYNC_SEND", False)
    key = nyse_calendar.calendar_dedup_key(DEC01_1105)
    args = ("calendar_unavailable", "CRITICAL", "Market calendar unavailable", "b", {})
    first = events.dispatch_event(*args, dedup_key=key, settings={"alerts": {"enabled": True}})
    second = events.dispatch_event(*args, dedup_key=key, settings={"alerts": {"enabled": True}})
    assert (first, second) == ("sent", "deduped") and len(sent) == 1


def test_the_gate_alert_sends_only_on_a_won_claim():
    import calendar_unavailable_alert as gate_alert
    now = DEC01_1105
    sent = []
    send = lambda t, b: sent.append(t) or True  # noqa: E731
    assert gate_alert.run("gate", "x", now, claim=lambda *a: "already", send=send) == 0
    assert sent == []
    assert gate_alert.run("gate", "x", now, claim=lambda *a: "failed", send=send) == 1
    assert sent == []
    assert gate_alert.run("gate", "x", now, claim=lambda *a: "claimed", send=send) == 0
    assert sent == ["Market calendar unavailable"]
    assert gate_alert.run("gate", "x", now, claim=lambda *a: "claimed", send=lambda t, b: False) == 1


def test_two_racing_gate_runs_send_once(tmp_path):
    """The claim is a push to main: the second push is rejected and re-reads."""
    import calendar_unavailable_alert as gate_alert
    origin = tmp_path / "origin.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(origin)], check=True)
    seed = tmp_path / "seed"
    subprocess.run(["git", "clone", "-q", str(origin), str(seed)], check=True)
    (seed / "data" / "alerts").mkdir(parents=True)
    (seed / "data" / "alerts" / "state.json").write_text(json.dumps(alert_state._default_state()), encoding="utf-8")
    for args in (["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "s"],
                 ["push", "-q", "origin", "HEAD:main"]):
        subprocess.run(["git", *args], cwd=seed, check=True)
    clones = []
    for n in ("a", "b"):
        c = tmp_path / n
        subprocess.run(["git", "clone", "-q", str(origin), str(c)], check=True)
        subprocess.run(["git", "config", "user.name", "bot"], cwd=c, check=True)
        subprocess.run(["git", "config", "user.email", "bot@x"], cwd=c, check=True)
        clones.append(c)
    outcomes = []
    for c in clones:
        old = gate_alert.ROOT
        gate_alert.ROOT = c
        try:
            outcomes.append(gate_alert.git_claim("calendar_unavailable:2026-12-01", "2026-12-01",
                                                 "2026-12-01 11:05 ET", "gate"))
        finally:
            gate_alert.ROOT = old
    assert outcomes == ["claimed", "already"]
    log = subprocess.run(["git", "log", "--format=%s", "main"], cwd=origin, capture_output=True,
                         text=True, check=True).stdout.split("\n")
    assert sum(1 for s in log if s.startswith("calendar-unavailable alert")) == 1
    files = subprocess.run(["git", "show", "--name-only", "--format=", "main"], cwd=origin,
                           capture_output=True, text=True, check=True).stdout.split()
    assert files == ["data/alerts/state.json"]


GATE_RUNNER = r'''
import builtins, runpy, sys
real = builtins.__import__
def imp(name, globals=None, locals=None, fromlist=(), level=0):
    if level == 0 and name.split(".")[0] == "pandas_market_calendars":
        raise ImportError("refused: no calendar in this gate")
    return real(name, globals, locals, fromlist, level)
builtins.__import__ = imp
sys.argv = ["scripts/check_trading_day.py"] + sys.argv[1:]
runpy.run_path("scripts/check_trading_day.py", run_name="__main__")
'''


@pytest.mark.parametrize("args,value", [((), "true"), (("--close",), "16:00")])
def test_the_gate_keeps_dispatching_and_reports_unavailable(tmp_path, args, value):
    out = tmp_path / "github_output"
    out.write_text("", encoding="utf-8")
    env = dict(os.environ, GITHUB_OUTPUT=str(out))
    p = subprocess.run([sys.executable, "-c", GATE_RUNNER, *args, "--date", "2026-12-01"],
                       cwd=ROOT, env=env, capture_output=True, text=True, timeout=120)
    assert p.stdout.strip().splitlines()[-1] == value          # fail-open value unchanged
    lines = out.read_text(encoding="utf-8").splitlines()
    assert "calendar=unavailable" in lines
    assert any(ln.startswith("calendar_detail=ImportError") for ln in lines)


def test_the_gate_writes_nothing_when_the_calendar_works(tmp_path):
    out = tmp_path / "github_output"
    out.write_text("", encoding="utf-8")
    env = dict(os.environ, GITHUB_OUTPUT=str(out))
    p = subprocess.run([sys.executable, "scripts/check_trading_day.py", "--date", "2026-12-01"],
                       cwd=ROOT, env=env, capture_output=True, text=True, timeout=120)
    assert p.stdout.strip() == "true" and out.read_text(encoding="utf-8") == ""


def test_the_workflow_wires_the_gate_to_the_alert_job():
    wf = (ROOT / ".github" / "workflows" / "intraday.yml").read_text(encoding="utf-8")
    assert "calendar: ${{ steps.check.outputs.calendar || steps.close.outputs.calendar }}" in wf
    job = wf[wf.index("  calendar-alert:"):]
    job = job[:job.index("\n  # Barrier-probe trigger")]
    assert "needs: [gate, run]" in job
    assert "needs.gate.outputs.calendar == 'unavailable'" in job
    assert "scripts/calendar_unavailable_alert.py --source gate" in job
    # Nothing on the trading path waits on it.
    for other in ("run:", "chain:", "pages:", "notify-failure:", "fail-stop:"):
        block = wf[wf.index(f"\n  {other}"):][:600]
        assert "calendar-alert" not in block


# ------------------------------------------------- (c) settlement

def test_settlement_places_and_cancels_no_orders():
    tree = ast.parse((ROOT / "src" / "portfolio" / "settlement.py").read_text(encoding="utf-8"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            imported.add(("." * node.level) + (node.module or ""))
        elif isinstance(node, ast.Import):
            imported.update(a.name for a in node.names)
    assert not any("execution" in m or "broker" in m or "alpaca" in m for m in imported), imported
    calls = {n.func.attr for n in ast.walk(tree)
             if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)}
    assert not calls & {"submit_order", "cancel_order", "place_order", "cancel_orders",
                        "close_position", "force_liquidate"}


def test_settlement_fallback_is_flagged_and_warns(monkeypatch):
    break_import(monkeypatch)
    warned = []
    import src.alerts as alerts
    monkeypatch.setattr(alerts, "send_alert", lambda sev, title, *a, **k: warned.append((sev, k.get("dedup_key"))))
    led = settlement.SettlementLedger()
    t = led.record_sale(100.0, "2026-11-25")                  # Wed before Thanksgiving
    assert t.settles_on == "2026-11-26" and t.calendar_fallback is True
    assert t.to_dict()["calendar_fallback"] is True
    assert settlement.UnsettledTranche.from_dict(t.to_dict()).calendar_fallback is True
    assert warned == [("WARN", "settlement_calendar_fallback:2026-11-25")]


def test_settlement_with_the_calendar_is_unflagged(monkeypatch):
    warned = []
    import src.alerts as alerts
    monkeypatch.setattr(alerts, "send_alert", lambda *a, **k: warned.append(a))
    t = settlement.SettlementLedger().record_sale(100.0, "2026-11-25")
    assert t.settles_on == "2026-11-27" and t.calendar_fallback is False
    assert "calendar_fallback" not in t.to_dict()                # existing records unchanged
    assert warned == []


def test_golden_prompt_hash_unchanged():
    from src.logging import prompt_integrity
    r = prompt_integrity.evaluate()
    assert r["status"] == "match"
    assert r["combined_sha256"] == "b415afcb588792873743df073fac242f642a60f19508d4a414add356c87e38b7"


def test_the_alert_job_runs_stdlib_only(tmp_path):
    """The calendar-alert job installs nothing: its whole path, the email send
    included, must import with the standard library only (no credentials here,
    so send_email takes its logged not-sent path)."""
    import shutil
    from test_stdlib_only_entry_points import RUNNER
    for d in ("src", "scripts", "config"):
        shutil.copytree(ROOT / d, tmp_path / d, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    (tmp_path / "stdlib_runner.py").write_text(RUNNER, encoding="utf-8")
    (tmp_path / "probe.py").write_text(
        "import importlib.util as u\n"
        "spec = u.spec_from_file_location('cua', 'scripts/calendar_unavailable_alert.py')\n"
        "m = u.module_from_spec(spec); spec.loader.exec_module(m)\n"
        "print('SENT' if m.email_send('Market calendar unavailable', 'b') else 'NOT-SENT')\n",
        encoding="utf-8")
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("GMAIL", "ALERT_", "COMPETITOR_", "PYTHON"))}
    p = subprocess.run([sys.executable, "-I", str(tmp_path / "stdlib_runner.py"), "probe.py"],
                       cwd=tmp_path, env=env, capture_output=True, text=True, timeout=120,
                       encoding="utf-8", errors="replace")
    out = p.stdout + p.stderr
    assert "ModuleNotFoundError" not in out and "ImportError" not in out, out[-2000:]
    assert "NOT-SENT" in p.stdout, out[-2000:]
