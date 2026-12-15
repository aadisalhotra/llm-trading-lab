"""The 30% drawdown halt runs on every cycle, whatever the model's call does.

Defect (H-OPS-136, found 2026-12-15): run_one_model returned on any failed call
before it reached the drawdown check, and the end-of-day pass never made it. The
rule is about the book's state, so the check now runs after the position-stop
sweep and before the call, and at the end-of-day pass. The demonstrations are
those of drawdown_halt_defect_ruling_2026-12-15.md section 1.4, by number.

They drive the real run_one_model, the real evaluate_portfolio_stop, the real
Executor and a real CycleBarrier. Only I/O and the venue are stubbed.
"""
from __future__ import annotations

import logging
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

import src.pipeline as pipeline  # noqa: E402
from src.analytics import execution_metrics  # noqa: E402
from src.portfolio import risk  # noqa: E402
from src.portfolio.portfolio import Holding, IntradayState, Portfolio  # noqa: E402
from src.record_class import (ADMIN_CLASS_DRAWDOWN_HALT, EOD_STOP_NOT_EXECUTABLE,  # noqa: E402
                              is_administrative_row)
from test_barrier_failed_book import (BEHAVIOUR, CYCLE, FAILURE_CLASSES, RUN, VENUE,  # noqa: E402
                                      _barrier, _Harness, _released_promptly)
from test_broker_execution import FakeBroker, _executor  # noqa: E402
from src.execution.broker import BrokerAPIError  # noqa: E402

KO = 60.0                                  # the harness's one price
# Inception 2,000. KO at cost 65 is down 7.7%: no position stop in any of these.
BEYOND = dict(cash=100.0, shares=20.0, cost=65.0)      # 1,300: down 35%
ABOVE = dict(cash=700.0, shares=20.0, cost=65.0)       # 1,900: down 5%
JUST_ABOVE = dict(cash=201.0, shares=20.0, cost=65.0)  # 1,401: down 29.95%
EVERY_FAILURE = FAILURE_CLASSES + ["SCREEN_IDENTITY"]


class _Broker(FakeBroker):
    """The fake venue, with the clock and order reads the EOD pass makes."""

    def __init__(self, *, is_open=True, **k):
        super().__init__(fill_price=KO, **k)
        self.is_open = is_open

    def _request(self, method, path, params=None, body=None):
        assert (method, path) == ("GET", "/v2/clock")
        return {"is_open": self.is_open, "timestamp": "t", "next_open": "n"}

    def get_order_by_client_id(self, oid):
        raise ConnectionError("not read in these cases")


def _setup(monkeypatch, behaviour, book, broker=None, venue=frozenset()):
    """The harness with the halt un-stubbed, one book's state set, and that
    book's exits routed to a real Executor. Returns (harness, portfolios, seen)."""
    h = _Harness(monkeypatch, behaviour, set(venue))
    seen = {"admin": [], "saved": [], "intraday": [], "daily": [], "order": []}
    books: dict[str, Portfolio] = {}

    def load(k):
        spec = book if k == "v_fail" else dict(cash=2000.0, shares=0.0, cost=0.0)
        books[k] = Portfolio(
            model_key=k, cash=spec["cash"], inception_value=2000.0, inception_date="2026-12-01",
            holdings=({"KO": Holding(ticker="KO", shares=spec["shares"], avg_cost=spec["cost"])}
                      if spec["shares"] else {}),
            intraday=IntradayState(session_date="2026-12-07", runs_today=0))
        return books[k]
    sp = monkeypatch.setattr
    sp(pipeline, "load_portfolio", load)
    sp(pipeline, "evaluate_portfolio_stop", risk.evaluate_portfolio_stop)
    sp(pipeline, "save_portfolio", lambda p: seen["saved"].append((p.model_key, p.halted)))
    sp(pipeline, "log_intraday_snapshot", lambda **k: seen["intraday"].append(k))
    sp(pipeline, "log_daily_snapshot", lambda *a, **k: seen["daily"].append(a[0]))

    def admin(model_key, run_date, **k):
        row = {"record_class": "ADMINISTRATIVE", "model_key": model_key, **k,
               **(k.get("extra") or {})}
        seen["admin"].append(row)
        return row
    sp(pipeline, "log_administrative_row", admin)

    real = _executor(broker or _Broker(), mode="broker_paper" if broker else "paper")
    real.cycle_id = CYCLE
    if broker is None:
        real.broker, real.venue_books = None, frozenset()     # a paper book

    def liquidate_all(portfolio, prices, run_date=None):
        seen["order"].append("halt")
        return real.liquidate_all(portfolio, prices, run_date=run_date)
    inner = h.executor.force_liquidate

    def force(portfolio, tickers, prices, reason="RISK_STOP", run_date=None):
        seen["order"].append("sweep")
        if portfolio.model_key == "v_fail":
            return real.force_liquidate(portfolio, tickers, prices, reason, run_date)
        return inner(portfolio, tickers, prices, reason, run_date)
    h.executor.liquidate_all = liquidate_all
    h.executor.force_liquidate = force
    h.executor.broker = real.broker if broker else None
    h.executor.on_venue = lambda k: broker is not None
    return h, books, seen


def _critical(h):
    return [a["kind"] for a in h.alerts if a["severity"] == "CRITICAL"]


# ------------------------------------------------------------------ (1)
def test_1_a_successful_call_halts_on_the_same_cycle_at_the_same_valuation(monkeypatch):
    """The regression: this test also passes on the code before the fix."""
    h, books, seen = _setup(monkeypatch, {"v_fail": ("ok", 0.0)}, BEYOND)
    h.run_all(["v_fail"], _barrier(set()))
    p = books["v_fail"]
    assert p.halted and p.holdings == {} and p.cash == pytest.approx(1300.0)
    assert _critical(h) == ["portfolio_halt"]


# -------------------------------------------------------------- (2) and (3)
@pytest.mark.parametrize("failure", EVERY_FAILURE)
def test_2_3_the_same_book_halts_whatever_its_call_would_have_done(monkeypatch, failure):
    """Identity mismatch on each leg, API error, timeout, deadline, parse
    failure, truncation, refusal, abnormal finish, incomplete stream, account
    state: the check precedes the call, so none can skip it."""
    h, books, seen = _setup(monkeypatch, {"v_fail": failure}, BEYOND)
    h.run_all(["v_fail"], _barrier(set()))
    assert books["v_fail"].halted and books["v_fail"].holdings == {}
    assert h.results["v_fail"]["status"] == "HALTED"
    assert seen["saved"] == [("v_fail", True)]
    (row,) = seen["admin"]
    assert row["admin_class"] == ADMIN_CLASS_DRAWDOWN_HALT and is_administrative_row(row)
    (e,) = row["executions"]
    assert e["executed"] and e["side"] == "SELL" and e["shares"] == 20.0
    assert e["decision_id"].endswith("-stop-KO")
    assert row["portfolio_snapshot_after"]["halted"] is True
    assert seen["intraday"][0]["trades_executed_this_run"] == 1


def test_the_failure_list_covers_every_registered_error_class():
    from src.adapters import base
    assert set(FAILURE_CLASSES) == {v for k, v in vars(base).items()
                                    if k.startswith("ERROR_CLASS_")}


# ------------------------------------------------------------------ (4)
def _eod(h, broker_suspended=None, valuation_ok=True):
    return pipeline.run_one_model(
        "v_fail", {"provider": "fake", "model": "v_fail"}, {}, {"KO": KO}, h.executor, RUN,
        pipeline.load_settings(), logging.getLogger("t"), is_eod=True,
        eod_valuation_ok=valuation_ok, eod_stops_suspended=broker_suspended)


def test_4_the_end_of_day_pass_halts_a_paper_book(monkeypatch):
    h, books, seen = _setup(monkeypatch, {"v_fail": ("ok", 0.0)}, BEYOND)
    _eod(h)
    assert books["v_fail"].halted and books["v_fail"].holdings == {}
    assert seen["saved"] == [("v_fail", True)] and seen["daily"] == ["v_fail"]
    (row,) = seen["admin"]
    assert row["admin_class"] == ADMIN_CLASS_DRAWDOWN_HALT
    assert "DRAWDOWN_HALT" in row["overall_reasoning"]
    assert h.events == []                                    # no model call at EOD


def test_4_a_closed_venue_leaves_the_book_unhalted_with_its_stops_and_the_open_halts_it(monkeypatch):
    """The venue refuses a sale after the close. The trigger is recorded and
    paged; the book is not marked halted, because a halted book is skipped
    before its stop sweep. The next tick, before the call, liquidates and halts."""
    closed = _Broker(is_open=False, raise_error=BrokerAPIError("market is closed"))
    h, books, seen = _setup(monkeypatch, {"v_fail": "SCREEN_IDENTITY"}, BEYOND, broker=closed,
                            venue={"v_fail"})
    _eod(h)
    p = books["v_fail"]
    assert not p.halted and p.holdings["KO"].shares == 20.0
    (row,) = seen["admin"]
    (e,) = row["executions"]
    assert e["constraint"] == EOD_STOP_NOT_EXECUTABLE and e["stop_unprotected"] is False
    assert execution_metrics.classify_admin_execution(e, row) == (
        f"ok:constraint_{EOD_STOP_NOT_EXECUTABLE}")
    assert "eod_stop_not_executable" in [a["kind"] for a in h.alerts]

    h2, books2, _ = _setup(monkeypatch, {"v_fail": "SCREEN_IDENTITY"}, BEYOND, broker=_Broker(),
                           venue={"v_fail"})
    h2.run_all(["v_fail"], _barrier({"v_fail"}))
    assert books2["v_fail"].halted and books2["v_fail"].holdings == {}


@pytest.mark.parametrize("kw", [{"broker_suspended": "duplicate"}, {"valuation_ok": False}])
def test_4_an_eod_pass_that_may_place_no_order_does_not_run_the_check(monkeypatch, kw):
    h, books, seen = _setup(monkeypatch, {"v_fail": ("ok", 0.0)}, BEYOND)
    _eod(h, **kw)
    assert not books["v_fail"].halted and seen["order"] == [] and seen["admin"] == []


# ------------------------------------------------------------------ (5)
def test_5_a_halting_book_is_not_called_and_does_not_hold_the_others(monkeypatch):
    broker = _Broker()
    slow = broker.await_terminal

    def await_terminal(order, deadline_seconds=None):
        time.sleep(1.5)                        # a slow exit must not hold the others
        return slow(order)
    broker.await_terminal = await_terminal
    h, books, seen = _setup(monkeypatch, {**BEHAVIOUR, "v_fail": ("ok", 0.0)}, BEYOND,
                            broker=broker, venue=VENUE)
    barrier = _barrier(VENUE)
    t0 = h.run_all(sorted(VENUE), barrier)
    _released_promptly(h, t0)
    assert ("v_fail", "decision_call") not in h.events and "v_fail" not in h.rows
    assert barrier.abstained() == frozenset({"v_fail"})
    assert [s["side"] for s in broker.submissions] == ["sell"]
    assert books["v_fail"].halted and not books["v_fast"].halted


# ------------------------------------------------------------------ (6)
@pytest.mark.parametrize("book", [ABOVE, JUST_ABOVE])
@pytest.mark.parametrize("behaviour", [("ok", 0.0)] + EVERY_FAILURE)
def test_6_a_book_above_its_line_runs_as_before(monkeypatch, book, behaviour):
    h, books, seen = _setup(monkeypatch, {"v_fail": behaviour}, book, venue={"v_fail"})
    h.run_all(["v_fail"], _barrier({"v_fail"}))
    p = books["v_fail"]
    assert not p.halted and p.holdings["KO"].shares == 20.0
    assert seen["order"] == [] and seen["admin"] == [] and "portfolio_halt" not in _critical(h)
    assert "v_fail" in h.rows                                # the ordinary decision row
    ok = behaviour == ("ok", 0.0)
    assert h.results["v_fail"]["status"] == ("OK" if ok else "API_FAIL")
    assert (("v_fail", "register") in h.events) is ok


# ------------------------------------------------------------------ (7)
@pytest.mark.parametrize("behaviour", [("ok", 0.0), "SCREEN_IDENTITY"])
def test_7_the_stop_sweep_still_runs_first_and_its_sales_are_recorded(monkeypatch, behaviour):
    """KO at cost 80 is down 25%: the 15% stop sells it, then the halt fires on
    the same valuation. One row holds the cycle's exits."""
    h, books, seen = _setup(monkeypatch, {"v_fail": behaviour},
                            dict(cash=100.0, shares=20.0, cost=80.0))
    h.run_all(["v_fail"], _barrier(set()))
    assert seen["order"] == ["sweep", "halt"]
    assert books["v_fail"].halted and books["v_fail"].cash == pytest.approx(1300.0)
    (row,) = seen["admin"]
    assert [(e["ticker"], e["order_id"]) for e in row["executions"]] == [("KO", "FORCED_POSITION_STOP")]
    assert [a["kind"] for a in h.alerts][:2] == ["position_stop", "portfolio_halt"]


def test_7_a_stop_above_the_line_sells_and_the_cycle_continues(monkeypatch):
    h, books, seen = _setup(monkeypatch, {"v_fail": "SCREEN_IDENTITY"},
                            dict(cash=1400.0, shares=5.0, cost=80.0))
    h.run_all(["v_fail"], _barrier(set()))
    assert seen["order"] == ["sweep"] and not books["v_fail"].halted
    assert len(h.rows["v_fail"]["execution_results"]) == 1


# ------------------------------------------------------------- the order
def test_the_check_sits_between_the_sweep_and_the_first_model_call():
    src = (ROOT / "src/pipeline.py").read_text(encoding="utf-8")
    one = src[src.index("def run_one_model("):src.index("def _eod_skip_reason(")]
    sweep, check = one.index("_position_stop_sweep("), one.index("_check_drawdown_halt(")
    assert sweep < check < one.index("adapter.generate_raw(") < one.index("adapter.generate_decision(")


def test_an_unrecorded_halt_row_is_critical_and_the_book_is_still_saved(monkeypatch):
    h, books, seen = _setup(monkeypatch, {"v_fail": "SCREEN_IDENTITY"}, BEYOND)
    monkeypatch.setattr(pipeline, "log_administrative_row", lambda *a, **k: 1 / 0)
    h.run_all(["v_fail"], _barrier(set()))
    assert seen["saved"] == [("v_fail", True)] and "halt_row_error" in _critical(h)
