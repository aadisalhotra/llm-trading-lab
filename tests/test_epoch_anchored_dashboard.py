"""Findings R2 and R3: the dashboard data is epoch-aware (h_res_24_rulings_2026-11-30.md section 4).

data/dashboard.json is committed to the public repository by every end-of-day
run. On 2026-11-30 it showed each venue book's equity curve running from about
$100,000 in April to about $2,000 (a 98% "loss" that is the 2026-11-06 epoch
boundary) and DeepSeek's gross P&L as $122,324 (measured against $2,000 for a
book incepted at $100,000).

Covered here, on a synthetic history that crosses an epoch boundary, through the
real canonical_perf_frame and book_epoch:
  * R2: the equity curve and the correlation matrix read the current epoch only;
  * R3: the cost tracker's P&L and cost are the epoch's, against its inception
    value; SPY is bought at each epoch's start with that epoch's inception
    value, the single SPY row and line follow the principal epoch, and every
    epoch gets its own SPY series.
"""
from __future__ import annotations

import pandas as pd
import pytest

from src.analytics import performance as perf
from src.dashboard import build_data as bd

SETTINGS = {"experiment_start_date": "2026-04-09", "models": {}}

# A venue book: paper epoch at ~100,000 to 11-05, re-incepted 11-06 at 2,000.
VENUE = [("2026-11-04", 101_000.0, 680.0), ("2026-11-05", 100_500.0, 682.0),
         ("2026-11-06", 2_010.0, 690.0), ("2026-11-09", 2_030.0, 693.45),
         ("2026-11-10", 1_990.0, 686.55)]
# DeepSeek: one paper epoch from 04-09 at 100,000.
PAPER = [("2026-11-04", 124_000.0, 680.0), ("2026-11-05", 124_100.0, 682.0),
         ("2026-11-06", 124_200.0, 690.0), ("2026-11-09", 124_324.0, 693.45),
         ("2026-11-10", 124_300.0, 686.55)]
HIST = {"claude": VENUE, "gpt": VENUE, "deepseek": PAPER}
EPOCH = {"claude": ("2026-11-06", 2000.0), "gpt": ("2026-11-06", 2000.0),
         "deepseek": ("2026-04-09", 100000.0)}


def frame(rows):
    return pd.DataFrame({"date": pd.to_datetime([r[0] for r in rows]),
                         "total_value": [r[1] for r in rows],
                         "benchmark_value": [r[2] for r in rows]})


@pytest.fixture
def books(monkeypatch):
    monkeypatch.setattr(perf, "load_eod_history", lambda key: frame(HIST[key]))
    monkeypatch.setattr(perf, "read_book_inception", lambda key: EPOCH[key])
    monkeypatch.setattr(bd, "load_eod_history", lambda key: frame(HIST[key]))


# ------------------------------------------------------------------- R2
def test_the_equity_curve_starts_at_the_books_epoch(books):
    curve = bd._equity_curve("claude", SETTINGS)
    assert [p["date"] for p in curve] == ["2026-11-06", "2026-11-09", "2026-11-10"]
    assert min(p["value"] for p in curve) > 1_000       # no $100,000 point, no 98% drop
    # A book in one long epoch keeps its whole history.
    assert len(bd._equity_curve("deepseek", SETTINGS)) == len(PAPER)


def test_correlation_never_reads_a_return_across_the_boundary(books, monkeypatch):
    seen = {}
    real = bd.canonical_perf_frame

    def recording(key, settings=None):
        df = real(key, settings)
        seen[key] = list(df["date"].dt.strftime("%Y-%m-%d"))
        return df

    monkeypatch.setattr(bd, "canonical_perf_frame", recording)
    bd._compute_correlation_matrix(["claude", "gpt"], SETTINGS)
    assert seen["claude"][0] == "2026-11-06" and "2026-11-05" not in seen["claude"]


# ------------------------------------------------------------------- R3
@pytest.fixture
def costs(monkeypatch):
    since_seen = {}

    def window(key, since=None):
        since_seen.setdefault(key, []).append(since)
        return {"cost_usd": 10.0 if since is not None else 50.0, "trades_executed": 4}

    monkeypatch.setattr(bd, "compute_api_cost_summary_window", window)
    return since_seen


def test_deepseeks_pnl_is_against_its_own_inception_value(books, costs):
    row = {r["model_key"]: r for r in bd._build_cost_tracker(["deepseek", "claude"], SETTINGS)}
    ds = row["deepseek"]
    # The 2026-11-30 defect: 124,324 - 2,000 = 122,324. Correct: 124,300 - 100,000.
    assert ds["gross_pnl_usd"] == 24_300.0
    assert ds["inception_value"] == 100_000.0 and ds["epoch_start"] == "2026-04-09"
    # A venue book's P&L is its epoch's, never across the boundary.
    assert row["claude"]["gross_pnl_usd"] == -10.0
    assert row["claude"]["epoch_start"] == "2026-11-06"


def test_net_pnl_takes_the_epochs_cost_and_lifetime_cost_stays(books, costs):
    row = {r["model_key"]: r for r in bd._build_cost_tracker(["claude"], SETTINGS)}["claude"]
    # The epoch window is opened at the epoch's start, 00:00 UTC.
    assert any(s is not None and s.strftime("%Y-%m-%d") == "2026-11-06" for s in costs["claude"])
    assert row["cost_epoch_usd"] == 10.0
    assert row["net_pnl_usd"] == -20.0                   # -10 P&L - 10 epoch cost
    assert row["cost_total_usd"] == 50.0                 # lifetime, unchanged


def test_spy_is_bought_at_the_epoch_start_with_its_inception_value(books, monkeypatch):
    spy = pd.DataFrame({"date_str": [r[0] for r in VENUE], "benchmark_value": [r[2] for r in VENUE]})
    monkeypatch.setattr(perf, "canonical_spy_series", lambda settings=None: spy)
    m = perf.compute_spy_benchmark_metrics(starting_capital=2000.0, settings=SETTINGS,
                                           since="2026-11-06")
    assert m["window_start"] == "2026-11-06" and m["days"] == 3
    assert m["cumulative_return"] == pytest.approx(686.55 / 690.0 - 1.0)
    assert m["current_value"] == pytest.approx(2000.0 * 686.55 / 690.0)
    # Without a window the row is the experiment's, as before.
    assert perf.compute_spy_benchmark_metrics(starting_capital=2000.0,
                                              settings=SETTINGS)["window_start"] == "2026-11-04"


def test_the_principal_epoch_is_the_one_most_books_share_and_a_tie_goes_later():
    assert bd._principal_epoch(EPOCH) == ("2026-11-06", 2000.0)
    tie = {"a": ("2026-11-06", 2000.0), "b": ("2026-12-07", 2000.0)}
    assert bd._principal_epoch(tie) == ("2026-12-07", 2000.0)
    assert bd._principal_epoch({}) is None


def test_every_epoch_gets_its_own_spy_series(tmp_path, monkeypatch):
    # Scope ruling 2026-12-09 section 1 item 4: each series is bought at its
    # epoch's anchor (the first admitted tick), not at the first date's close.
    from src.dashboard import epochs as ep
    spy = pd.DataFrame({"date_str": [r[0] for r in VENUE], "benchmark_value": [r[2] for r in VENUE]})
    monkeypatch.setattr(ep, "_spy_inception_anchor", lambda: ("2026-04-09", 680.0))
    (tmp_path / "claude_2026-11-06.jsonl").write_text(
        '{"timestamp": "2026-11-06T09:32:00-05:00", "benchmark_value": 688.0}\n', encoding="utf-8")
    settings = {**SETTINGS, "phase_b_start_date": "2027-01-04"}
    out = {e["epoch_start"]: e for e in ep.anchored_spy_benchmarks(EPOCH, spy, settings, intraday_dir=tmp_path)}
    assert set(out) == {"2026-04-09", "2026-11-06"}
    venue = out["2026-11-06"]
    assert venue["books"] == ["claude", "gpt"] and venue["inception_value"] == 2000.0
    assert venue["curve"][0] == {"date": "2026-11-06", "value": 2000.0, "benchmark": 688.0, "point": "inception"}
    assert venue["curve"][1]["value"] == pytest.approx(2000.0 * 690.0 / 688.0)
    assert venue["cumulative_return"] == pytest.approx(686.55 / 688.0 - 1.0)
    paper = out["2026-04-09"]
    assert paper["books"] == ["deepseek"] and paper["anchor"]["source"] == "ledger:spy_benchmark_anchor"
    assert paper["curve"][0]["value"] == pytest.approx(100_000.0)
