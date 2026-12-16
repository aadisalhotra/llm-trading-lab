"""The 30% drawdown halt, and every alarm owed on a cycle's stops, whatever the
model's call does.

Defect (H-OPS-136, found 2026-12-15): run_one_model returned on any failed call
before it reached the drawdown check, the STOP UNPROTECTED alarm and the other
execution alarms, and the end-of-day pass never made the drawdown check. The
check also measured from inception; the rule, stated in the prompts, is 30% from
the running peak. The demonstrations are those of
drawdown_halt_defect_ruling_2026-12-15.md section 1.4, by number, with
demonstration 4 as replaced, and the one added, by h_res_88_rulings_2026-12-15.md.

They drive the real run_one_model, the real evaluate_portfolio_stop, the real
Executor and a real CycleBarrier. Only I/O and the venue are stubbed.
"""
from __future__ import annotations

import json
import logging
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

import src.pipeline as pipeline  # noqa: E402
from src.portfolio import portfolio as pf  # noqa: E402
from src.portfolio import risk  # noqa: E402
from src.portfolio.portfolio import Holding, IntradayState, Portfolio  # noqa: E402
from src.record_class import ADMIN_CLASS_DRAWDOWN_HALT, is_administrative_row  # noqa: E402
from test_barrier_failed_book import (BEHAVIOUR, CYCLE, FAILURE_CLASSES, RUN, VENUE,  # noqa: E402
                                      _barrier, _Harness, _released_promptly)
from test_broker_execution import FakeBroker, _executor  # noqa: E402
from src.execution.broker import BrokerAPIError  # noqa: E402

KO = 60.0                                  # the harness's one price
# Inception 2,000, and no higher peak unless a test sets one. KO at cost 65 is down 7.7%: no position stop in any of these.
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
            peak_value=spec.get("peak", 0.0), drawdown_trigger=spec.get("trigger"),
            halted=spec.get("halted", False),
            intraday=IntradayState(session_date="2026-12-07", runs_today=0))
        return books[k]
    sp = monkeypatch.setattr
    sp(pipeline, "load_portfolio", load)
    sp(pipeline, "evaluate_portfolio_stop", risk.evaluate_portfolio_stop)
    sp(pipeline, "save_portfolio", lambda p: seen["saved"].append((p.model_key, p.halted)))
    sp(pipeline, "log_intraday_snapshot", lambda **k: seen["intraday"].append(k))
    sp(pipeline, "log_daily_snapshot", lambda *a, **k: seen["daily"].append(k.get("drawdown_trigger")))
    sp(pipeline, "eod_row_exists", lambda k, d: bool(seen["daily"]))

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
    d = row["drawdown_halt"]
    assert d["flatten_order_ids"] == [e["order_id"]] and d["flattened"] is True
    assert d["trigger"] == {"source": "intraday_cycle", "cycle_id": CYCLE, "date": "2026-12-07",
                            "valuation": pytest.approx(1300.0), "peak": 2000.0,
                            "line": pytest.approx(1400.0)}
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


VENUES = [pytest.param(False, id="paper"), pytest.param(True, id="venue")]


def _state_of(p) -> dict:
    """The book as the next run loads it: its halt state carried over."""
    h = p.holdings.get("KO")
    return dict(cash=p.cash, shares=h.shares if h else 0.0, cost=h.avg_cost if h else 0.0,
                peak=p.peak_value, trigger=p.drawdown_trigger, halted=p.halted)


@pytest.mark.parametrize("venue", VENUES)
@pytest.mark.parametrize("recovered", [False, True])
def test_4_a_trigger_at_the_close_is_recorded_and_the_next_tick_flattens(monkeypatch, venue,
                                                                        recovered):
    """As replaced: at or below the line at the end-of-day pass, the trigger is
    recorded and alerted; the next tick's first cycle flattens and halts before
    the call, even if the valuation has recovered overnight. Venue and paper
    books alike."""
    books_v = {"v_fail"} if venue else set()
    h, books, seen = _setup(monkeypatch, {"v_fail": ("ok", 0.0)}, BEYOND,
                            broker=_Broker() if venue else None, venue=books_v)
    _eod(h)
    p = books["v_fail"]
    assert not p.halted and p.holdings["KO"].shares == 20.0          # nothing sold at the close
    assert seen["order"] == [] and seen["admin"] == [] and h.events == []
    (t,) = seen["daily"]
    assert t == p.drawdown_trigger and t["source"] == "end_of_day_pass"
    assert t["valuation"] == pytest.approx(1300.0) and t["peak"] == 2000.0
    assert _critical(h) == ["drawdown_trigger"]

    state = _state_of(p)
    if recovered:
        state["cash"] = 1000.0                                       # 2,200: above its old peak
    h2, books2, seen2 = _setup(monkeypatch, {"v_fail": ("ok", 0.0)}, state,
                               broker=_Broker() if venue else None, venue=books_v)
    h2.run_all(["v_fail"], _barrier(books_v))
    q = books2["v_fail"]
    assert q.halted and q.holdings == {} and q.drawdown_trigger is None
    assert ("v_fail", "decision_call") not in h2.events and "v_fail" not in h2.rows
    (row,) = seen2["admin"]
    assert row["drawdown_halt"]["trigger"] == t                      # the close's own record


def test_4_the_trigger_is_evaluated_once_per_close(monkeypatch):
    """A second end-of-day pass, or one whose valuation aborted, evaluates nothing."""
    h, books, seen = _setup(monkeypatch, {"v_fail": ("ok", 0.0)}, BEYOND)
    _eod(h, valuation_ok=False)
    assert books["v_fail"].drawdown_trigger is None and _critical(h) == []
    seen["daily"].append(None)                                       # the day's row exists
    _eod(h)
    assert books["v_fail"].drawdown_trigger is None and _critical(h) == []


def test_4_a_withheld_end_of_day_pass_still_evaluates_because_it_places_no_order(monkeypatch):
    h, books, seen = _setup(monkeypatch, {"v_fail": ("ok", 0.0)}, BEYOND)
    _eod(h, broker_suspended="withheld")
    assert books["v_fail"].drawdown_trigger and seen["order"] == []


# ------------------------------------------ (added): trigger to flatten
TRIGGER = {"source": "end_of_day_pass", "cycle_id": "c0", "date": "2026-12-04",
           "valuation": 1300.0, "peak": 2000.0, "line": 1400.0}


@pytest.mark.parametrize("venue", VENUES)
def test_nothing_else_acts_between_the_trigger_and_the_flatten(monkeypatch, venue):
    """KO is also down 25%, so its position stop would fire. A later end-of-day
    pass does not run the sweep; the next tick's only orders are the flatten's."""
    state = dict(cash=100.0, shares=20.0, cost=80.0, trigger=TRIGGER)
    broker = _Broker() if venue else None
    h, books, seen = _setup(monkeypatch, {"v_fail": ("ok", 0.0)}, state, broker=broker,
                            venue={"v_fail"} if venue else set())
    _eod(h)
    assert seen["order"] == [] and books["v_fail"].holdings["KO"].shares == 20.0
    assert books["v_fail"].drawdown_trigger == TRIGGER and h.alerts == []
    h.run_all(["v_fail"], _barrier({"v_fail"} if venue else set()))
    assert seen["order"] == ["halt"] and books["v_fail"].halted
    assert [a["kind"] for a in h.alerts] == ["portfolio_halt"]
    assert ("v_fail", "decision_call") not in h.events and ("v_fail", "register") not in h.events


def test_a_flatten_the_venue_refuses_stays_due_and_is_retried(monkeypatch):
    """A halted book is skipped before its stop sweep, so a book that is not
    flat is not marked halted: it is paged, and the next tick flattens it."""
    refuse = _Broker(raise_error=BrokerAPIError("venue down"))
    h, books, seen = _setup(monkeypatch, {"v_fail": ("ok", 0.0)}, BEYOND, broker=refuse,
                            venue={"v_fail"})
    h.run_all(["v_fail"], _barrier({"v_fail"}))
    p = books["v_fail"]
    assert not p.halted and p.drawdown_trigger["source"] == "intraday_cycle"
    assert seen["admin"][0]["drawdown_halt"]["flattened"] is False
    assert "stop_unprotected" in _critical(h)
    h2, books2, _ = _setup(monkeypatch, {"v_fail": ("ok", 0.0)}, _state_of(p), broker=_Broker(),
                           venue={"v_fail"})
    h2.run_all(["v_fail"], _barrier({"v_fail"}))
    assert books2["v_fail"].halted and books2["v_fail"].holdings == {}


def test_a_book_halted_by_reconciliation_is_not_traded_and_is_paged(monkeypatch):
    h, books, seen = _setup(monkeypatch, {"v_fail": ("ok", 0.0)},
                            {**BEYOND, "trigger": TRIGGER, "halted": True})
    h.run_all(["v_fail"], _barrier(set()))
    assert seen["order"] == [] and books["v_fail"].drawdown_trigger == TRIGGER
    assert _critical(h) == ["drawdown_flatten_blocked"]


# ------------------------------------------------------- the running peak
def test_the_line_is_70_percent_of_the_running_peak_not_of_inception():
    def book(cash, peak=0.0):
        return Portfolio(model_key="b", cash=cash, inception_value=2000.0, peak_value=peak)
    assert risk.evaluate_portfolio_stop(book(2100.0, 3000.0), {}) == risk.STOP_BREACH  # at the line
    assert risk.evaluate_portfolio_stop(book(2100.01, 3000.0), {}) == risk.STOP_CLEAR
    assert risk.evaluate_portfolio_stop(book(1400.0), {}) == risk.STOP_BREACH          # peak = inception
    assert risk.evaluate_portfolio_stop(book(1400.01), {}) == risk.STOP_CLEAR
    assert risk.evaluate_portfolio_stop(book(1400.0, 1500.0), {}) == risk.STOP_BREACH  # never below inception


def test_every_check_raises_the_peak_and_a_stand_in_mark_never_does(monkeypatch):
    h, books, seen = _setup(monkeypatch, {"v_fail": "SCREEN_IDENTITY"},
                            dict(cash=1300.0, shares=20.0, cost=65.0))                 # 2,500
    h.run_all(["v_fail"], _barrier(set()))
    assert books["v_fail"].peak_value == pytest.approx(2500.0)
    _eod(h)
    assert books["v_fail"].peak_value == pytest.approx(2500.0)
    p = Portfolio(model_key="b", cash=100.0, inception_value=2000.0,
                  holdings={"KO": Holding("KO", 100.0, 90.0)})
    p.note_valuation({})                                              # KO unpriced: 9,100 at cost
    assert p.running_peak() == 2000.0


def test_the_peak_and_the_trigger_survive_the_state_file(monkeypatch, tmp_path):
    monkeypatch.setattr(pf, "STATE_DIR", tmp_path / "state")
    monkeypatch.setattr(pf, "INTRADAY_DIR", tmp_path / "none")
    p = Portfolio(model_key="claude", cash=1300.0, inception_value=2000.0,
                  inception_date="2026-12-07", inception_epoch=pf.effective_mode("claude"),
                  peak_value=2345.6, drawdown_trigger=TRIGGER)
    pf.save_portfolio(p)
    q = pf.load_portfolio("claude")
    assert q.peak_value == 2345.6 and q.drawdown_trigger == TRIGGER
    q.drawdown_trigger = None
    pf.save_portfolio(q)
    assert "drawdown_trigger" not in (tmp_path / "state" / "claude.json").read_text()


def test_a_book_older_than_the_field_takes_its_peak_from_its_own_epochs_rows(monkeypatch, tmp_path):
    monkeypatch.setattr(pf, "INTRADAY_DIR", tmp_path)

    def day(d, *rows):
        (tmp_path / f"claude_{d}.jsonl").write_text(
            "".join(json.dumps({"total_value": v, "cumulative_return": v / i - 1.0}) + "\n"
                    for v, i in rows), encoding="utf-8")
    day("2026-12-04", (9000.0, 2000.0))                               # before this inception
    day("2026-12-07", (118000.0, 100000.0), (2010.0, 2000.0))         # another epoch, same day
    day("2026-12-08", (2100.0, 2000.0), (1990.0, 2000.0))
    with open(tmp_path / "claude_2026-12-08.jsonl", "a", encoding="utf-8") as f:
        f.write("{torn\n")
    (tmp_path / "claude_opus_2026-12-08.jsonl").write_text(
        json.dumps({"total_value": 5000.0, "cumulative_return": 1.5}) + "\n")  # another book
    assert pf.peak_from_record("claude", "2026-12-07", 2000.0) == 2100.0
    assert pf.peak_from_record("gpt", "2026-12-07", 2000.0) == 2000.0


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


# ------------------------------- the alarms a failed call used to skip (§4)
@pytest.mark.parametrize("behaviour", [("ok", 0.0)] + EVERY_FAILURE)
def test_stop_unprotected_is_raised_whatever_the_call_did(monkeypatch, behaviour):
    """KO is down 25% in a book above its line; the venue refuses the stop's sale."""
    refuse = _Broker(raise_error=BrokerAPIError("venue down"))
    h, books, seen = _setup(monkeypatch, {"v_fail": behaviour},
                            dict(cash=1400.0, shares=5.0, cost=80.0), broker=refuse,
                            venue={"v_fail"})
    h.run_all(["v_fail"], _barrier({"v_fail"}))
    assert books["v_fail"].holdings["KO"].shares == 5.0
    assert _critical(h).count("stop_unprotected") == 1


def test_the_other_execution_alarms_and_the_trade_count_run_on_a_failed_call(monkeypatch):
    h, books, seen = _setup(monkeypatch, {"v_fail": "API_ERROR"},
                            dict(cash=1400.0, shares=5.0, cost=80.0))
    ran = []
    monkeypatch.setattr(pipeline, "alarm_unclassified_skips",
                        lambda k, r, *a, **kw: ran.append(("skips", len(r))))
    monkeypatch.setattr(pipeline, "alarm_fill_overruns",
                        lambda k, r, *a, **kw: ran.append(("overruns", len(r))))
    h.run_all(["v_fail"], _barrier(set()))
    assert ran == [("skips", 1), ("overruns", 1)]
    assert books["v_fail"].intraday.trades_executed_today == 1
    assert seen["intraday"][0]["trades_executed_this_run"] == 1


def test_nothing_owed_on_the_stops_sits_only_after_the_failed_calls_return():
    """Closes the class: whatever the successful path still runs on executions
    after its validator, the failed path runs on its forced results."""
    src = (ROOT / "src/pipeline.py").read_text(encoding="utf-8")
    one = src[src.index("def run_one_model("):src.index("def _eod_skip_reason(")]
    i = one.index("    if not decision_result.success:")
    j = one.index('"status": "API_FAIL"')
    failed, after = one[i:j], one[j:]
    for call in ("_alarm_executions(", "_count_trades("):
        assert call in failed and call in after
    for name in ("alarm_unclassified_skips(", "alarm_fill_overruns(", "stop_unprotected",
                 "evaluate_portfolio_stop(", "_check_drawdown("):
        assert name not in after, name


# ------------------------------------------------------------- the order
def test_the_check_sits_between_the_sweep_and_the_first_model_call():
    src = (ROOT / "src/pipeline.py").read_text(encoding="utf-8")
    one = src[src.index("def run_one_model("):src.index("def _eod_skip_reason(")]
    sweep, check = one.index("_position_stop_sweep("), one.index("_check_drawdown(")
    assert sweep < check < one.index("adapter.generate_raw(") < one.index("adapter.generate_decision(")


def test_an_unrecorded_halt_row_is_critical_and_the_book_is_still_saved(monkeypatch):
    h, books, seen = _setup(monkeypatch, {"v_fail": "SCREEN_IDENTITY"}, BEYOND)
    monkeypatch.setattr(pipeline, "log_administrative_row", lambda *a, **k: 1 / 0)
    h.run_all(["v_fail"], _barrier(set()))
    assert seen["saved"] == [("v_fail", True)] and "halt_row_error" in _critical(h)
