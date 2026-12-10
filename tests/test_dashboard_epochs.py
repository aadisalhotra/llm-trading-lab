"""The dashboard lane of 2026-12-10 (dashboard_lane_scope_ruling_2026-12-09.md).

Covered, on synthetic records through the real functions of src/dashboard/epochs.py
and build_data._compute_trade_analytics:
  * groups read from configuration (section 1 item 1);
  * the SPY anchor: the first admitted tick, a ledger pin where one exists, and
    alpha None until an anchored epoch has its first close (section 1 item 4);
  * one table per group and epoch, ranked within, DeepSeek never ranked;
  * closed epochs from the state archive, with endpoint and SPY over the same
    window; a never-public archive (the shakedown) is not shown (section 1 item 2);
  * pooled readers split by group and epoch (section 1 item 3);
  * the synthetic 2027-01-04 epoch (section 2 item 1): the validation epoch
    appears as closed, the live epoch gets its own table, SPY row and anchor
    rule, and its SPY basis is labelled (section 2 item 2).
"""
from __future__ import annotations

import json

import pandas as pd
import pytest

from src.dashboard import build_data as bd
from src.dashboard import epochs as ep

PUBLIC_FROM = "2026-12-07T09:30:00-05:00"
SETTINGS = {
    "experiment_start_date": "2026-04-09",
    "phase_b_start_date": "2027-01-04",
    "capital_structure": {"live_cohort_book_count": 2, "live_cohort_keys": ["cb_a", "cb_b"]},
    "models": {
        "cb_a": {"inception_capital": "registered_book_capital", "public_from": PUBLIC_FROM, "display_name": "A"},
        "cb_b": {"inception_capital": "registered_book_capital", "public_from": PUBLIC_FROM, "display_name": "B"},
        "fb": {"inception_capital": "registered_book_capital", "display_name": "Fallback"},
        "ds": {"display_name": "DeepSeek"},
    },
}
PIN = ("2026-04-09", 680.4)

# SPY end-of-day closes across the validation month and into Phase B.
SPY = pd.DataFrame({"date_str": ["2026-12-07", "2026-12-08", "2026-12-31", "2027-01-04", "2027-01-05"],
                    "benchmark_value": [721.14, 725.0, 740.0, 752.0, 755.0]})


def row(key, cum, halted=False):
    return {"model_key": key, "cumulative_return": cum, "halted": halted, "last_api_success": True,
            "alpha_vs_spy": None, "current_value": 2000 * (1 + cum)}


def write_jsonl(path, rows):
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")


@pytest.fixture
def record(tmp_path, monkeypatch):
    """A committed record: intraday ticks, an archive with the validation epoch
    and a never-public shakedown, and end-of-day histories."""
    monkeypatch.setattr(ep, "_spy_inception_anchor", lambda: PIN)
    intraday = tmp_path / "intraday"
    intraday.mkdir()
    # 12-07: a pre-open row (never an anchor), then the 09:30 slot's tick.
    write_jsonl(intraday / "cb_a_2026-12-07.jsonl", [
        {"timestamp": "2026-12-07T09:05:00-05:00", "benchmark_value": 719.0},
        {"timestamp": "2026-12-07T09:32:27.347738-05:00", "benchmark_value": 722.695}])
    write_jsonl(intraday / "cb_b_2026-12-07.jsonl", [
        {"timestamp": "2026-12-07T10:02:00-05:00", "benchmark_value": 723.5}])
    write_jsonl(intraday / "cb_a_2027-01-04.jsonl", [
        {"timestamp": "2027-01-04T09:32:10-05:00", "benchmark_value": 750.0}])
    archive = tmp_path / "state_archive"
    for name, start, updated in (("validation_epoch_2026-12-31", "2026-12-07", "2026-12-31 22:08:00"),
                                 ("shakedown_2026-12-04", "2026-12-01", "2026-12-04 22:08:00")):
        (archive / name).mkdir(parents=True)
        for key in ("cb_a", "cb_b"):
            (archive / name / f"{key}.json").write_text(json.dumps(
                {"model_key": key, "inception_date": start, "inception_value": 2000.0,
                 "last_updated": updated}), encoding="utf-8")
    eod = {"cb_a": [("2026-12-31", 2100.0), ("2027-01-05", 2010.0)],
           "cb_b": [("2026-12-31", 1950.0), ("2027-01-05", 1990.0)]}
    monkeypatch.setattr(ep, "load_eod_history", lambda key: pd.DataFrame(
        {"date": pd.to_datetime([d for d, _ in eod.get(key, [])]),
         "total_value": [v for _, v in eod.get(key, [])]}))
    return intraday, archive


# ------------------------------------------------------------------ groups
def test_groups_are_read_from_configuration():
    assert [ep.book_group(k, SETTINGS) for k in ("cb_a", "cb_b", "fb", "ds")] == \
        ["confirmatory", "confirmatory", "fallback", "exploratory"]


# ------------------------------------------------------------------ anchor
def test_the_anchor_is_the_first_admitted_tick_not_a_pre_open_row(record):
    intraday, _ = record
    a = ep.epoch_spy_anchor("2026-12-07", intraday)
    assert a["benchmark_value"] == 722.695 and a["source"] == "intraday_first_tick"
    assert a["timestamp"].startswith("2026-12-07T09:32")


def test_a_ledger_pin_is_the_anchor_on_its_date(record):
    intraday, _ = record
    a = ep.epoch_spy_anchor("2026-04-09", intraday)
    assert a == {"date": "2026-04-09", "benchmark_value": 680.4, "timestamp": None,
                 "source": "ledger:spy_benchmark_anchor"}


def test_spy_is_bought_at_the_anchor_and_opens_with_the_inception_point(record):
    intraday, _ = record
    s = ep.anchored_spy("2026-12-07", 2000.0, ["cb_a"], SPY, SETTINGS, end="2026-12-08", intraday_dir=intraday)
    assert s["curve"][0] == {"date": "2026-12-07", "value": 2000.0, "benchmark": 722.695, "point": "inception"}
    # Day one no longer reads $2,000: the 12-07 close is measured from the anchor.
    assert s["curve"][1]["value"] == pytest.approx(2000.0 * 721.14 / 722.695)
    assert s["curve"][-1]["date"] == "2026-12-08"
    assert s["cumulative_return"] == pytest.approx(725.0 / 722.695 - 1.0)
    assert s["basis"] == "SPY, price only"


def test_alpha_is_none_until_the_anchored_epoch_has_its_first_close(record):
    intraday, _ = record
    before_close = SPY[SPY["date_str"] < "2027-01-04"]
    epochs = {"cb_a": ("2027-01-04", 2000.0), "cb_b": ("2027-01-04", 2000.0)}
    tables = ep.leaderboard_tables({"cb_a": row("cb_a", 0.01), "cb_b": row("cb_b", 0.0)}, epochs,
                                   SETTINGS, before_close, intraday)
    t = tables[0]
    assert t["spy"]["anchor"]["benchmark_value"] == 750.0          # the anchor exists from the first tick
    assert t["spy"]["cumulative_return"] is None and t["spy_row"] is None
    assert all(r["alpha_vs_spy"] is None for r in t["rows"])


def test_without_an_anchor_there_is_no_spy_return_and_no_alpha(tmp_path, monkeypatch):
    monkeypatch.setattr(ep, "_spy_inception_anchor", lambda: PIN)
    s = ep.anchored_spy("2026-12-07", 2000.0, ["cb_a"], SPY, SETTINGS, intraday_dir=tmp_path)
    assert s["anchor"] is None and s["curve"] == [] and s["cumulative_return"] is None


# ------------------------------------------------------------------ tables
def test_one_table_per_group_and_epoch_ranked_within_and_deepseek_unranked(record):
    intraday, _ = record
    epochs = {"cb_a": ("2026-12-07", 2000.0), "cb_b": ("2026-12-07", 2000.0),
              "fb": ("2026-12-07", 2000.0), "ds": ("2026-04-09", 100000.0)}
    rows = {"cb_a": row("cb_a", -0.01), "cb_b": row("cb_b", 0.02), "fb": row("fb", 0.05), "ds": row("ds", 0.25)}
    tables = ep.leaderboard_tables(rows, epochs, SETTINGS, SPY, intraday)
    assert [t["id"] for t in tables] == ["confirmatory:2026-12-07", "fallback:2026-12-07", "exploratory:2026-04-09"]
    conf, fall, expl = tables
    assert conf["heading"] == ("Confirmatory arms — validation month, broker paper "
                               "(not confirmatory data)")
    assert conf["label"] == "pilot" and fall["label"] == "pilot"
    assert [(r["model_key"], r["rank"]) for r in conf["rows"]] == [("cb_b", 1), ("cb_a", 2)]
    assert [(r["model_key"], r["rank"]) for r in fall["rows"]] == [("fb", 1)]      # never beside the arms
    assert expl["rows"][0]["rank"] is None and expl["ranked"] is False
    assert {r["cohort"] for r in conf["rows"]} == {"confirmatory"}
    spy_cum = 755.0 / 722.695 - 1.0          # a current epoch runs to the latest close
    assert conf["spy"]["cumulative_return"] == pytest.approx(spy_cum)
    assert conf["rows"][0]["alpha_vs_spy"] == pytest.approx(0.02 - spy_cum)
    # Each table's SPY row covers that table's window only.
    assert conf["spy_row"]["window_start"] == "2026-12-07" and expl["spy_row"]["window_start"] == "2026-04-09"
    # Rows are copies: the caller's rows (the legacy ranking) are untouched.
    assert "rank" not in rows["cb_b"] and rows["cb_b"]["alpha_vs_spy"] is None
    flat = ep.flatten_tables(tables)
    assert [r["model_key"] for r in flat] == ["cb_b", "cb_a", "spy_benchmark", "fb", "spy_benchmark",
                                              "ds", "spy_benchmark"]


# ------------------------------------------------------------------ the synthetic 2027-01-04 epoch
def test_the_2027_01_04_transition_changes_data_not_code(record):
    """Scope ruling section 2 item 1. After the launch the archive holds the
    validation epoch and the books' state files start on 2027-01-04."""
    intraday, archive = record
    closed = ep.closed_epochs(SETTINGS, SPY, archive, intraday)
    # The shakedown archive (never public) is not shown; the validation epoch is.
    assert [e["id"] for e in closed] == ["closed:2026-12-07..2026-12-31"]
    v = closed[0]
    assert v["status"] == "closed" and v["label"] == "pilot"
    assert v["epoch_start"] == "2026-12-07" and v["epoch_end"] == "2026-12-31"
    assert [(r["model_key"], r["rank"], r["endpoint_value"]) for r in v["rows"]] == \
        [("cb_a", 1, 2100.0), ("cb_b", 2, 1950.0)]
    # SPY over the same window, anchored the same way: 12-07 first tick to the 12-31 close.
    assert v["spy"]["anchor"]["benchmark_value"] == 722.695
    assert v["spy"]["curve"][-1]["date"] == "2026-12-31"
    assert v["spy"]["cumulative_return"] == pytest.approx(740.0 / 722.695 - 1.0)
    assert v["rows"][0]["alpha_vs_spy"] == pytest.approx(0.05 - (740.0 / 722.695 - 1.0))

    epochs = {"cb_a": ("2027-01-04", 2000.0), "cb_b": ("2027-01-04", 2000.0),
              "fb": ("2026-12-07", 2000.0), "ds": ("2026-04-09", 100000.0)}
    rows = {k: row(k, c) for k, c in (("cb_a", 0.005), ("cb_b", -0.005), ("fb", 0.0), ("ds", 0.3))}
    live = ep.leaderboard_tables(rows, epochs, SETTINGS, SPY, intraday)[0]
    assert live["id"] == "confirmatory:2027-01-04" and live["status"] == "current"
    assert live["label"] == "confirmatory" and live["heading"] == "Confirmatory arms — live (confirmatory)"
    # Its own anchor rule, read by code from its first session's record.
    assert live["spy"]["anchor"] == {"date": "2027-01-04", "benchmark_value": 750.0,
                                     "timestamp": "2027-01-04T09:32:10-05:00", "source": "intraday_first_tick"}
    assert live["spy"]["cumulative_return"] == pytest.approx(755.0 / 750.0 - 1.0)
    assert live["spy_row"]["window_start"] == "2027-01-04"
    # Phase B's registered benchmark is total return; until built, the label says so.
    assert live["spy"]["basis"] == "price only; the registered benchmark is total return"
    assert live["spy_row"]["basis"] == live["spy"]["basis"]


# ------------------------------------------------------------------ pooled readers
def test_analytics_read_only_the_current_epoch_and_only_the_groups_books(tmp_path, monkeypatch):
    trades = tmp_path / "trades"
    trades.mkdir()

    def rec(key, date, side, ticker, price, conf=7):
        return {"timestamp": f"{date}T10:00:00", "date": date, "model_key": key,
                "executions": [{"executed": True, "side": side, "ticker": ticker, "fill_price": price,
                                "decision": {"confidence": conf}}]}
    write_jsonl(trades / "cb_a_2026-12.jsonl", [rec("cb_a", "2026-12-04", "BUY", "AAA", 10.0),   # shakedown
                                               rec("cb_a", "2026-12-07", "BUY", "BBB", 10.0),
                                               rec("cb_a", "2026-12-08", "SELL", "BBB", 11.0)])
    write_jsonl(trades / "fb_2026-12.jsonl", [rec("fb", "2026-12-07", "BUY", "BBB", 10.0)])
    monkeypatch.setattr(bd, "TRADES_DIR", trades)
    since = {"cb_a": "2026-12-07", "fb": "2026-12-07"}
    trades_out, agreement, cal = bd._compute_trade_analytics(["cb_a"], [], since=since)
    assert [(t["ticker"], t["is_closed"]) for t in trades_out] == [("BBB", True)]   # 12-04 not read
    assert trades_out[0]["agreement"] == 1             # fb's holding of BBB is another group's
    assert cal["cb_a"]["total_trades"] == 1
    assert agreement["low_count"] == 1 and agreement["high_count"] == 0
