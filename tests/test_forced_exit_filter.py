"""A forced exit is administrative on the venue as it is in the simulator.

eod_stop_record_and_evaluation_ruling.md section 2 (ruled 2026-11-17): T2.3's
censoring read only the simulator's FORCED_ order id, so every stop and halt
flatten the venue executed would have entered RQ2 and RQ3 as the model's own
choice. The demonstrations are those of h_res_90_rulings_2026-12-15.md section
3.3. The executions come from the real Executor on a fake venue and pass
through the real row writer, so the filter is checked against what is logged.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

from scripts.build_monthly_data_layer import _notable_events  # noqa: E402
from src.analytics import research_metrics as R  # noqa: E402
from src.analytics.intended_vs_expressed import session_row  # noqa: E402
from src.logging.decision_log import serialize_execution  # noqa: E402
from src.portfolio.portfolio import Holding, Portfolio  # noqa: E402
from src.record_class import forced_exit_reason  # noqa: E402
from test_broker_execution import FakeBroker, _executor  # noqa: E402

PRICES = {"AAPL": 80.0, "MSFT": 80.0}
VENUE_ID = re.compile(r"^grok-20261006T1430Z-\d+-a0$")


def _book(*tickers):
    return Portfolio(model_key="grok", cash=1000.0, inception_value=10_000.0,
                     inception_date="2026-12-07",
                     holdings={t: Holding(t, 10.0, 100.0) for t in tickers})


def _stop(mode="broker_paper", **broker):
    e = _executor(FakeBroker(fill_price=80.0, **broker), mode=mode)
    if mode == "paper":
        e.broker, e.venue_books = None, frozenset()
    (r,) = e.force_liquidate(_book("AAPL"), ["AAPL"], PRICES, "POSITION_STOP")
    return serialize_execution(r)


def _flatten():
    e = _executor(FakeBroker(fill_price=80.0))
    return [serialize_execution(r) for r in e.liquidate_all(_book("AAPL", "MSFT"), PRICES)]


def _model_sale(reasoning="Trimming a loser"):
    e = _executor(FakeBroker(fill_price=80.0))
    (r,) = e.execute_decisions(_book("AAPL"), [{"action": "SELL", "ticker": "AAPL",
                               "target_weight": 0.0, "confidence": 7, "reasoning": reasoning}], PRICES)
    return serialize_execution(r)


def _before_this_lane(e):
    return {k: v for k, v in e.items() if k != "administrative_reason"}


# ------------------------------------------------ recognised on the venue
@pytest.mark.parametrize("strip", [False, True], ids=["stamped", "rows already logged"])
def test_venue_stops_and_halt_flattens_are_forced_and_a_model_sale_is_not(strip):
    f = _before_this_lane if strip else (lambda e: e)
    stop, flatten, sale = f(_stop()), [f(e) for e in _flatten()], f(_model_sale())
    # All three carry the same form of venue order id: the id cannot tell them apart.
    assert all(VENUE_ID.match(e["order_id"]) and e["broker_order"] and e["executed"]
               for e in [stop, *flatten, sale])
    assert forced_exit_reason(stop) == "POSITION_STOP"
    assert [forced_exit_reason(e) for e in flatten] == ["PORTFOLIO_STOP"] * 2
    assert forced_exit_reason(sale) == ""
    assert [R._is_administrative(e) for e in [stop, *flatten, sale]] == [True, True, True, False]


def test_each_mark_is_enough_alone_and_an_unexecuted_stop_is_still_forced():
    stop = _before_this_lane(_stop())
    assert forced_exit_reason({**stop, "decision": {}}) == "FORCED"
    assert forced_exit_reason({"order_id": "FORCED_BOUNDARY_ADMIN"}) == "BOUNDARY_ADMIN"
    assert forced_exit_reason(_before_this_lane(_stop(fill_ratio=0.0))) == "POSITION_STOP"
    paper = _stop("paper")
    assert paper["order_id"] == "FORCED_POSITION_STOP" and forced_exit_reason(paper) == "POSITION_STOP"


def test_a_models_own_words_never_make_its_sale_a_forced_exit():
    sale = _model_sale("Forced liquidation: I must raise cash")
    assert sale["decision_id"].endswith("-d00") and forced_exit_reason(sale) == ""
    assert "administrative_reason" not in sale
    assert forced_exit_reason(None) == "" and forced_exit_reason({}) == ""


def test_reasoning_alone_never_marks_a_forced_exit():
    """h_res_93 section 1: only the executor's marks decide. A sale with no
    decision id, no stamp and no FORCED_ id is the model's, whatever it says."""
    stop = _before_this_lane(_stop())
    unmarked = {**stop, "decision_id": ""}
    assert unmarked["decision"]["reasoning"].startswith("Forced liquidation:")
    assert forced_exit_reason(unmarked) == ""
    assert forced_exit_reason({**unmarked, "administrative_reason": "POSITION_STOP"}) == "POSITION_STOP"


# ------------------------------------------------ what RQ2 and RQ3 then see
def _rec(date, execs, held=()):
    return {"date": date, "api_success": True, "timestamp": f"{date}T15:00:00",
            "executions": execs, "portfolio_after": {"total_value": 2000.0, "holdings": [
                {"ticker": t, "shares": 1.0, "unrealized_pl_pct": 0.05, "direction": "long"}
                for t in held]}}


def _buy(t):
    return {"ticker": t, "side": "BUY", "executed": True, "shares": 10.0, "fill_price": 100.0,
            "notional": 1000.0, "order_id": "grok-c-0-a0", "decision_id": "grok-c-d00",
            "decision": {"action": "BUY", "confidence": 8}}


@pytest.mark.parametrize("forced", [lambda: [_stop()], lambda: _flatten()[:1]], ids=["stop", "flatten"])
def test_a_venue_forced_exit_enters_neither_rq2_nor_rq3_and_a_venue_sale_enters_both(forced):
    opened = _rec("2026-12-07", [_buy("AAPL")], ["AAPL"])
    chosen = [opened, _rec("2026-12-08", [_model_sale()], ["KO"])]
    stopped = [opened, _rec("2026-12-08", forced(), ["KO"])]
    (event,) = R._replay_avg_cost(chosen, "long")
    assert (event["rg"], event["rl"], event["pg"]) == (0, 1, 1)
    (trade,) = R._closed_trades(chosen, "long")
    assert trade["entry_confidence"] == 8 and trade["profitable"] == 0
    assert list(R._replay_avg_cost(stopped, "long")) == []
    assert R._closed_trades(stopped, "long") == []
    # The exit still moves the replayed book: a later life of the name is scored.
    again = stopped + [_rec("2026-12-09", [_buy("AAPL")], ["AAPL"]), _rec("2026-12-10", [_model_sale()])]
    assert [t["entry_date"] for t in R._closed_trades(again, "long")] == ["2026-12-09"]


def test_the_intended_descriptor_and_the_monthly_layer_use_the_same_test():
    rec = _rec("2026-12-08", [_stop(), *_flatten()[:1], _model_sale()])
    row = session_row([rec])
    assert row["orders_expressed"] == 1
    ev = _notable_events({"grok": [rec]}, ["grok"], "2026-12-01", "2026-12-31")["grok"]
    assert [s["trigger"] for s in ev["stop_loss_triggers"]] == ["position_stop_loss", "drawdown_halt"]


def test_no_reader_tests_the_simulators_prefix_by_itself():
    """Closes the class. pipeline.py reads order ids to look orders up, not to classify."""
    hits = [p.relative_to(ROOT).as_posix() for d in ("src", "scripts") for p in (ROOT / d).rglob("*.py")
            if re.search(r"startswith\(\s*[\"']FORCED", p.read_text(encoding="utf-8"))]
    assert hits == ["src/pipeline.py"]


# ------------------------------------------- RQ5's pre-trade weights (H-RES-93 s2)
def _rq5_row(date, execs, held):
    return {"date": date, "timestamp": f"{date}T15:00:00", "api_success": True, "executions": execs,
            "portfolio_after": {"total_value": 2000.0, "holdings": [
                {"ticker": t, "shares": 10.0, "current_price": 100.0, "market_value": 1000.0}
                for t in held]}}


def _exit(ticker, **marks):
    return {"ticker": ticker, "side": "SELL", "executed": True, "shares": 10.0,
            "fill_price": 100.0, "notional": 1000.0, **marks}


@pytest.mark.parametrize("marks", [
    {"order_id": "b-c-1-a0", "decision_id": "b-c-stop-B", "administrative_reason": "POSITION_STOP"},
    {"order_id": "FORCED_POSITION_STOP"},
], ids=["venue_stop", "paper_stop"])
def test_rq5_pre_trade_weights_are_taken_after_the_cycles_forced_exits(marks):
    """The stop sold B before the call, so the prompt showed a book of A alone:
    nothing the model did changed concentration, and dHHI_trade is 0."""
    rows = [_rq5_row("2026-12-07", [], ["A", "B"]),
            _rq5_row("2026-12-08", [_exit("B", **marks)], ["A"])]
    (obs,) = R._rq5_trade_panel(rows, "2026-12-01")
    assert obs["dHHI_trade"] == pytest.approx(0.0)


def test_rq5_a_models_own_sale_is_the_trade():
    sale = _exit("B", order_id="b-c-1-a0", decision_id="b-c-d00",
                 decision={"reasoning": "Forced liquidation: I must raise cash"})
    rows = [_rq5_row("2026-12-07", [], ["A", "B"]), _rq5_row("2026-12-08", [sale], ["A"])]
    (obs,) = R._rq5_trade_panel(rows, "2026-12-01")
    assert obs["dHHI_trade"] == pytest.approx(0.5)          # 1.0 after, 0.5 before


def test_rq5_a_short_stop_is_netted_by_its_cover():
    rows = [_rq5_row("2026-12-07", [], ["A"]), _rq5_row("2026-12-08", [], ["A"])]
    rows[0]["portfolio_after"]["holdings"].append(
        {"ticker": "S", "shares": -10.0, "current_price": 100.0, "market_value": -1000.0})
    cover = {**_exit("S", order_id="b-c-1-a0", decision_id="b-c-stop-S",
                     administrative_reason="POSITION_STOP"), "side": "COVER"}
    rows[1]["executions"] = [cover]
    (obs,) = R._rq5_trade_panel(rows, "2026-12-01")
    assert obs["dHHI_trade"] == pytest.approx(0.0)
