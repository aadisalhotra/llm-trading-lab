"""(V) enforcing flag (H-RES-126 section 4.3; tick_admission_guards_ruling.md
section 3 item 3; hub H-OPS-189).

The flip from shadow to enforcing is registered as "a configuration change
recorded in the ledger". Until now `shadow` and `enforced` were hard-coded
(build sweep B4), so there was nothing to flip. Pinned here:

  * SHADOW IS THE DEFAULT: no block, no key, `false`, or any value that is not
    the JSON literal `true` is shadow; the committed config/settings.json is
    shadow; and in shadow a would-withhold changes nothing about the tick.
  * ENFORCED WITHHOLDS, at the registered scope: an intraday withhold leaves
    the book out of the tick (no model call, so no stop sweep and no order);
    at end of day only that book's stop sweep is suspended; each class is
    written once as a registered withhold event under guard `venue_check`.
  * Enforcing, the check fails closed: a check that ran but errored withholds
    every venue book (TICK_WITHHELD_VENUE_UNREACHABLE); a check that cannot
    start fails the tick.
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from zoneinfo import ZoneInfo

import pandas as pd
import pytest

import src.pipeline as pipeline
from src.logging import tick_admission as ta
from src.logging import venue_check as vc
from src.portfolio.portfolio import IntradayState, Portfolio

ROOT = Path(__file__).resolve().parents[1]
NOW = datetime(2026, 11, 19, 15, 0, 5, tzinfo=timezone.utc)
C1, C2 = "20261119T143005Z", "20261119T150005Z"
START = "2026-11-01T09:30:00-05:00"            # before every tick these tests run
ENFORCED = {"mode": "broker_paper", "venue_check": {"enforced": True, "enforced_from": START}}


# ================================================================== the flag

@pytest.mark.parametrize("settings,expected,problem", [
    ({}, False, False),
    (None, False, False),
    ({"venue_check": {}}, False, False),
    ({"venue_check": {"enforced": False}}, False, False),
    ({"venue_check": {"enforced": True, "enforced_from": START}}, True, False),
    ({"venue_check": {"enforced": "true", "enforced_from": START}}, False, True),  # not the literal
    ({"venue_check": {"enforced": 1, "enforced_from": START}}, False, True),
])
def test_only_the_literal_true_enforces(settings, expected, problem):
    on, why = vc.enforcement_state(settings, NOW)
    assert on is expected and (why is not None) is problem
    assert vc.is_enforced(settings, NOW) is expected


# The start time (hub H-OPS-195): the 01-04 open as the switch-on would set it.
OPEN_0104 = "2027-01-04T09:30:00-05:00"
OPEN_UTC = datetime(2027, 1, 4, 14, 30, tzinfo=timezone.utc)


def _flag(enforced=True, start=OPEN_0104):
    vcb = {"enforced": enforced}
    if start is not None:
        vcb["enforced_from"] = start
    return {"venue_check": vcb}


def test_before_the_start_time_is_shadow():
    assert vc.enforcement_state(_flag(), OPEN_UTC - timedelta(seconds=1)) == (False, None)
    assert vc.enforcement_state(_flag(), datetime(2026, 12, 29, 21, 0, tzinfo=timezone.utc)) == (False, None)


def test_at_or_after_the_start_time_is_enforced():
    assert vc.enforcement_state(_flag(), OPEN_UTC) == (True, None)
    assert vc.enforcement_state(_flag(), OPEN_UTC + timedelta(days=30)) == (True, None)
    # the same instant written in UTC enforces at the same moment
    assert vc.enforcement_state(_flag(start="2027-01-04T14:30:00Z"), OPEN_UTC) == (True, None)


@pytest.mark.parametrize("start", [None, "", "   ", "next monday", "2027-13-04T09:30:00-05:00",
                                   "2027-01-04T09:30:00", 1735999800, ["2027-01-04"]])
def test_start_time_missing_or_malformed_is_shadow_and_names_the_problem(start):
    on, why = vc.enforcement_state(_flag(start=start), OPEN_UTC + timedelta(days=1))
    assert on is False and why and "enforced_from" in why


def test_enforced_false_with_a_valid_start_time_is_shadow():
    assert vc.enforcement_state(_flag(enforced=False), OPEN_UTC + timedelta(days=1)) == (False, None)


def test_a_flag_problem_is_recorded_once_a_day_and_the_check_stays_shadow(monkeypatch):
    sent = []
    monkeypatch.setattr(vc, "record_rows", lambda rows, **k: True)
    monkeypatch.setattr(vc, "run_check", lambda *a, **k: [
        {"book": "gpt", "verdict": vc.PROCEED, "enforced": k["enforced"],
         "would_withhold_class": None, "open_orders_count": 0, "orders_examined": 0}])
    import src.alerts as alerts_mod
    monkeypatch.setattr(alerts_mod, "send_alert",
                        lambda sev, title, *a, **k: sent.append((sev, title, k.get("dedup_key"))))
    rows = vc.run_shadow_check({"mode": "broker_paper", **_flag(start="2027-01-04T09:30:00")},
                               ["gpt"], OPEN_UTC + timedelta(days=1), scope=vc.SCOPE_INTRADAY,
                               broker=object())
    assert rows[0]["enforced"] is False
    assert sent == [("WARN", "(V) flag not applied: staying in shadow", "venue_check_flag:2027-01-05")]


def test_the_committed_configuration_is_shadow():
    settings = json.loads((ROOT / "config" / "settings.json").read_text(encoding="utf-8"))
    assert vc.enforcement_state(settings, OPEN_UTC + timedelta(days=1)) == (False, None)


# ============================================================ the check rows

class _Broker:
    def __init__(self, orders, down=False):
        self.orders, self.down = list(orders), down

    def _request(self, method, path, params=None, body=None):
        if self.down:
            raise ConnectionError("venue down")
        return [] if (params or {}).get("status") == "open" else self.orders


def _order(book, cycle):
    return {"id": f"{book}{cycle}", "client_order_id": f"{book}-{cycle}-00-a0", "symbol": "KO",
            "side": "buy", "status": "filled", "filled_qty": "1",
            "submitted_at": f"{cycle[:4]}-{cycle[4:6]}-{cycle[6:8]}T{cycle[9:11]}:{cycle[11:13]}:{cycle[13:15]}Z"}


def _check(tmp_path, monkeypatch, broker, books, logs, enforced):
    d = tmp_path / "trades"
    d.mkdir(exist_ok=True)
    for book, cycles in logs.items():
        (d / f"{book}_2026-11.jsonl").write_text(
            "".join(json.dumps({"cycle_id": c, "model_key": book}) + "\n" for c in cycles),
            encoding="utf-8")
    monkeypatch.setattr(vc, "_quantity_test", lambda *a: SimpleNamespace(clean=True, events=[]))
    return vc.run_check(broker, books, NOW, scope=vc.SCOPE_INTRADAY, trades_dir=d,
                        repairs_path=tmp_path / "repairs.jsonl", verdict_dir=tmp_path / "vc",
                        enforced=enforced)


def test_shadow_rows_withhold_nothing_even_when_a_book_would_be_withheld(tmp_path, monkeypatch):
    rows = _check(tmp_path, monkeypatch, _Broker([_order("grok", C2)]), ["gpt", "grok"],
                  {"gpt": [C1], "grok": [C1]}, enforced=False)
    assert all(r["shadow"] is True and r["enforced"] is False for r in rows)
    assert {r["book"]: r["verdict"] for r in rows} == {"gpt": vc.PROCEED, "grok": vc.WOULD_WITHHOLD}
    assert vc.withheld_books(rows) == {}


def test_enforced_rows_withhold_the_unaccounted_book_alone(tmp_path, monkeypatch):
    rows = _check(tmp_path, monkeypatch, _Broker([_order("grok", C2)]), ["gpt", "grok"],
                  {"gpt": [C1], "grok": [C1]}, enforced=True)
    assert all(r["shadow"] is False and r["enforced"] is True for r in rows)
    assert vc.withheld_books(rows) == {"grok": vc.BOOK_WITHHELD_UNACCOUNTED_ORDERS}


def test_enforced_unreachable_venue_withholds_every_venue_book(tmp_path, monkeypatch):
    rows = _check(tmp_path, monkeypatch, _Broker([], down=True), ["gpt", "grok"],
                  {"gpt": [C1], "grok": [C1]}, enforced=True)
    assert vc.withheld_books(rows) == {"gpt": vc.TICK_WITHHELD_VENUE_UNREACHABLE,
                                       "grok": vc.TICK_WITHHELD_VENUE_UNREACHABLE}


def test_enforced_clean_check_withholds_nothing(tmp_path, monkeypatch):
    rows = _check(tmp_path, monkeypatch, _Broker([_order("gpt", C1)]), ["gpt", "grok"],
                  {"gpt": [C1], "grok": [C1]}, enforced=True)
    assert vc.withheld_books(rows) == {}


def _entry(monkeypatch, settings, run_check):
    recorded, sent = [], []
    monkeypatch.setattr(vc, "record_rows", lambda rows, **k: recorded.extend(rows) or True)
    monkeypatch.setattr(vc, "run_check", run_check)
    import src.alerts as alerts_mod
    monkeypatch.setattr(alerts_mod, "send_alert", lambda sev, title, *a, **k: sent.append((sev, title)))
    rows = vc.run_shadow_check(settings, ["gpt", "grok"], NOW, scope=vc.SCOPE_INTRADAY,
                               broker=object())
    return rows, recorded, sent


def test_shadow_check_error_still_withholds_nothing(monkeypatch):
    rows, _, sent = _entry(monkeypatch, {"mode": "broker_paper"}, lambda *a, **k: 1 / 0)
    assert vc.withheld_books(rows) == {}
    assert sent == [("WARN", "(V) shadow check did not run")]


def test_enforced_check_error_fails_closed_and_pages_critical(monkeypatch):
    rows, recorded, sent = _entry(monkeypatch, ENFORCED, lambda *a, **k: 1 / 0)
    assert recorded == rows and all(r["enforced"] and r["check_error"] for r in rows)
    assert vc.withheld_books(rows) == {"gpt": vc.TICK_WITHHELD_VENUE_UNREACHABLE,
                                       "grok": vc.TICK_WITHHELD_VENUE_UNREACHABLE}
    assert sent == [("CRITICAL", "(V) check did not run: venue books withheld")]


def test_enforced_withhold_pages_as_a_withhold_not_a_would_withhold(monkeypatch):
    def run_check(*a, **k):
        assert k["enforced"] is True
        return [{"book": "grok", "verdict": vc.WOULD_WITHHOLD, "enforced": True,
                 "would_withhold_class": vc.BOOK_WITHHELD_UNACCOUNTED_ORDERS,
                 "unaccounted": [], "open_orders_count": 0, "orders_examined": 1}]
    _, _, sent = _entry(monkeypatch, ENFORCED, run_check)
    assert sent == [("CRITICAL", "(V) withheld: BOOK_WITHHELD_UNACCOUNTED_ORDERS")]


# ====================================================== the withhold classes

def test_the_three_v_classes_are_registered_withhold_events_under_their_own_guard():
    for cls in (vc.TICK_WITHHELD_VENUE_UNREACHABLE, vc.BOOK_WITHHELD_UNACCOUNTED_ORDERS,
                vc.TICK_WITHHELD_BOOKS_DIVERGED):
        assert cls in ta.REGISTERED_WITHHOLD_CLASSES
        row = ta.build_withhold_event(cls, guard=ta.GUARD_VENUE_CHECK, now_utc=NOW,
                                      books=["grok"], files=[], reason=cls.lower())
        assert (row["event"], row["guard"], row["models_prompted"], row["orders_submitted"]) == (
            cls, "venue_check", 0, 0)
    assert (ta.TICK_WITHHELD_VENUE_UNREACHABLE, ta.BOOK_WITHHELD_UNACCOUNTED_ORDERS,
            ta.TICK_WITHHELD_BOOKS_DIVERGED) == (
        vc.TICK_WITHHELD_VENUE_UNREACHABLE, vc.BOOK_WITHHELD_UNACCOUNTED_ORDERS,
        vc.TICK_WITHHELD_BOOKS_DIVERGED)
    assert ta.REGISTERED_WITHHOLD_CLASSES == {
        ta.TICK_WITHHELD_GUARD_UNREADABLE, ta.TICK_WITHHELD_VENUE_UNREACHABLE,
        ta.BOOK_WITHHELD_UNACCOUNTED_ORDERS, ta.TICK_WITHHELD_BOOKS_DIVERGED}


# ================================================================ the pipeline

ET = ZoneInfo("America/New_York")
BOOKS = ("book_a", "book_b", "paper_c")          # paper_c is a simulator book
VENUE = ("book_a", "book_b")
INTRADAY = datetime(2026, 11, 12, 11, 2, tzinfo=ET)
EOD = datetime(2026, 11, 12, 17, 5, tzinfo=ET)


def _frame(close=100.0):
    return pd.DataFrame({"Open": [close], "High": [close], "Low": [close],
                         "Close": [close], "Volume": [1]})


@pytest.fixture
def tick(monkeypatch):
    """Run the real run_pipeline to and through the model loop, with (V)'s
    rows given and every model call recorded instead of made."""
    def run(when, mode, v_rows, flag, overrides=None):
        calls = {k: [] for k in ("models", "withholds", "alerts", "barrier")}

        class Frozen(datetime):
            @classmethod
            def now(cls, tz=None):
                return when if tz is None else when.astimezone(tz)

        settings = {
            "mode": "broker_paper", "phase": "test", "benchmark_ticker": "SPY",
            "prompt_version": "v4",
            "models": {k: {"provider": "fake", "model": f"fake-{k}", "enabled": True} for k in BOOKS},
            "portfolio_rules": {"max_trades_per_day": 150},
        }
        if flag is not None:
            settings["venue_check"] = {"enforced": flag, "enforced_from": START}
        books = {k: Portfolio(model_key=k, cash=2000.0, inception_value=2000.0,
                              inception_date="2026-11-06") for k in BOOKS}
        for p in books.values():
            p.intraday = IntradayState(session_date="2026-11-12", runs_today=3)
        sp = monkeypatch.setattr
        sp(pipeline, "datetime", Frozen)
        for name, fn in {
            "load_env": lambda: None, "ensure_dirs": lambda: None,
            "configure_logging": lambda: pipeline.logging.getLogger("t"),
            "load_settings": lambda: settings, "alert_preflight": lambda **k: None,
            "is_market_open_today": lambda *_: True, "is_market_open_now": lambda *_: True,
            "_eod_skip_reason": lambda *_: None,
            "universe_symbols": lambda: ["KO"],
            "fetch_universe_data": lambda symbols, **k: {s: _frame() for s in symbols},
            "fetch_intraday_data": lambda symbols, **k: {s: _frame() for s in symbols},
            "fetch_news": lambda **k: {}, "scan_macro_events": lambda **k: None,
            "load_universe": lambda: {"tickers": ["KO"]},
            "load_portfolio": lambda k: books[k], "save_portfolio": lambda p: None,
            "get_adapter": lambda *a: SimpleNamespace(), "hash_inputs": lambda *_: "h",
            "Executor": lambda: SimpleNamespace(broker_enabled=True, broker="fake", cycle_id="cyc",
                                                settings=settings),
            "CycleBarrier": lambda **k: calls["barrier"].append(sorted(k["expected_books"])),
            "rotation_tick": lambda *_: 0,
            "venue_book_keys": lambda keys, s: [k for k in keys if k in VENUE],
            "run_post_cycle_reconciliation": lambda *a: None,
            "write_session_descriptor": lambda *a: None,
            "record_data_availability": lambda **k: None,
            "build_dashboard_payload": lambda **k: None,
            "fetch_index_data": lambda **k: {}, "generate_daily_report": lambda **k: None,
            "build_leaderboard": lambda keys: [], "send_daily_summary": lambda s: None,
            "compute_budget_status": lambda s: {"any_critical": False, "any_warn": False,
                                                "providers": {}, "warn_threshold_pct": 0.8},
            "send_heartbeat": lambda **k: None,
            "send_alert": lambda sev, title, *a, **k: calls["alerts"].append((sev, title)),
            "load_ledger": lambda *a, **k: ({}, None),
            "check_spacing": lambda *a, **k: SimpleNamespace(
                withhold=False, unreadable=[], reason="ok", skip=False, missed=False),
            "record_withhold": lambda row, **k: calls["withholds"].append(row) or True,
            "mark_boundary_handled": lambda *a, **k: True,
            "run_shadow_check": lambda *a, **k: v_rows,
            "run_one_model": lambda mk, *a, **k: calls["models"].append(
                (mk, k.get("eod_stops_suspended"))) or {"model_key": mk, "status": "OK"},
            **(overrides or {}),
        }.items():
            if hasattr(pipeline, name):
                sp(pipeline, name, fn)
        # The prompt-integrity check appends to data/prompt_integrity/ in the
        # repository; it is imported inside run_pipeline, so stub it at source.
        import src.logging.prompt_integrity as prompt_integrity
        sp(prompt_integrity, "run_prompt_integrity_check_bounded", lambda *a, **k: None)
        rc = pipeline.run_pipeline(mode=mode)
        return rc, calls
    return run


def _rows(withheld: dict[str, str], enforced: bool):
    return [{"book": b, "enforced": enforced, "shadow": not enforced,
             "verdict": vc.WOULD_WITHHOLD if b in withheld else vc.PROCEED,
             "would_withhold_class": withheld.get(b)} for b in VENUE]


@pytest.mark.parametrize("flag", [None, False])
def test_shadow_default_every_book_runs_and_nothing_is_withheld(tick, flag):
    rows = _rows({"book_a": vc.BOOK_WITHHELD_UNACCOUNTED_ORDERS}, enforced=False)
    rc, calls = tick(INTRADAY, "intraday", rows, flag)
    assert rc == 0
    assert sorted(mk for mk, _ in calls["models"]) == list(BOOKS)
    assert calls["withholds"] == []
    assert calls["barrier"] == [list(VENUE)]


def test_enforced_intraday_withholds_the_unaccounted_book_alone(tick):
    rows = _rows({"book_a": vc.BOOK_WITHHELD_UNACCOUNTED_ORDERS}, enforced=True)
    rc, calls = tick(INTRADAY, "intraday", rows, True)
    assert rc == 0                                   # exits 0 so the event commits
    assert sorted(mk for mk, _ in calls["models"]) == ["book_b", "paper_c"]
    assert calls["barrier"] == [["book_b"]]          # the barrier does not wait for it
    (ev,) = calls["withholds"]
    assert (ev["event"], ev["guard"], ev["books"], ev["scope"]) == (
        vc.BOOK_WITHHELD_UNACCOUNTED_ORDERS, "venue_check", ["book_a"], "intraday")
    assert (ev["models_prompted"], ev["orders_submitted"]) == (0, 0)


def test_enforced_intraday_divergence_withholds_every_venue_book_and_the_paper_book_runs(tick):
    rows = _rows({b: vc.TICK_WITHHELD_BOOKS_DIVERGED for b in VENUE}, enforced=True)
    rc, calls = tick(INTRADAY, "intraday", rows, True)
    assert [mk for mk, _ in calls["models"]] == ["paper_c"]
    (ev,) = calls["withholds"]
    assert (ev["event"], ev["books"]) == (vc.TICK_WITHHELD_BOOKS_DIVERGED, list(VENUE))


def test_enforced_eod_suspends_only_the_withheld_books_stop_sweep(tick):
    rows = _rows({"book_b": vc.BOOK_WITHHELD_UNACCOUNTED_ORDERS}, enforced=True)
    rc, calls = tick(EOD, "end-of-day", rows, True)
    assert rc == 0
    assert dict(calls["models"]) == {                # every book still runs its snapshot
        "book_a": None, "paper_c": None,
        "book_b": f"venue_check:{vc.BOOK_WITHHELD_UNACCOUNTED_ORDERS}"}
    (ev,) = calls["withholds"]
    assert (ev["event"], ev["books"], ev["scope"]) == (
        vc.BOOK_WITHHELD_UNACCOUNTED_ORDERS, ["book_b"], "EOD")


def _first_call_fails():
    """venue_book_keys raising on its first call, the one (V) makes, and
    answering normally after (the barrier asks it again later)."""
    seen = {"n": 0}

    def f(keys, s):
        seen["n"] += 1
        if seen["n"] == 1:
            raise RuntimeError("cannot list books")
        return [k for k in keys if k in VENUE]
    return f


def test_enforced_check_that_cannot_start_fails_the_tick(tick):
    with pytest.raises(RuntimeError, match="cannot list books"):
        tick(INTRADAY, "intraday", [], True, overrides={"venue_book_keys": _first_call_fails()})


def test_shadow_check_that_cannot_start_costs_nothing(tick):
    rc, calls = tick(INTRADAY, "intraday", [], None,
                     overrides={"venue_book_keys": _first_call_fails()})
    assert rc == 0 and sorted(mk for mk, _ in calls["models"]) == list(BOOKS)
    assert calls["withholds"] == []
