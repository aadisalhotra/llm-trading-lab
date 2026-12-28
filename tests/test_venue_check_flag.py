"""(V) enforcing flag (H-RES-126 section 4.3; tick_admission_guards_ruling.md
section 3 item 3; hub H-OPS-189).

The flip from shadow to enforcing is registered as "a configuration change
recorded in the ledger". Until now `shadow` and `enforced` were hard-coded
(build sweep B4), so there was nothing to flip. Pinned here:

  * SHADOW IS THE DEFAULT: no block, no key, `false`, or any value that is not
    the JSON literal `true` is shadow; and in shadow a would-withhold changes
    nothing about the tick. The committed config/settings.json enforces from
    2027-01-04T09:30 and no earlier, or is reverted to shadow.
  * ENFORCED WITHHOLDS, at the registered scope: an intraday withhold leaves
    the book out of the tick (no model call, so no stop sweep and no order);
    at end of day only that book's stop sweep is suspended; each class is
    written once as a registered withhold event under guard `venue_check`.
  * Enforcing, the check fails closed: a venue query that cannot be completed
    withholds every venue book as TICK_WITHHELD_VENUE_UNREACHABLE; any other
    error in the check withholds every venue book as
    TICK_WITHHELD_VENUE_CHECK_ERROR (H-RES-133 section 1.2); a check that
    cannot start fails the tick, before any book's first possible order.
  * The start is a slot identifier (H-RES-133 section 1.4; hub H-OPS-197): the
    12-31 last slot and EOD pass are shadow, 01-04's first slot enforces.
  * A withheld book gets one row in its own decision log for the slot, intraday
    and at end of day, and the slot watcher writes no completeness row for it
    (H-RES-133 section 1.3; hub H-OPS-198).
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
START = "2026-11-02T09:30"                       # a slot before every tick these tests run
ENFORCED = {"mode": "broker_paper", "venue_check": {"enforced": True, "enforced_from": START}}
NOW_SLOT = "2026-11-19T10:00"                    # NOW's slot
NOW_BOUNDARY = ("2026-11-19", "10:00")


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
    on, why = vc.enforcement_state(settings, NOW_SLOT)
    assert on is expected and (why is not None) is problem
    assert vc.is_enforced(settings, NOW_SLOT) is expected


# The start (hub H-OPS-197): the first slot of 2027-01-04, as the switch-on sets it.
FIRST_0104 = "2027-01-04T09:30"


def _flag(enforced=True, start=FIRST_0104):
    vcb = {"enforced": enforced}
    if start is not None:
        vcb["enforced_from"] = start
    return {"venue_check": vcb}


def test_the_slot_identifier_of_a_pass():
    assert vc.slot_identifier(("2027-01-04", "09:30")) == FIRST_0104
    assert vc.slot_identifier(("2026-12-31", "EOD")) == "2026-12-31TEOD"
    assert vc.slot_identifier(None) is None
    # the intraday form is the slot_id the pipeline writes on its rows
    from src.logging.tick_spacing import slot_identity
    when = datetime(2027, 1, 4, 9, 31, 12, tzinfo=ZoneInfo("America/New_York"))
    assert slot_identity(when)[0] == FIRST_0104


@pytest.mark.parametrize("slot", ["2026-12-29T15:30", "2026-12-31T09:30", "2026-12-31T15:30",
                                  "2026-12-31TEOD"])
def test_every_pass_before_the_first_slot_of_0104_is_shadow(slot):
    # 12-31's last intraday slot and its EOD pass included
    assert vc.enforcement_state(_flag(), slot) == (False, None)


@pytest.mark.parametrize("slot", [FIRST_0104, "2027-01-04T10:00", "2027-01-04T15:30",
                                  "2027-01-04TEOD", "2027-01-05T09:30", "2027-02-01TEOD"])
def test_the_first_slot_of_0104_and_every_later_pass_enforces(slot):
    assert vc.enforcement_state(_flag(), slot) == (True, None)


def test_both_sides_of_the_start_through_the_entry_point(monkeypatch):
    """12-31's EOD pass returns shadow rows and 01-04's first slot enforcing
    rows, from the one configuration the switch-on commit would carry."""
    monkeypatch.setattr(vc, "record_rows", lambda rows, **k: True)
    monkeypatch.setattr(vc, "run_check", lambda *a, **k: [
        {"book": "gpt", "verdict": vc.PROCEED, "enforced": k["enforced"], "shadow": not k["enforced"],
         "would_withhold_class": None, "open_orders_count": 0, "orders_examined": 0}])
    import src.alerts as alerts_mod
    monkeypatch.setattr(alerts_mod, "send_alert", lambda *a, **k: None)
    settings = {"mode": "broker_paper", **_flag()}
    before = vc.run_shadow_check(settings, ["gpt"], datetime(2026, 12, 31, 22, 20, tzinfo=timezone.utc),
                                 scope=vc.SCOPE_EOD, boundary=("2026-12-31", "EOD"), broker=object())
    first = vc.run_shadow_check(settings, ["gpt"], datetime(2027, 1, 4, 14, 31, tzinfo=timezone.utc),
                                scope=vc.SCOPE_INTRADAY, boundary=("2027-01-04", "09:30"),
                                broker=object())
    assert (before[0]["shadow"], before[0]["enforced"]) == (True, False)
    assert (first[0]["shadow"], first[0]["enforced"]) == (False, True)


@pytest.mark.parametrize("start", [None, "", "   ", "next monday",
                                   "2027-01-04T09:30:00-05:00",   # the superseded timestamp form
                                   "2027-01-04T14:30:00Z", "2027-01-04 09:30", "2027-01-04T9:30",
                                   "2027-01-04T09:15", "2027-01-04T09:00", "2027-01-04T16:00",
                                   "2027-01-04TEOD", "2027-13-04T09:30", "2027-01-04t09:30",
                                   1735999800, ["2027-01-04T09:30"]])
def test_start_missing_or_not_a_slot_identifier_is_shadow_and_names_the_problem(start):
    on, why = vc.enforcement_state(_flag(start=start), "2027-01-05T10:00")
    assert on is False and why and "enforced_from" in why


@pytest.mark.parametrize("slot", [None, "", "2027-01-05", "2027-01-05T10:15", "2027-01-05T16:00"])
def test_a_pass_without_a_valid_slot_identifier_is_shadow_and_names_the_problem(slot):
    on, why = vc.enforcement_state(_flag(), slot)
    assert on is False and why and "slot identifier" in why


def test_enforced_false_with_a_valid_start_is_shadow():
    assert vc.enforcement_state(_flag(enforced=False), "2027-01-05T10:00") == (False, None)


def test_a_flag_problem_is_recorded_once_a_day_and_the_check_stays_shadow(monkeypatch):
    sent = []
    monkeypatch.setattr(vc, "record_rows", lambda rows, **k: True)
    monkeypatch.setattr(vc, "run_check", lambda *a, **k: [
        {"book": "gpt", "verdict": vc.PROCEED, "enforced": k["enforced"],
         "would_withhold_class": None, "open_orders_count": 0, "orders_examined": 0}])
    import src.alerts as alerts_mod
    monkeypatch.setattr(alerts_mod, "send_alert",
                        lambda sev, title, *a, **k: sent.append((sev, title, k.get("dedup_key"))))
    rows = vc.run_shadow_check({"mode": "broker_paper", **_flag(start="2027-01-04T09:30:00-05:00")},
                               ["gpt"], datetime(2027, 1, 5, 15, 0, 5, tzinfo=timezone.utc),
                               scope=vc.SCOPE_INTRADAY, boundary=("2027-01-05", "10:00"),
                               broker=object())
    assert rows[0]["enforced"] is False
    assert sent == [("WARN", "(V) flag not applied: staying in shadow", "venue_check_flag:2027-01-05")]


def test_the_committed_configuration_enforces_from_the_first_live_slot_only():
    """The switch-on (ledger v_switch_on_2026_12_29). Its revert is `enforced`
    false; the committed file is one of those two states and nothing else."""
    settings = json.loads((ROOT / "config" / "settings.json").read_text(encoding="utf-8"))
    enforced = settings["venue_check"]["enforced"]
    assert enforced in (True, False) and isinstance(enforced, bool)
    assert settings["venue_check"]["enforced_from"] == "2027-01-04T09:30"
    slots = [f"{h:02d}:{m:02d}" for h in range(9, 16) for m in (0, 30) if (h, m) >= (9, 30)]
    assert len(slots) == 13
    for day in ("2026-12-29", "2026-12-30", "2026-12-31"):
        for slot in [f"{day}T{s}" for s in slots] + [f"{day}TEOD"]:
            assert vc.enforcement_state(settings, slot) == (False, None), slot
    for slot in [f"2027-01-04T{s}" for s in slots] + ["2027-01-04TEOD", "2027-01-05T10:00"]:
        assert vc.enforcement_state(settings, slot) == (enforced, None), slot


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
                               boundary=NOW_BOUNDARY, broker=object())
    return rows, recorded, sent


def test_shadow_check_error_still_withholds_nothing(monkeypatch):
    rows, _, sent = _entry(monkeypatch, {"mode": "broker_paper"}, lambda *a, **k: 1 / 0)
    assert vc.withheld_books(rows) == {}
    assert sent == [("WARN", "(V) shadow check did not run")]


def test_enforced_check_error_fails_closed_as_check_error_and_pages_critical(monkeypatch):
    rows, recorded, sent = _entry(monkeypatch, ENFORCED, lambda *a, **k: 1 / 0)
    assert recorded == rows and all(r["enforced"] and r["check_error"] for r in rows)
    assert vc.withheld_books(rows) == {"gpt": vc.TICK_WITHHELD_VENUE_CHECK_ERROR,
                                       "grok": vc.TICK_WITHHELD_VENUE_CHECK_ERROR}
    assert sent == [("CRITICAL", "(V) check did not run: venue books withheld")]


def _real_entry(tmp_path, monkeypatch, broker, quantity_test, settings=ENFORCED):
    """run_shadow_check over the REAL run_check, with only the venue and the
    quantity test stood in for."""
    d = tmp_path / "trades"
    d.mkdir(exist_ok=True)
    for book in ("gpt", "grok"):
        (d / f"{book}_2026-11.jsonl").write_text(json.dumps({"cycle_id": C1}) + "\n",
                                                encoding="utf-8")
    real = vc.run_check
    monkeypatch.setattr(vc, "run_check", lambda b, books, now, **k: real(
        b, books, now, trades_dir=d, repairs_path=tmp_path / "repairs.jsonl",
        verdict_dir=tmp_path / "vc", quantity_test=quantity_test, **k))
    monkeypatch.setattr(vc, "record_rows", lambda rows, **k: True)
    import src.alerts as alerts_mod
    monkeypatch.setattr(alerts_mod, "send_alert", lambda *a, **k: None)
    return vc.run_shadow_check(settings, ["gpt", "grok"], NOW, scope=vc.SCOPE_INTRADAY,
                               boundary=NOW_BOUNDARY, broker=broker)


class _AccountDown:
    """Order queries answer; the account query (reconcile's) cannot be completed."""
    def _request(self, method, path, params=None, body=None):
        return []

    def get_account(self):
        raise TimeoutError("account query timed out")


def test_a_venue_query_that_cannot_be_completed_is_unreachable(tmp_path, monkeypatch):
    # the order query itself
    rows = _real_entry(tmp_path, monkeypatch, _Broker([], down=True),
                       lambda b, books, cyc: SimpleNamespace(clean=True, events=[]))
    assert vc.withheld_books(rows) == {"gpt": vc.TICK_WITHHELD_VENUE_UNREACHABLE,
                                       "grok": vc.TICK_WITHHELD_VENUE_UNREACHABLE}
    assert all(not r.get("check_error") and r["venue_reachable"] is False for r in rows)


def test_a_venue_query_inside_the_quantity_test_is_unreachable(tmp_path, monkeypatch):
    rows = _real_entry(tmp_path, monkeypatch, _AccountDown(),
                       lambda b, books, cyc: b.get_account())
    assert vc.withheld_books(rows) == {"gpt": vc.TICK_WITHHELD_VENUE_UNREACHABLE,
                                       "grok": vc.TICK_WITHHELD_VENUE_UNREACHABLE}
    assert "account query timed out" in rows[0]["venue_error"]


def test_an_error_on_our_side_inside_the_check_is_a_check_error(tmp_path, monkeypatch):
    def quantity_test(b, books, cyc):
        raise ValueError("portfolio file unreadable")      # ours, not the venue's
    rows = _real_entry(tmp_path, monkeypatch, _Broker([]), quantity_test)
    assert all("portfolio file unreadable" in r["check_error"] for r in rows)
    assert vc.withheld_books(rows) == {"gpt": vc.TICK_WITHHELD_VENUE_CHECK_ERROR,
                                       "grok": vc.TICK_WITHHELD_VENUE_CHECK_ERROR}


def test_in_shadow_neither_error_withholds(tmp_path, monkeypatch):
    shadow = {"mode": "broker_paper"}
    down = _real_entry(tmp_path, monkeypatch, _Broker([], down=True),
                       lambda b, books, cyc: SimpleNamespace(clean=True, events=[]), shadow)
    assert {r["would_withhold_class"] for r in down} == {vc.TICK_WITHHELD_VENUE_UNREACHABLE}
    assert vc.withheld_books(down) == {}

    def ours(b, books, cyc):
        raise ValueError("ours")
    err = _real_entry(tmp_path, monkeypatch, _Broker([]), ours, shadow)
    assert all(r["check_error"] for r in err) and vc.withheld_books(err) == {}


def test_enforced_withhold_pages_as_a_withhold_not_a_would_withhold(monkeypatch):
    def run_check(*a, **k):
        assert k["enforced"] is True
        return [{"book": "grok", "verdict": vc.WOULD_WITHHOLD, "enforced": True,
                 "would_withhold_class": vc.BOOK_WITHHELD_UNACCOUNTED_ORDERS,
                 "unaccounted": [], "open_orders_count": 0, "orders_examined": 1}]
    _, _, sent = _entry(monkeypatch, ENFORCED, run_check)
    assert sent == [("CRITICAL", "(V) withheld: BOOK_WITHHELD_UNACCOUNTED_ORDERS")]


# ====================================================== the withhold classes

def test_the_four_v_classes_are_registered_withhold_events_under_their_own_guard():
    for cls in (vc.TICK_WITHHELD_VENUE_UNREACHABLE, vc.BOOK_WITHHELD_UNACCOUNTED_ORDERS,
                vc.TICK_WITHHELD_BOOKS_DIVERGED, vc.TICK_WITHHELD_VENUE_CHECK_ERROR):
        assert cls in ta.REGISTERED_WITHHOLD_CLASSES
        row = ta.build_withhold_event(cls, guard=ta.GUARD_VENUE_CHECK, now_utc=NOW,
                                      books=["grok"], files=[], reason=cls.lower())
        assert (row["event"], row["guard"], row["models_prompted"], row["orders_submitted"]) == (
            cls, "venue_check", 0, 0)
    assert (ta.TICK_WITHHELD_VENUE_UNREACHABLE, ta.BOOK_WITHHELD_UNACCOUNTED_ORDERS,
            ta.TICK_WITHHELD_BOOKS_DIVERGED, ta.TICK_WITHHELD_VENUE_CHECK_ERROR) == (
        vc.TICK_WITHHELD_VENUE_UNREACHABLE, vc.BOOK_WITHHELD_UNACCOUNTED_ORDERS,
        vc.TICK_WITHHELD_BOOKS_DIVERGED, vc.TICK_WITHHELD_VENUE_CHECK_ERROR)
    assert ta.REGISTERED_WITHHOLD_CLASSES == {
        ta.TICK_WITHHELD_GUARD_UNREADABLE, ta.TICK_WITHHELD_VENUE_UNREACHABLE,
        ta.BOOK_WITHHELD_UNACCOUNTED_ORDERS, ta.TICK_WITHHELD_BOOKS_DIVERGED,
        ta.TICK_WITHHELD_VENUE_CHECK_ERROR}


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
def tick(monkeypatch, tmp_path):
    """Run the real run_pipeline to and through the model loop, with (V)'s
    rows given and every model call recorded instead of made. Decision-log
    rows go to tmp_path/trades; `calls["order"]` records, in order, the check,
    the Executor's construction and each book's run."""
    import src.logging.decision_log as decision_log
    trades = tmp_path / "trades"
    monkeypatch.setattr(decision_log, "TRADES_DIR", trades)

    def run(when, mode, v_rows, flag, overrides=None):
        calls = {k: [] for k in ("models", "withholds", "alerts", "barrier", "order")}
        calls["trades_dir"] = trades

        class Frozen(datetime):
            @classmethod
            def now(cls, tz=None):
                return when if tz is None else when.astimezone(tz)

        settings = {
            "mode": "broker_paper", "phase": "test", "benchmark_ticker": "SPY",
            "prompt_version": "v4", "experiment_start_date": "2026-04-08",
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
            "Executor": lambda: calls["order"].append("executor") or SimpleNamespace(
                broker_enabled=True, broker="fake", cycle_id="cyc", settings=settings),
            "CycleBarrier": lambda **k: calls["barrier"].append(sorted(k["expected_books"])),
            "rotation_tick": lambda *_: 0,
            "venue_book_keys": lambda keys, s: [k for k in keys if k in VENUE],
            "account_book_keys": lambda s, on=None: list(VENUE),
            "effective_mode": lambda mk, s=None: "broker_paper" if mk in VENUE else "paper",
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
            "run_shadow_check": lambda *a, **k: calls["order"].append("check") or v_rows,
            "run_one_model": lambda mk, *a, **k: calls["order"].append(f"run:{mk}") or calls[
                "models"].append((mk, k.get("eod_stops_suspended"))) or {"model_key": mk,
                                                                          "status": "OK"},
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
    """account_book_keys raising on its first call, the one (V) makes, and
    answering normally after (the reconciliation asks it again later)."""
    seen = {"n": 0}

    def f(s, on=None):
        seen["n"] += 1
        if seen["n"] == 1:
            raise RuntimeError("cannot list books")
        return list(VENUE)
    return f


def test_enforced_check_that_cannot_start_fails_the_tick(tick):
    with pytest.raises(RuntimeError, match="cannot list books"):
        tick(INTRADAY, "intraday", [], True, overrides={"account_book_keys": _first_call_fails()})


def test_shadow_check_that_cannot_start_costs_nothing(tick):
    rc, calls = tick(INTRADAY, "intraday", [], None,
                     overrides={"account_book_keys": _first_call_fails()})
    assert rc == 0 and sorted(mk for mk, _ in calls["models"]) == list(BOOKS)
    assert calls["withholds"] == []


def test_a_check_that_cannot_start_fails_before_any_possible_order(tick):
    """H-RES-133 section 1.2 item 2: the failure comes before the book's first
    possible order, the pre-prompt stop sweep inside run_one_model. Under
    enforcement nothing after the check runs: no Executor is built and no
    book's run starts. The control shows the same instruments do see the
    Executor and every book's run when the check starts."""
    seen = []

    def fail_first(s, on=None):
        seen.append("account_book_keys")
        raise RuntimeError("cannot list books")

    def executor():
        seen.append("executor")
        return SimpleNamespace(broker_enabled=True, broker="fake", cycle_id="cyc", settings={})

    def one_model(mk, *a, **k):
        seen.append(f"run:{mk}")
        return {"model_key": mk, "status": "OK"}

    with pytest.raises(RuntimeError, match="cannot list books"):
        tick(INTRADAY, "intraday", [], True, overrides={
            "account_book_keys": fail_first, "Executor": executor, "run_one_model": one_model})
    assert seen == ["account_book_keys"]                 # no Executor, no book run, no stop sweep

    seen.clear()
    rc, calls = tick(INTRADAY, "intraday", [], True)     # control: the same tick, check starts
    assert rc == 0
    assert calls["order"][:2] == ["check", "executor"]
    assert sorted(o for o in calls["order"] if o.startswith("run:")) == [f"run:{b}" for b in BOOKS]


def test_the_check_precedes_the_stop_sweep_in_the_source():
    """By file and line: in src/pipeline.py, run_pipeline calls the check before
    it builds the Executor and before the model loop that calls run_one_model;
    run_one_model's first possible order is _position_stop_sweep."""
    import inspect
    src = inspect.getsource(pipeline.run_pipeline)
    check = src.index("_vbooks = account_book_keys(")
    reraise = src.index("raise", src.index("if _v_enforced:"))
    assert check < reraise < src.index("executor = Executor()") < src.index("run_one_model(")
    one = inspect.getsource(pipeline.run_one_model)
    first_order = one.index("_position_stop_sweep(")
    for order_path in ("force_liquidate", "executor.execute", "submit_order", ".execute("):
        assert order_path not in one[:first_order], order_path


def _withhold_rows(trades, book, month="2026-11"):
    p = trades / f"{book}_{month}.jsonl"
    if not p.exists():
        return []
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def test_an_intraday_withhold_writes_one_row_per_withheld_book_for_the_slot(tick):
    rows = _rows({b: vc.TICK_WITHHELD_BOOKS_DIVERGED for b in VENUE}, enforced=True)
    rc, calls = tick(INTRADAY, "intraday", rows, True)
    assert rc == 0
    for b in VENUE:
        (r,) = _withhold_rows(calls["trades_dir"], b)
        assert (r["record_class"], r["admin_class"], r["withhold_class"], r["slot_id"],
                r["scope"], r["guard"]) == ("ADMINISTRATIVE", vc.TICK_WITHHELD_BOOKS_DIVERGED,
                                            vc.TICK_WITHHELD_BOOKS_DIVERGED, "2026-11-12T11:00",
                                            "intraday", "venue_check")
        assert r["cycle_id"] is None and r["executions"] == [] and r["api_success"] is None
    assert _withhold_rows(calls["trades_dir"], "paper_c") == []   # a paper book is never withheld


def test_an_eod_withhold_writes_the_row_too(tick):
    rows = _rows({"book_b": vc.BOOK_WITHHELD_UNACCOUNTED_ORDERS}, enforced=True)
    rc, calls = tick(EOD, "end-of-day", rows, True)
    (r,) = _withhold_rows(calls["trades_dir"], "book_b")
    assert (r["withhold_class"], r["slot_id"], r["scope"]) == (
        vc.BOOK_WITHHELD_UNACCOUNTED_ORDERS, "2026-11-12TEOD", "EOD")
    assert _withhold_rows(calls["trades_dir"], "book_a") == []


def test_shadow_writes_no_withhold_row(tick):
    rows = _rows({"book_a": vc.BOOK_WITHHELD_UNACCOUNTED_ORDERS}, enforced=False)
    rc, calls = tick(INTRADAY, "intraday", rows, None)
    assert all(_withhold_rows(calls["trades_dir"], b) == [] for b in BOOKS)


# ======================================================== the slot watcher

def _watch(tmp_path, withhold_slot=None, withhold_scope="intraday"):
    """One 11:00 slot on 2026-11-12: book_b and paper_c decided, book_a was
    withheld by (V) and has only its withhold row (or none)."""
    from datetime import date, time
    import src.cycle_watch as cw
    import src.logging.decision_log as decision_log
    trades = tmp_path / "watch_trades"
    trades.mkdir()
    fetched = "2026-11-12T16:00:03+00:00"                # 11:00 ET
    for b in ("book_b", "paper_c"):
        (trades / f"{b}_2026-11.jsonl").write_text(
            json.dumps({"fetch_started_at": fetched, "provider": "fake", "slot_id": "2026-11-12T11:00"})
            + "\n", encoding="utf-8")
    if withhold_slot is not None:
        old = decision_log.TRADES_DIR
        decision_log.TRADES_DIR = trades
        try:
            decision_log.log_admission_withhold_row(
                "book_a", datetime(2026, 11, 12, 11, 1, tzinfo=ET),
                withhold_class=vc.BOOK_WITHHELD_UNACCOUNTED_ORDERS, slot_id=withhold_slot,
                scope=withhold_scope, guard="venue_check", prompt_version="v4",
                execution_mode="broker_paper", inception_date="2026-04-08")
        finally:
            decision_log.TRADES_DIR = old
    events = cw.day_events(trades, list(BOOKS), date(2026, 11, 12), time(11, 30),
                           detected_by="test", admission_dir=tmp_path / "adm")
    return [e for e in events if e["slot_et"] == "11:00"]


def test_slot_watch_writes_no_completeness_row_for_a_withheld_book(tmp_path):
    assert _watch(tmp_path, withhold_slot="2026-11-12T11:00") == []


def test_slot_watch_control_without_the_row_the_book_is_missing(tmp_path):
    (ev,) = _watch(tmp_path)
    assert ev["kind"] == "PARTIAL_CYCLE" and "book_a" not in ev["books_with_record"]


@pytest.mark.parametrize("slot,scope", [("2026-11-12T10:30", "intraday"),   # another slot
                                        ("2026-11-12TEOD", "EOD")])          # the EOD pass
def test_a_withhold_row_counts_only_for_its_own_intraday_slot(tmp_path, slot, scope):
    (ev,) = _watch(tmp_path, withhold_slot=slot, withhold_scope=scope)
    assert ev["kind"] == "PARTIAL_CYCLE" and "book_a" not in ev["books_with_record"]
