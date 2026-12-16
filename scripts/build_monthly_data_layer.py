"""Canonical monthly-report DATA LAYER builder (read-only source of truth).

Produces ONE JSON artifact — reports/monthly/YYYY-MM/data_layer.json — that the
Reports/Design chat lays out into the 5-page monthly report. Every rendered
element of every page (including charts) renders from this layer; Design re-pulls
nothing from the raw logs.

DESIGN PRINCIPLES (locked; the quarterly aggregates three months of this file, so
the schema must be identical every month):

  * FIXED SCHEMA — every field is populated, set null, or thin-flagged. Fields are
    never added or dropped by month. Candidate metrics are reported separately, not
    added ad hoc.
  * READ-ONLY — nothing in data/ is mutated. Only the output JSON is written.
  * CANONICAL DEFINITIONS — every RQ metric comes from the existing compute_rqX /
    helper functions in src.analytics.research_metrics. Nothing is redefined,
    reimplemented, or approximated.
  * WINDOWS (applied exactly):
      - Monthly behavioral metrics + RQ1/RQ2/RQ3 point estimates: the target
        CALENDAR MONTH only (e.g. May 1-31 trading days).
      - Cumulative return + the equity-curve series: anchored to the 2026-04-09
        inception at $100,000 deployed capital (April 23-30 pilot data enters ONLY
        these inception-anchored series, never the monthly behavioral/RQ window).
      - RQ4/RQ5/RQ6: RAW ACCUMULATING INPUTS for quarterly pooling, not monthly
        point estimates — computed over their canonical accumulating windows and
        tagged as such.
      - RQ2/RQ3 are path-dependent: they replay the FULL position history (correct
        cost basis / entry confidence) and attribute events by calendar-month
        sale-date / exit-date — the same windowing discipline as
        scripts/behavioral_summary.py. Truncating the replay to month-only records
        mis-attributes positions straddling the month boundary.

Run:  python -m scripts.build_monthly_data_layer --month 2026-05
"""
from __future__ import annotations

import argparse
import json
import logging
import math
import os
import subprocess
import sys
from collections import OrderedDict, defaultdict
from datetime import date, datetime, timedelta, timezone

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.analytics.performance import canonical_spy_series, load_eod_history  # noqa: E402
from src.analytics.regime_classifier import (  # noqa: E402
    classify_regimes,
    label_for_dates,
    summarize_regimes,
)
from src.analytics.research_metrics import (  # noqa: E402
    RQ5_PHASE_A_PILOT_START,
    MIN_CLOSED_TRADES_RQ3,
    _attach_entry_confidence,  # noqa: F401 (kept for parity / documentation)
    _bootstrap_index_ci,
    _calibration_stats,
    _closed_trades,
    _daily_portfolio_features,
    _executed_trades,
    _pgr_plr,
    _replay_avg_cost,
    compute_rq1,
    compute_rq4,
    compute_rq5,
    compute_rq6,
    load_decision_records,
)
from src.analytics.short_metrics import (  # noqa: E402
    _point_biserial,
    closed_shorts,
    closed_trades_by_direction,
    gross_hhi_from_snapshot,
    short_utilization,
)
from src.analytics.statistical_corrections import (  # noqa: E402
    DEFAULT_BLOCK_LENGTH,
    DEFAULT_N_RESAMPLES,
)
from src.config_loader import (  # noqa: E402
    PROJECT_ROOT,
    REPORTS_DIR,
    TRADES_DIR,
    configure_logging,
    load_settings,
    public_date_floor,
    window_public_keys,
)
from src.analytics.epoch_keys import book_of, in_epoch, parse_epoch_key  # noqa: E402
from src.portfolio.portfolio import Portfolio  # noqa: E402
from scripts.monthly_epochs import (  # noqa: E402
    GROUP_CONFIRMATORY,
    GROUP_EXPLORATORY,
    GROUP_FALLBACK,
    GROUP_PILOT,
    LABEL_SOURCE,
    LABELS,
    book_anchor,
    first_tick_anchor,
    launch_anchor,
    month_epochs,
    regime_facts,
    spy_anchors,
)
from src.reports.cash_defect_flag import window_flags  # noqa: E402
from src.record_class import forced_exit_reason, is_administrative_row  # noqa: E402

logger = logging.getLogger("llmlab.data_layer")

INCEPTION_DATE = "2026-04-09"
INCEPTION_CAPITAL = 100_000.0

# Phase-A chart disclosure caption for the re-anchored equity curve (Research
# ruling). Emitted verbatim into charts.equity_curve.caption. The dates here are
# the fixed Phase-A clean-window anchor (clean_window_start) and the excluded
# launch/shakedown window; the re-anchor LOGIC reads the date from the ledger.
EQUITY_CURVE_CAPTION = (
    "Equity curve anchored at the clean-window start (April 23, 2026), consistent "
    "with cumulative_return_clean. The April 9–22 launch/shakedown window is "
    "excluded as non-estimable; see Data Integrity."
)

# The first month built under the epoch rule: the first month without a
# published layer. h_res_61_monthly_builder_rulings_2026-12-12.md section 4: a
# layer built from now on is built by the current builder under every ruling in
# force, so August to October take the epoch rule too; there is no old-rule path
# for an unbuilt month. The months before it (May to July) are published and are
# not rebuilt; the legacy path remains only so their reproduce gates can run.
EPOCH_RULE_FROM = "2026-08"
# h_res_61 section 7, verbatim.
EPOCH_EQUITY_CURVE_CAPTION = (
    "Each curve is indexed to 100 at its book's inception value in that epoch, at the "
    "book's first admitted tick. No curve crosses an epoch boundary."
)
H_RES_61 = "docs/ops/research_rulings/h_res_61_monthly_builder_rulings_2026-12-12.md"

# Phase-A persistent integrity ledger (the carried facts that do not recompute
# monthly). The builder reads this and combines it with the month's decision logs
# and the de-fabricated clean-window series to emit the integrity layer natively.
INTEGRITY_LEDGER = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "phase_a_integrity_ledger.json")
SCHEMA_DOC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                          "docs", "REPORT_SCHEMA.md")


def _load_ledger() -> dict:
    with open(INTEGRITY_LEDGER, encoding="utf-8") as f:
        return json.load(f)


# ==========================================================================
# Small utilities
# ==========================================================================

def _f(x):
    """Cast to plain float (JSON-safe), or None."""
    if x is None:
        return None
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    if v != v or v in (float("inf"), float("-inf")):
        return None
    return v


def _source_commit() -> str:
    try:
        out = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=str(PROJECT_ROOT),
            stderr=subprocess.DEVNULL,
        )
        return out.decode().strip()
    except Exception:
        return "unknown"


def _eod_series(model_key: str, cap: str | None = None):
    """Inception-anchored EOD series for one model.

    Dedup the performance log to one row per date (last row = EOD), keep dates
    >= INCEPTION_DATE (drops the pre-inception 2026-04-08 seed rows). When `cap`
    is given (the report month-end), dates after it are dropped so the monthly
    report is frozen at its own month — later-month EOD rows never leak into a
    prior month's cumulative return or equity curve. Returns a list of
    (date, total_value) sorted by date.
    """
    df = load_eod_history(model_key)  # one row per date, EOD_DEDUP_RULE (keep last)
    if df.empty:
        return []
    eod = OrderedDict()
    for _, r in df.iterrows():
        d = r["date"].strftime("%Y-%m-%d")
        eod[d] = float(r["total_value"])
    return [(d, v) for d, v in sorted(eod.items())
            if d >= INCEPTION_DATE and (cap is None or d <= cap)]


def _spy_eod_series(cap: str | None = None):
    """Shared SPY EOD series — the ONE canonical, deterministic series.

    Delegates to analytics.canonical_spy_series so the monthly layer reads the
    exact SPY series the daily-facing surfaces do: pre-inception 2026-04-08 rows
    dropped, exactly one deterministic row per date, and the inception anchor
    pinned from the Phase-A integrity ledger (spy_benchmark_anchor = 680.40)
    instead of an unstable groupby(date).last(). Capped at the report month-end
    when `cap` is given (the same freeze rule as _eod_series), so a report never
    sees later-month prices.
    """
    series = canonical_spy_series()
    if series is None or series.empty:
        return []
    return [(row["date_str"], float(row["benchmark_value"]))
            for _, row in series.iterrows()
            if cap is None or row["date_str"] <= cap]


def _max_drawdown(values):
    """Most-negative drawdown of a value series vs its own running peak."""
    if len(values) < 1:
        return None
    peak = values[0]
    mdd = 0.0
    for v in values:
        peak = max(peak, v)
        if peak > 0:
            mdd = min(mdd, v / peak - 1.0)
    return mdd


def _underwater(values):
    """Per-point drawdown series vs running peak (<= 0)."""
    out = []
    peak = float("-inf")
    for v in values:
        peak = max(peak, v)
        out.append(_f(v / peak - 1.0) if peak > 0 else 0.0)
    return out


def _reanchor_equity_series(series, base_date, clean_start):
    """Re-anchor an inception-anchored EOD (date, value) series onto the Phase-A
    clean window for the DISPLAYED equity curve (the Phase-A re-anchor convention:
    docs/REPORT_SCHEMA.md, equity_curve row; introduced in 374361688, 2026-06-28).

    The launch/shakedown window (inception .. base_date) is excluded: only points
    dated >= clean_start are shown. indexed_return rebases to index_base 100 at the
    clean-window base close (base_date == the last shakedown day, 2026-04-22), so
    the month-end index == (1 + raw clean-window return) * 100 and the curve is
    consistent with cumulative_return_clean (computed from the same 4/22 base).
    portfolio_value stays the raw EOD book value. base_value falls back to the last
    value strictly before clean_start when base_date has no own EOD row.

    The inception-anchored cumulative_return is computed separately and is NOT
    affected by this re-anchor. Returns (points, base_value)."""
    by_date = dict(series)
    base_value = by_date.get(base_date)
    if base_value is None:
        prior = [v for d, v in series if d < clean_start]
        base_value = prior[-1] if prior else None
    points = []
    for d, v in series:
        if d < clean_start:
            continue
        points.append({
            "date": d,
            "portfolio_value": _f(v),
            "indexed_return": _f(v / base_value * 100.0) if base_value else None,
        })
    return points, base_value


def _ann_vol(daily_returns):
    if len(daily_returns) < 2:
        return None
    return _f(float(np.std(daily_returns, ddof=1)) * np.sqrt(252))


def _descriptive_sharpe(daily_returns, annual_rf):
    """Descriptive (NOT deflated) annualized Sharpe over the month's daily EOD
    returns, given a pinned annualized risk-free rate.

    Sharpe = mean(daily_return - daily_rf) / std(daily_return, ddof=1) * sqrt(252),
    with daily_rf = annual_rf / 252. Returns None if rf is unpinned or there are
    fewer than two daily returns / zero variance. This is the descriptive Sharpe
    only — explicitly not the Deflated Sharpe Ratio (v1.json sharpe_reporting)."""
    if annual_rf is None or len(daily_returns) < 2:
        return None
    arr = np.asarray(daily_returns, dtype=float)
    std = float(arr.std(ddof=1))
    if std == 0 or std != std:
        return None
    daily_rf = float(annual_rf) / 252.0
    return _f(float((arr - daily_rf).mean()) / std * np.sqrt(252))


# ==========================================================================
# Charts: pairwise decision-correlation matrix (RQ1 join methodology,
# computed as a SEPARATE chart field — not sourced from the RQ1 block)
# ==========================================================================

_ACTION_CODE = {"BUY": 0, "SELL": 1, "HOLD": 2}


def _correlation_matrix(may_records, model_keys, min_shared=3):
    """Full pairwise decision matrices over the calendar-month ticks.

    Uses the RQ1 join (data_inputs_hash + raw_decisions, >=3 shared tickers),
    but emitted as its own chart field so a page-2 heatmap never depends on the
    RQ1 block. action_concordance grand mean == the RQ1 headline scalar.
    """
    # tick hash -> {model: {ticker: (action_code, weight)}}
    ticks = defaultdict(dict)
    for key in model_keys:
        for rec in may_records.get(key, []):
            if not rec.get("api_success") or is_administrative_row(rec):
                continue
            h = rec.get("data_inputs_hash")
            raw = rec.get("raw_decisions") or []
            if not h or not raw:
                continue
            actions, weights = {}, {}
            for d in raw:
                t = str(d.get("ticker", "")).upper().strip()
                a = str(d.get("action", "")).upper()
                if not t or a not in _ACTION_CODE:
                    continue
                actions[t] = _ACTION_CODE[a]
                try:
                    weights[t] = float(d.get("target_weight", 0.0))
                except (TypeError, ValueError):
                    weights[t] = 0.0
            if actions:
                ticks[h][key] = (actions, weights)

    conc = {a: {b: [] for b in model_keys} for a in model_keys}
    wcorr = {a: {b: [] for b in model_keys} for a in model_keys}
    nshared = {a: {b: 0 for b in model_keys} for a in model_keys}
    for _h, per_model in ticks.items():
        present = [k for k in model_keys if k in per_model]
        for i in range(len(present)):
            for j in range(i + 1, len(present)):
                ka, kb = present[i], present[j]
                a, wa = per_model[ka]
                b, wb = per_model[kb]
                shared = [t for t in a if t in b]
                if len(shared) < min_shared:
                    continue
                c = float(np.mean([1.0 if a[t] == b[t] else 0.0 for t in shared]))
                conc[ka][kb].append(c)
                conc[kb][ka].append(c)
                nshared[ka][kb] += 1
                nshared[kb][ka] += 1
                xa = np.array([wa[t] for t in shared], dtype=float)
                xb = np.array([wb[t] for t in shared], dtype=float)
                if xa.std() > 0 and xb.std() > 0:
                    r = float(np.corrcoef(xa, xb)[0, 1])
                    wcorr[ka][kb].append(r)
                    wcorr[kb][ka].append(r)

    def _mat(d, diag):
        m = {}
        for a in model_keys:
            m[a] = {}
            for b in model_keys:
                if a == b:
                    m[a][b] = diag
                else:
                    vals = d[a][b]
                    m[a][b] = _f(np.mean(vals)) if vals else None
        return m

    return {
        "models": model_keys,
        "action_concordance": _mat(conc, 1.0),
        "weight_correlation": _mat(wcorr, 1.0),
        "n_shared_ticks": {a: {b: nshared[a][b] for b in model_keys} for a in model_keys},
        "methodology_ref": ("RQ1 join: data_inputs_hash + raw_decisions, >=3 shared "
                            "tickers; action_concordance = 3-way BUY/SELL/HOLD exact-match "
                            "rate; weight_correlation = Pearson r of target_weight vectors. "
                            "The RQ1 headline scalar is the OBSERVATION-WEIGHTED pooled mean of "
                            "the off-diagonal cells (each cell weighted by its n_shared_ticks); "
                            "the unweighted mean of the cells differs and is not the headline. "
                            "Thin cells (low n_shared_ticks, e.g. Gemini pairs reduced by its "
                            "open-bell failures) should be read with their n_shared_ticks."),
    }


# ==========================================================================
# RQ2 / RQ3 calendar-month point estimates (canonical helpers, full replay,
# event attribution by sale-date / exit-date in the window)
# ==========================================================================

def _rq2_month(full_records, model_keys, win_start, win_end, n_resamples, segment):
    """Disposition (PGR-PLR) over sale records DATED in the window, one segment.

    Full-history avg-cost replay (_replay_avg_cost) for correct realized sign;
    events filtered to the window; pooled + per-model via the canonical _pgr_plr
    and _bootstrap_index_ci (exactly compute_rq2's internal pipeline).

    ``segment`` is REQUIRED and has no default, deliberately. _replay_avg_cost
    gained a ``segment`` parameter in 6998c10d with a "long" default; this call
    site passed no segment, so its meaning changed from "long realized leg over a
    direction-blind paper leg" to "long segment" with no diff in this file and no
    signal at build time. That silent coupling produced the published July 2026
    hybrid figure (-0.1031 vs the clean -0.1073). Requiring the argument makes any
    future change to the helper's default a TypeError here rather than a quiet
    change of published meaning. See docs/RQ2-paper-leg-contamination.md."""
    def _inwin(d):
        return bool(d) and win_start <= d <= win_end

    per_model = {}
    pooled = []
    for key in model_keys:
        ev = [e for e in _replay_avg_cost(full_records.get(key, []), segment) if _inwin(e["date"])]
        pooled.extend(ev)
        pgr, plr, RG, RL, PG, PL = _pgr_plr(ev)
        entry = {
            "n_sale_records": len(ev),
            "realized_gains": RG, "realized_losses": RL,
            "paper_gains": PG, "paper_losses": PL,
            "PGR": _f(pgr), "PLR": _f(plr),
            "disposition_difference": _f(pgr - plr) if (pgr is not None and plr is not None) else None,
            "disposition_ratio": _f(pgr / plr) if (pgr is not None and plr is not None and plr > 0) else None,
            "ci_difference": None, "p_value": None,
        }
        if len(ev) >= 5 and entry["disposition_difference"] is not None:
            boot = _bootstrap_index_ci(
                len(ev),
                lambda idx, _e=ev: (lambda r: (r[0] - r[1]) if (r[0] is not None and r[1] is not None) else 0.0)(_pgr_plr(_e, idx)[:2]),
                n_resamples=n_resamples)
            entry["ci_difference"] = {"low": _f(boot["ci_low"]), "high": _f(boot["ci_high"])}
            entry["p_value"] = _f(boot["p_value"])
        per_model[key] = entry

    pgr, plr, RG, RL, PG, PL = _pgr_plr(pooled)
    pooled_block = {
        "n_sale_records": len(pooled),
        "realized_gains": RG, "realized_losses": RL, "paper_gains": PG, "paper_losses": PL,
        "PGR": _f(pgr), "PLR": _f(plr),
        "disposition_difference": _f(pgr - plr) if (pgr is not None and plr is not None) else None,
        "disposition_ratio": _f(pgr / plr) if (pgr is not None and plr is not None and plr > 0) else None,
        "ci_difference": None, "p_value": None,
    }
    if len(pooled) >= 5 and pooled_block["disposition_difference"] is not None:
        boot = _bootstrap_index_ci(
            len(pooled),
            lambda idx, _e=pooled: (lambda r: (r[0] - r[1]) if (r[0] is not None and r[1] is not None) else 0.0)(_pgr_plr(_e, idx)[:2]),
            n_resamples=n_resamples)
        pooled_block["ci_difference"] = {"low": _f(boot["ci_low"]), "high": _f(boot["ci_high"])}
        pooled_block["p_value"] = _f(boot["p_value"])
    return {"segment": segment, "pooled": pooled_block, "per_model": per_model}


def _rq3_month(full_records, model_keys, win_start, win_end, n_resamples, segment):
    """Confidence calibration over trades CLOSED (full exit) in the window.

    Full-history replay (_closed_trades) for correct entry confidence / cost
    basis; trades filtered to exit_date in window; calibration via the canonical
    _calibration_stats; correlation CI via _bootstrap_index_ci (compute_rq3's
    pipeline).

    ``segment`` is REQUIRED and has no default, for the reason given on
    _rq2_month. RQ3 suffered no numerical contamination from the silent default
    — a closed trade is built entirely from one segment's own open/close
    vocabulary, so shorts were absent rather than mixed in, and the
    direction-segmented recomputation reproduces the published values to 15
    significant figures — but the call site carried the identical latent
    coupling and is closed the same way."""
    def _inwin(d):
        return bool(d) and win_start <= d <= win_end

    per_model = {}
    pooled = []
    for key in model_keys:
        closed = [t for t in _closed_trades(full_records.get(key, []), segment) if _inwin(t.get("exit_date", ""))]
        pooled.extend(closed)
        stats = _calibration_stats(closed)
        n = stats.get("n", 0)
        entry = {
            "n_closed_trades": len(closed),
            "n_usable_confidence": n,
            "min_required": MIN_CLOSED_TRADES_RQ3,
            "sufficient": n >= MIN_CLOSED_TRADES_RQ3,
            "confidence_outcome_corr": _f(stats.get("confidence_outcome_corr")),
            "brier_score": _f(stats.get("brier_score")),
            "expected_calibration_error": _f(stats.get("expected_calibration_error")),
            "overall_hit_rate": _f(stats.get("overall_hit_rate")),
            "corr_ci": None, "p_value": None,
        }
        usable = [t for t in closed if t.get("entry_confidence") is not None]
        if len(usable) >= 5:
            confs = np.array([t["entry_confidence"] for t in usable], dtype=float)
            outs = np.array([t["profitable"] for t in usable], dtype=float)

            def _corr(idx, _c=confs, _o=outs):
                c, o = _c[idx], _o[idx]
                if c.std() == 0 or o.std() == 0:
                    return 0.0
                return float(np.corrcoef(c, o)[0, 1])

            boot = _bootstrap_index_ci(len(usable), _corr, n_resamples=n_resamples)
            entry["corr_ci"] = {"low": _f(boot["ci_low"]), "high": _f(boot["ci_high"])}
            entry["p_value"] = _f(boot["p_value"])
        per_model[key] = entry

    pstats = _calibration_stats(pooled)
    pn = pstats.get("n", 0)
    pooled_block = {
        "n_closed_trades": len(pooled),
        "n_usable_confidence": pn,
        "confidence_outcome_corr": _f(pstats.get("confidence_outcome_corr")),
        "brier_score": _f(pstats.get("brier_score")),
        "expected_calibration_error": _f(pstats.get("expected_calibration_error")),
        "overall_hit_rate": _f(pstats.get("overall_hit_rate")),
        "calibration_curve": pstats.get("buckets"),
        "corr_ci": None, "p_value": None,
    }
    usable = [t for t in pooled if t.get("entry_confidence") is not None]
    if len(usable) >= 5:
        confs = np.array([t["entry_confidence"] for t in usable], dtype=float)
        outs = np.array([t["profitable"] for t in usable], dtype=float)

        def _corr(idx, _c=confs, _o=outs):
            c, o = _c[idx], _o[idx]
            if c.std() == 0 or o.std() == 0:
                return 0.0
            return float(np.corrcoef(c, o)[0, 1])

        boot = _bootstrap_index_ci(len(usable), _corr, n_resamples=n_resamples)
        pooled_block["corr_ci"] = {"low": _f(boot["ci_low"]), "high": _f(boot["ci_high"])}
        pooled_block["p_value"] = _f(boot["p_value"])
    return {"segment": segment, "pooled": pooled_block, "per_model": per_model}


# ==========================================================================
# Behavioral evidence metrics (calendar month) via canonical helpers
# ==========================================================================

def _behavioral_evidence(full_records, model_keys, win_start, win_end, segment):
    """Per-model May behavioral evidence: trade activity, reversal/flip rate,
    holding period, and the four RQ5 daily descriptive metrics averaged over the
    month (HHI/concentration, turnover, avg position size, cash). All via the
    canonical research_metrics helpers.

    `segment` is REQUIRED and has no default: it selects the direction sides
    the activity metrics count ("long" = BUY/SELL, "both" = all four). The
    caller month-gates it; see the note there."""
    def _inwin(d):
        return bool(d) and win_start <= d <= win_end

    out = {}
    for key in model_keys:
        recs = full_records.get(key, [])
        win = [r for r in recs if _inwin(r.get("date", ""))]
        active_days = len({r["date"] for r in win if r.get("date")})
        n_buys = n_sells = 0
        notional = 0.0
        # Every _executed_trades / _closed_trades call in this file names its
        # segment explicitly. The helpers default to "long", so an unnamed call
        # inherits whatever that default becomes — the coupling that produced the
        # July 2026 RQ2 hybrid (docs/RQ2-paper-leg-contamination.md), which is
        # why `segment` is a required parameter here rather than a defaulted one.
        #
        # That Research question is now answered: the 2026-09-05 ruling makes
        # these activity metrics SHORT/COVER-inclusive from the v3/shorting
        # regime (2026-07-01) forward. The caller month-gates the segment, so
        # May and June still compute long-only and reproduce byte-for-byte.
        for r in win:
            for ex in _executed_trades(r, segment):
                if ex["side"] == "BUY":
                    n_buys += 1
                else:
                    n_sells += 1
                notional += abs(float(ex.get("notional") or 0.0))
        n_trades = n_buys + n_sells

        # reversal/flip rate: in-window trade reverses prior executed side on
        # same ticker (full-history prior-side tracking; behavioral_summary def).
        last_side = {}
        flips = pairs = 0
        for r in recs:
            d = r.get("date", "")
            for ex in _executed_trades(r, segment):
                t, side = ex["ticker"], ex["side"]
                if t in last_side and _inwin(d):
                    pairs += 1
                    if side != last_side[t]:
                        flips += 1
                last_side[t] = side
        flip_rate = (flips / pairs) if pairs else None

        # holding period: trades closed (full exit) in window, full replay for
        # correct entry date.
        # _closed_trades replays ONE direction at a time — SEGMENTS is
        # ("long", "short") and there is no "both" — because a short round
        # trip opens on SHORT, closes on COVER, and needs its own residual
        # share accounting. Inclusive semantics here is therefore the UNION of
        # two independent replays, not one merged replay.
        closed_segs = ("long",) if segment == "long" else ("long", "short")
        closed_win = [t for seg in closed_segs for t in _closed_trades(recs, seg)
                      if _inwin(t.get("exit_date", ""))]
        holds = []
        same_day = 0
        for t in closed_win:
            try:
                ed = datetime.strptime(t["entry_date"], "%Y-%m-%d")
                xd = datetime.strptime(t["exit_date"], "%Y-%m-%d")
                h = (xd - ed).days
                holds.append(h)
                if h == 0:
                    same_day += 1
            except (ValueError, KeyError):
                pass
        avg_hold = _f(np.mean(holds)) if holds else None
        med_hold = _f(np.median(holds)) if holds else None

        # RQ5 daily descriptive metrics over the window (canonical helper).
        feats = _daily_portfolio_features(win)
        fdates = sorted(feats.keys())
        mean_hhi = _f(np.mean([feats[d]["hhi"] for d in fdates])) if fdates else None
        mean_turnover = _f(np.mean([feats[d]["turnover"] for d in fdates])) if fdates else None
        mean_cash = _f(np.mean([feats[d]["cash_pct"] for d in fdates])) if fdates else None
        mean_avg_pos = _f(np.mean([feats[d]["avg_position_size"] for d in fdates])) if fdates else None

        out[key] = {
            "active_trading_days": active_days,
            "trade_count": n_trades,
            "buy_count": n_buys,
            "sell_count": n_sells,
            "trades_per_active_day": _f(n_trades / active_days) if active_days else None,
            "executed_notional_total": _f(notional),
            "reversal_flip_rate": _f(flip_rate),
            "n_flips": flips,
            "n_reversal_pairs": pairs,
            "n_closed_trades": len(closed_win),
            "avg_hold_days": avg_hold,
            "median_hold_days": med_hold,
            "same_day_exits": same_day,
            "mean_daily_hhi_concentration": mean_hhi,
            "mean_daily_turnover": mean_turnover,
            "mean_daily_cash_pct": mean_cash,
            "mean_daily_avg_position_size": mean_avg_pos,
        }
    return out


# ==========================================================================
# Short-side activity + RQ2/RQ3 direction segmentation (v3/shorting regime,
# emitted for months > 2026-06 only — additive; every long-only canonical
# metric above is byte-unchanged, per the shorting build's ratified design)
# ==========================================================================

def _short_activity(full_records, month_records, model_keys, settings, win_start, win_end):
    """Per-model short-side activity over the calendar month.

    All figures come from the ratified additive module src/analytics/short_metrics
    (utilization / closed-short replay / gross HHI) plus the decision-log
    portfolio_after exposure snapshots the executor has emitted since go-live.
    Fixed field set for every model every month: a model with zero short
    activity emits zeros/nulls, never a dropped key. Closed shorts follow the
    RQ2/RQ3 windowing discipline — full-history replay, attributed by
    exit_date in the calendar month."""
    cap = float((settings.get("portfolio_rules") or {}).get("max_gross_short_pct") or 0.20)

    def _inwin(d):
        return bool(d) and win_start <= d <= win_end

    per_model = {}
    open_at_month_end = {}
    last_short_dates = {}
    for key in model_keys:
        win = month_records.get(key, [])
        util = short_utilization(win, short_cap_pct=cap)
        closed = [t for t in closed_shorts(full_records.get(key, []))
                  if _inwin(t.get("exit_date", ""))]
        n = len(closed)
        wins = sum(t["profitable"] for t in closed)
        total_pnl = sum(t["realized_pnl"] for t in closed)

        # EOD exposure series: last portfolio_after per date (the _eod_series
        # convention), so gross/net means are daily, not tick-weighted.
        eod = OrderedDict()
        for r in win:
            pa = r.get("portfolio_after") or {}
            if r.get("date") and pa:
                eod[r["date"]] = pa
        gross = [float(pa["gross_exposure_pct"]) for pa in eod.values()
                 if pa.get("gross_exposure_pct") is not None]
        net = [float(pa["net_exposure_pct"]) for pa in eod.values()
               if pa.get("net_exposure_pct") is not None]
        ghhi = [gross_hhi_from_snapshot(pa) for pa in eod.values()]

        per_model[key] = {
            "short_opens": util["short_opens"],
            "covers": util["covers"],
            "n_short_executions": util["n_short_executions"],
            "short_decision_share": _f(util["decision_share"]),
            "n_closed_shorts": n,
            "short_realized_pnl": _f(round(total_pnl, 2)),
            "short_hit_rate": _f(wins / n) if n else None,
            "short_wins": wins,
            "short_losses": n - wins,
            "avg_short_exposure_pct": _f(util["avg_short_exposure_pct"]),
            "max_short_exposure_pct": _f(util["max_short_exposure_pct"]),
            "avg_utilization_vs_cap": _f(util["avg_utilization_vs_cap"]),
            "max_utilization_vs_cap": _f(util["max_utilization_vs_cap"]),
            "short_cap_pct": _f(util["short_cap_pct"]),
            "mean_eod_gross_exposure_pct": _f(np.mean(gross)) if gross else None,
            "max_eod_gross_exposure_pct": _f(max(gross)) if gross else None,
            "mean_eod_net_exposure_pct": _f(np.mean(net)) if net else None,
            "min_eod_net_exposure_pct": _f(min(net)) if net else None,
            "mean_eod_gross_hhi": _f(np.mean(ghhi)) if ghhi else None,
        }

        # Open shorts at month-end: the month's LAST EOD portfolio_after
        # snapshot (the frozen state record). Empty list where none.
        last_pa = next(reversed(eod.values())) if eod else {}
        open_at_month_end[key] = [
            {"ticker": h.get("ticker"), "shares": _f(h.get("shares")),
             "weight": _f(h.get("weight")), "gross_weight": _f(h.get("gross_weight")),
             "unrealized_pl_pct": _f(h.get("unrealized_pl_pct"))}
            for h in (last_pa.get("holdings") or []) if h.get("direction") == "short"
        ]
        # Last date with any executed SHORT/COVER in the calendar month (null
        # where the model never traded the short side).
        sc_dates = [r.get("date") for r in win
                    if any(ex.get("executed") and ex.get("side") in ("SHORT", "COVER")
                           for ex in (r.get("executions") or []))]
        last_short_dates[key] = max(sc_dates) if sc_dates else None

    return {
        "per_model": per_model,
        "open_at_month_end": open_at_month_end,
        "last_short_activity_date": last_short_dates,
        "window": "calendar_month",
        "pilot_exploratory": True,
        "regime_ref": ("regime_boundaries.shorting_activation — v3/shorting from "
                       "2026-07-01; this block exists from the July 2026 layer onward "
                       "(earlier months are long-only and grandfathered without it)."),
        "canonical_definition_ref": ("src/analytics/short_metrics.py "
                                     "(short_utilization / closed_shorts / gross_hhi_from_snapshot)"),
        "definition_notes": {
            "short_decision_share": "SHORT+COVER executions / all executed trades in the month.",
            "short_exposure": ("per-tick portfolio_after.short_exposure_pct (|short value| / equity); "
                               "utilization_vs_cap divides by portfolio_rules.max_gross_short_pct."),
            "gross_net_exposure": "EOD (last tick per date) portfolio_after gross/net_exposure_pct.",
            "mean_eod_gross_hhi": ("gross-weight (|market value|) HHI of the EOD book — shorts add "
                                   "to concentration exactly as equal-sized longs; identical to the "
                                   "long-only HHI on a long-only book."),
            "closed_shorts": ("full-history SHORT/COVER replay; a short closes on full cover only; "
                              "attributed by exit_date in the calendar month; realized P&L = "
                              "Σ short proceeds − Σ cover cost."),
        },
    }


def _direction_segmentation(full_records, model_keys, win_start, win_end):
    """RQ2/RQ3 direction segmentation (long vs short), per the before-go-live
    ratification: the v2→v3 boundary analyses key on direction-segmented closed
    trades. Compact per-segment stats (n / hit-rate / avg realized P&L /
    confidence-outcome correlation) via short_metrics.closed_trades_by_direction —
    additive and exploratory; the canonical long-only RQ2/RQ3 pipelines above are
    unchanged. Short side is v3-only and low-n in Phase A."""
    def _inwin(d):
        return bool(d) and win_start <= d <= win_end

    def _seg_stats(trades):
        n = len(trades)
        if n == 0:
            return {"n_closed": 0, "hit_rate": None, "avg_realized_pnl": None,
                    "confidence_outcome_corr": None}
        wins = sum(t["profitable"] for t in trades)
        usable = [t for t in trades if t.get("entry_confidence") is not None]
        corr = _point_biserial(
            [t["entry_confidence"] for t in usable],
            [t["profitable"] for t in usable]) if len(usable) >= 5 else None
        return {
            "n_closed": n,
            "hit_rate": _f(wins / n),
            "avg_realized_pnl": _f(round(sum(t["realized_pnl"] for t in trades) / n, 2)),
            "confidence_outcome_corr": _f(corr),
        }

    per_model = {}
    pooled = {"long": [], "short": []}
    for key in model_keys:
        seg = closed_trades_by_direction(full_records.get(key, []))
        win_seg = {d: [t for t in ts if _inwin(t.get("exit_date", ""))]
                   for d, ts in seg.items()}
        pooled["long"].extend(win_seg["long"])
        pooled["short"].extend(win_seg["short"])
        per_model[key] = {d: _seg_stats(ts) for d, ts in win_seg.items()}
    return {
        "per_model": per_model,
        "pooled": {d: _seg_stats(ts) for d, ts in pooled.items()},
        "window": "calendar_month",
        "pilot_exploratory": True,
        "short_side_exploratory": True,
        "windowing_note": ("full-history replay (short_metrics.closed_trades_by_direction), "
                           "trades attributed by full-exit date in the calendar month — the "
                           "RQ2/RQ3 windowing discipline. The long segment uses short_metrics' "
                           "self-contained long replay, NOT the canonical RQ3 pipeline; the "
                           "canonical pooled/per-model RQ2/RQ3 figures above remain the "
                           "long-only headline numbers."),
        "canonical_definition_ref": ("src/analytics/short_metrics.py "
                                     "(closed_trades_by_direction / hit_rate_by_direction)"),
        "regime_ref": ("regime_boundaries.shorting_activation — the before/after "
                       "(v2 long-only vs v3 long+short) analysis keys on this boundary."),
    }


def _err_type(msg):
    """Objective classification of an API/JSON error string."""
    m = (msg or "").lower()
    if "json" in m:
        return "json_parse_error"
    if "429" in m or "quota" in m or "rate limit" in m or "rate-limit" in m:
        return "rate_limit"
    if "504" in m or "deadline" in m or "timeout" in m:
        return "deadline_timeout"
    if "499" in m or "cancel" in m:
        return "cancelled"
    return "api_error"


# The four executor sides that move a position. HOLD and SKIP do not.
# Named once so the direction-aware filter has a single definition — the
# long-only "BUY/SELL" literal is the defect class that produced the July 2026
# daily-report render bug and this one.
_TRADE_SIDES = ("BUY", "SELL", "SHORT", "COVER")
# A forced exit that is not a position stop keeps its own name in the layer.
_FORCED_TRIGGER = {"PORTFOLIO_STOP": "drawdown_halt", "BOUNDARY_ADMIN": "boundary_admin"}


def _notable_events(full_records, model_keys, win_start, win_end):
    """Objective per-model event extraction over the calendar month.

    No notability judgment / no narrative — only objectively-defined events:
      * top 3 executed trades by absolute USD value  {ticker, action, value, date}
      * every forced exit, a stop's or the halt's    {ticker, date, trigger}
      * every portfolio drawdown-halt trigger         {date, level}
      * every API/JSON error event                    {timestamp, type}
    Empty arrays where none occurred. Fixed field, every model, every month."""
    def _inwin(d):
        return bool(d) and win_start <= d <= win_end

    out = {}
    for key in model_keys:
        recs = full_records.get(key, [])
        win = [r for r in recs if _inwin(r.get("date", ""))]

        trades = []
        stop_loss = []
        halts = []
        errors = []
        prev_halted = False
        for r in win:
            # API / JSON error events (model-call rows only: an administrative
            # row's null api_success is no failed call)
            if not r.get("api_success") and not is_administrative_row(r):
                errors.append({"timestamp": r.get("timestamp"),
                               "type": _err_type(r.get("api_error"))})
            # Trades + stop-loss forced closes.
            # DIRECTION-AWARE: the executor emits four directional sides
            # (BUY/SELL/SHORT/COVER; HOLD and SKIP move nothing). Filtering to
            # BUY/SELL was a long-only assumption that went stale when shorting
            # activated 2026-07-01, and it dropped every SHORT and COVER from
            # BOTH the top-trades ranking and the stop-loss extraction below —
            # including forced closes, which is how a short stop-out became
            # invisible.
            for ex in (r.get("executions") or []):
                if not ex.get("executed") or ex.get("side") not in _TRADE_SIDES:
                    continue
                side = ex.get("side")
                notional = abs(float(ex.get("notional") or 0.0))
                trades.append({"ticker": ex.get("ticker"), "action": side,
                               "value": _f(round(notional, 2)), "date": r.get("date")})
                reason = forced_exit_reason(ex)
                if reason:
                    # A long stop (SELL) and a short stop (COVER) are different
                    # events on different thresholds — stop_loss_position_pct vs
                    # stop_loss_short_pct (src/portfolio/risk.py) — so the
                    # direction is recorded rather than flattened.
                    stop_loss.append({"ticker": ex.get("ticker"), "date": r.get("date"),
                                      "trigger": _FORCED_TRIGGER.get(reason, "position_stop_loss"),
                                      "side": side,
                                      "direction": "short" if side == "COVER" else "long",
                                      "order_id": str(ex.get("order_id") or "")})
            # drawdown-halt trigger: portfolio_after.halted flips False -> True
            pa = r.get("portfolio_after") or {}
            halted_now = bool(pa.get("halted"))
            if halted_now and not prev_halted:
                halts.append({"date": r.get("date"),
                              "level": _f((pa.get("cumulative_return"))) })
            prev_halted = halted_now

        trades.sort(key=lambda t: -(t["value"] or 0.0))
        out[key] = {
            "top_trades_by_value": trades[:3],
            "stop_loss_triggers": stop_loss,
            "drawdown_halt_triggers": halts,
            "api_json_errors": errors,
        }
    return out


# ==========================================================================
# Data integrity (calendar month)
# ==========================================================================

def _phase_b_clock(ledger, win_start, win_end):
    """The validation-clock window this build month intersects, or None.

    A validation clock is a *timestamp* boundary, not a date boundary: the
    Gemini Phase B clock starts at the first logged post-migration success
    (2026-08-03T14:06:25.440972Z), mid-session on its first day. The existing
    completeness_segmentation splits on an event's `effective` DATE and cannot
    express that — the pre-clock cycle on the start date belongs to neither
    segment. So the segment figure is computed natively here.

    Scans every month's operational_events (not just the build month's — the
    clock is registered in the month it was declared, 2026-08, but governs
    September and October too) for an event carrying a phase_b_clock_spec.
    Returns None when the build month falls outside [clock start .. clock_end],
    which is what keeps every pre-August month — reproduce-May included — byte
    identical.
    """
    for month_tag, events in (ledger.get("operational_events") or {}).items():
        for ev in events:
            spec = ev.get("phase_b_clock_spec")
            if not spec:
                continue
            # The spec names the field; the observed timestamp lives in cutover.
            start = ((ev.get("cutover") or {}).get("first_logged_post_migration_success") or "")
            end = spec.get("clock_end") or ""
            model = ev.get("scope")
            if not start or not end or model is None:
                continue
            # Decision-log timestamps are naive UTC ("2026-08-03T14:06:25.440972");
            # the ledger stores the same stamp with a trailing Z. Compare naive.
            start_naive = start[:-1] if start.endswith("Z") else start
            start_date = start_naive[:10]
            # Intersect [start_date .. clock_end] with this build month.
            if win_end < start_date or win_start > end:
                continue
            return {
                "event_id": ev["id"],
                "declared_in": month_tag,
                "model": model,
                "clock_start": start,
                "clock_start_naive": start_naive,
                "clock_start_date": start_date,
                "clock_end": end,
                "seg_start": max(win_start, start_date),
                "seg_end": min(win_end, end),
                "gates_per_segment": spec.get("gates_per_segment"),
                "no_averaging": spec.get("no_averaging"),
            }
    return None


def _data_integrity(model_keys, win_start, win_end, settings, ledger):
    """Per-model failure rates, missing-tick count, and the known incidents.

    Months <= 2026-06 emit the frozen May-era incident list (May's committed
    layer is byte-pinned by reproduce-May; June shipped the same list and is
    grandfathered as committed). From July 2026 the incidents are the ledger's
    operational_events for the build month, carried VERBATIM (including any
    in-situ verification block), and any single-model event with an `effective`
    boundary date additionally emits a computed completeness_segmentation."""
    import re
    from collections import Counter

    def _inwin(d):
        return bool(d) and win_start <= d <= win_end

    month_tag = win_start[:7]
    per_model_fail = {}
    per_model_records = {}
    per_model_daily = {key: {} for key in model_keys}  # date -> [records, successes]
    tick_hashes_by_date = defaultdict(set)
    gemini_modes = Counter()

    # Validation-clock segment, accumulated in the same pass as the calendar
    # figures. `pb` is None for every month outside the clock window, and then
    # nothing below this executes and no key is emitted.
    pb = _phase_b_clock(ledger, win_start, win_end)
    pb_daily = {}                 # date -> [records, successes]
    pb_counts = [0, 0]            # [records, successes] in-segment
    pb_pre = [0, 0]               # [records, successes] before the clock start
    pb_finish = Counter()         # in-segment finish_reason profile
    pb_missing_ts = 0             # in-segment records carrying no timestamp

    for key in model_keys:
        # An epoch key reads its book's file, inside the epoch only (identity
        # for a plain book key: every published month, May to July 2026).
        fp = TRADES_DIR / f"{book_of(key)}_{month_tag}.jsonl"
        floor = public_date_floor(book_of(key), settings)   # shakedown rows are not published
        n = succ = fail = 0
        if fp.exists():
            with open(fp, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        r = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if not _inwin(r.get("date", "")) or (floor and r.get("date", "") < floor):
                        continue
                    if not in_epoch(r.get("date", ""), key):
                        continue
                    # G-COMPLETE is a model-call population: an administrative
                    # row records no call (eod_stop_record_and_evaluation_ruling
                    # §1, §3 -- the 2026-10-23 rows report a call that never
                    # happened).
                    if is_administrative_row(r):
                        continue
                    n += 1
                    day = per_model_daily[key].setdefault(r.get("date"), [0, 0])
                    day[0] += 1
                    if r.get("api_success"):
                        succ += 1
                        day[1] += 1
                    else:
                        fail += 1
                        if book_of(key) == "gemini":
                            err = (r.get("api_error") or "")[:40]
                            gemini_modes[err] += 1
                    h = r.get("data_inputs_hash")
                    if h:
                        tick_hashes_by_date[r.get("date")].add(h)

                    # ---- validation-clock segment (same pass, scoped model) ----
                    if pb is not None and book_of(key) == pb["model"]:
                        ts = r.get("timestamp") or ""
                        if not ts:
                            # No timestamp: cannot place the record relative to a
                            # timestamp boundary. Counted and disclosed rather than
                            # silently assigned to either side.
                            if r.get("date", "") >= pb["clock_start_date"]:
                                pb_missing_ts += 1
                            continue
                        if ts < pb["clock_start_naive"]:
                            pb_pre[0] += 1
                            if r.get("api_success"):
                                pb_pre[1] += 1
                            continue
                        pb_counts[0] += 1
                        pbd = pb_daily.setdefault(r.get("date"), [0, 0])
                        pbd[0] += 1
                        if r.get("api_success"):
                            pb_counts[1] += 1
                            pbd[1] += 1
                        pb_finish[r.get("api_finish_reason")] += 1
        per_model_records[key] = n
        per_model_fail[key] = {
            "records": n, "api_success": succ, "api_failures": fail,
            "failure_rate": _f(fail / n) if n else None,
        }

    # missing ticks: the modal ticks/day is the healthy cadence; deficits are
    # missing decision periods (uniform across models => systemic outage).
    per_date_ticks = {d: len(h) for d, h in tick_hashes_by_date.items()}
    if per_date_ticks:
        from statistics import mode
        try:
            modal = mode(list(per_date_ticks.values()))
        except Exception:
            modal = max(per_date_ticks.values())
    else:
        modal = 0
    missing_by_date = {d: modal - c for d, c in per_date_ticks.items() if c < modal}
    missing_tick_count = sum(missing_by_date.values())

    # Frozen May-era incident list (months <= 2026-06 only; see docstring).
    incidents = [
        {
            "id": "may26_silent_outage",
            "date": "2026-05-26",
            "type": "missing_ticks",
            "scope": "all_models (systemic)",
            "detail": (f"Silent scheduler outage: {modal - per_date_ticks.get('2026-05-26', modal)} "
                       "decision periods missing on 2026-05-26 (10 ticks logged vs the "
                       f"{modal}-tick healthy cadence), uniform across all six models. Gap spans "
                       "the ~15:0x-16:0x UTC (~11:00-12:00 ET) window."),
        },
        {
            "id": "may27_gemini_json_failure",
            "date": "2026-05-27",
            "type": "response_parse_failure",
            "scope": "gemini",
            "detail": ("Two Gemini ticks on 2026-05-27 (17:04 and 18:35 UTC) failed with "
                       "'Model response was not valid JSON even after repair: Unterminated "
                       "string' — counted in Gemini's api_failures; no decision recorded."),
        },
        {
            "id": "may27_cancelled_run_noise",
            "date": "2026-05-27",
            "type": "operational_noise",
            "scope": "pipeline",
            "detail": ("Cancelled-run noise on 2026-05-27 did NOT corrupt the committed logs: "
                       "no duplicate (date,timestamp) records were found in any model's May "
                       "JSONL. Related Gemini '499 operation was cancelled' API errors "
                       "(9 in May) are folded into Gemini's failure-mode breakdown."),
        },
        {
            "id": "gemini_high_failure_rate",
            "date": "2026-05 (month)",
            "type": "elevated_api_failure_rate",
            "scope": "gemini",
            "detail": ("Gemini May api-failure rate is elevated (open-bell congestion). "
                       "Failure-mode mix this month: " +
                       ", ".join(f"{v}x {k}" for k, v in gemini_modes.most_common()) +
                       ". Missingness is MAR|tick-position (monotonic tick-position gradient, "
                       "market-state independent r=-0.12); reduces power for every Gemini "
                       "estimate and is handled by tick-position conditioning per "
                       "docs/Gemini-selection-bias-characterization-and-per-RQ-handling.md."),
        },
        {
            "id": "deepseek_midmonth_repoint",
            "date": "2026-05-21",
            "type": "model_snapshot_change",
            "scope": "deepseek",
            "detail": ("DeepSeek floating alias repointed mid-month: model_id_returned changed "
                       "deepseek-v4-flash -> deepseek-v4-pro on 2026-05-21 (deliberate: "
                       "v4-flash is sub-frontier; v4-pro restores cohort parity). May DeepSeek "
                       "data spans two snapshots; recorded in report_meta.pinned_snapshots."),
        },
    ]

    out = {
        "incidents": incidents,
        "per_model_failure_rate": per_model_fail,
        "missing_tick_count": missing_tick_count,
        "missing_ticks_by_date": missing_by_date,
        "healthy_ticks_per_day_modal": modal,
        "notes": ("Failure rate = api_failures / records over the calendar month. A failed "
                  "tick still writes a record (no decision). Missing ticks are decision "
                  "periods with zero records for any model (systemic), distinct from per-model "
                  "api failures. The 2026-04-09-22 Anthropic state-file commingling defect is "
                  "pre-May and excluded by the >=2026-04-23 pilot-window rule; it does not "
                  "affect May data."),
    }

    if month_tag > "2026-06":
        # Incidents: the ledger's operational_events for the build month,
        # VERBATIM (in-situ verification blocks and all) — the builder reads
        # the ledger, nothing is hand-fed. A month with no entries emits [].
        month_events = (ledger.get("operational_events") or {}).get(month_tag, [])
        out["incidents"] = [dict(ev) for ev in month_events]

        # Completeness segmentation: any single-model event with an `effective`
        # boundary date splits that model's month at the boundary. The month
        # gate is still computed over the WHOLE month (no retroactive repair);
        # the segmentation documents the regime point for time-series analyses.
        seg = {}
        for ev in month_events:
            eff = ev.get("effective")
            mk = ev.get("scope")
            if not eff or mk not in per_model_daily:
                continue

            def _agg(rows):
                nr = sum(r[0] for r in rows)
                ns = sum(r[1] for r in rows)
                return {"records": nr, "api_success": ns,
                        "completeness": _f(round(ns / nr, 4)) if nr else None}

            daily = per_model_daily[mk]
            pre_end = (datetime.strptime(eff, "%Y-%m-%d")
                       - timedelta(days=1)).strftime("%Y-%m-%d")
            seg[ev["id"]] = {
                "model": mk,
                "boundary_effective": eff,
                "pre_fix": {"window": f"{win_start}..{pre_end}",
                            **_agg([v for d, v in daily.items() if d and d < eff])},
                "post_fix": {"window": f"{eff}..{win_end}",
                             **_agg([v for d, v in daily.items() if d and d >= eff])},
                "ledger_ref": f"phase_a_integrity_ledger.operational_events['{month_tag}'].{ev['id']}",
                "note": ("Per-model decision-completeness segmented at the ledger event's "
                         "effective date. The inclusion gate is computed over the whole "
                         "month; the segmentation is the documented regime point."),
            }
        out["completeness_segmentation"] = seg

    # ---- validation-clock segment completeness (ADDITIONAL, never a replacement) ----
    # per_model_failure_rate above stays the calendar-month figure for every
    # model including this one. This block answers a different question: how
    # the scoped model performed inside the validation segment, whose left edge
    # is a timestamp mid-way through its first day.
    if pb is not None:
        nr, ns = pb_counts
        mt = pb_finish.get("MAX_TOKENS", 0)
        cal = per_model_fail.get(pb["model"]) or {}
        out["phase_b_segment_completeness"] = {
            pb["event_id"]: {
                "model": pb["model"],
                "clock_start": pb["clock_start"],
                "clock_end": pb["clock_end"],
                "segment_window": f"{pb['clock_start']}..{pb['seg_end']}",
                "records": nr,
                "api_success": ns,
                "completeness": _f(round(ns / nr, 4)) if nr else None,
                "max_tokens": {
                    "count": mt,
                    "share_of_cycles": _f(round(mt / nr, 6)) if nr else None,
                },
                "finish_reason_profile": {str(k): v for k, v in sorted(
                    pb_finish.items(), key=lambda kv: (kv[0] is None, str(kv[0])))},
                "daily": {d: {"records": v[0], "api_success": v[1],
                              "completeness": _f(round(v[1] / v[0], 4)) if v[0] else None}
                          for d, v in sorted(pb_daily.items())},
                "excluded_pre_clock": {
                    "records": pb_pre[0], "api_success": pb_pre[1],
                    "note": ("Cycles on the clock-start date BEFORE the clock-start "
                             "timestamp. Outside the segment by construction — the clock "
                             "starts at the first logged post-migration success, so an "
                             "earlier same-day cycle cannot be inside it."),
                },
                "records_without_timestamp": pb_missing_ts,
                "calendar_month_comparison": {
                    "records": cal.get("records"),
                    "api_success": cal.get("api_success"),
                    "completeness": (_f(round(cal["api_success"] / cal["records"], 4))
                                     if cal.get("records") else None),
                },
                "gates_per_segment": pb["gates_per_segment"],
                "no_averaging": pb["no_averaging"],
                "ledger_ref": (f"phase_a_integrity_ledger.operational_events"
                               f"['{pb['declared_in']}'].{pb['event_id']}.phase_b_clock_spec"),
                "note": ("Decision completeness over the VALIDATION SEGMENT, whose left "
                         "edge is the clock-start timestamp, not a calendar date. The "
                         "denominator is cycles logged at or after that timestamp — it is "
                         "the logged count, never an assumed ticks-per-day: a day the "
                         "chain cut short contributes only the cycles it ran (see this "
                         "month's incidents). Emitted ALONGSIDE per_model_failure_rate, "
                         "which remains the calendar-month figure for every model; the "
                         "segment gate reads this block, the monthly inclusion gate reads "
                         "that one. No averaging across segments."),
            }
        }
    # Fingerprint transitions per arm (fingerprint_rotation_ruling_2026-11-22
    # section 3.3; hub H-OPS-19). In every layer built under the epoch rule
    # (h_res_61 section 4: every ruling in force); the published May to July
    # layers predate it and rebuild byte-identical.
    if month_tag >= EPOCH_RULE_FROM:
        from src.analytics.fingerprint_transitions import month_summary
        out["fingerprint_transitions"] = month_summary(model_keys, win_start, win_end)
    return out


# ==========================================================================
# Pinned model snapshots (read from May model_id_returned + settings)
# ==========================================================================

def _pinned_snapshots(model_keys, win_start, win_end, settings):
    month_tag = win_start[:7]

    def _inwin(d):
        return bool(d) and win_start <= d <= win_end

    out = {}
    for key in model_keys:
        # An epoch key reads its book's file, inside the epoch only (identity
        # for a plain book key: every published month, May to July 2026).
        fp = TRADES_DIR / f"{book_of(key)}_{month_tag}.jsonl"
        floor = public_date_floor(book_of(key), settings)   # shakedown rows are not published
        seen = OrderedDict()  # snapshot id -> [first_date, last_date, count]
        if fp.exists():
            with open(fp, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        r = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if not (_inwin(r.get("date", "")) and r.get("api_success")):
                        continue
                    if not in_epoch(r.get("date", ""), key):
                        continue
                    if floor and r.get("date", "") < floor:
                        continue
                    if is_administrative_row(r):   # "n/a" is no identifier echo
                        continue
                    mid = r.get("model_id_returned")
                    d = r.get("date")
                    if mid not in seen:
                        seen[mid] = [d, d, 0]
                    seen[mid][1] = d
                    seen[mid][2] += 1
        cfg = settings["models"].get(book_of(key), {})
        snaps = [{"snapshot_id": mid, "first_date": v[0], "last_date": v[1], "n_success": v[2]}
                 for mid, v in seen.items()]
        out[key] = {
            "display_name": cfg.get("display_name", key),
            "provider": cfg.get("provider"),
            "configured_model": cfg.get("model"),
            "cohort": cfg.get("cohort", "core"),
            "may_snapshots": snaps,
            "snapshot_stable": len(snaps) <= 1,
        }
    return out


# ==========================================================================
# Native integrity / provenance emission (Phase-A ledger + computed gates).
# This encodes the framework ratified at the May schema-close
# (scripts/backfill_may_data_layer.py) as a BUILD: persistent facts come from
# phase_a_integrity_ledger.json; per-month facts (completeness gate, clean-window
# returns, the passing cohort) are COMPUTED here, never hand-walked.
# ==========================================================================

def _decision_completeness(layer):
    """api_success / records per model, from the integrity block (Gemini ~0.57).
    Identical definition to scripts/backfill_may_data_layer._decision_completeness."""
    fr = layer["methodology_data_integrity_rq"]["data_integrity"]["per_model_failure_rate"]
    out = {}
    for k, v in fr.items():
        rec = v.get("records") or 0
        out[k] = round(v["api_success"] / rec, 4) if rec else None
    return out


def _evaluate_gates(model_keys, decision_completeness, clean_results, ledger, carry=None,
                    identity=None):
    """Apply the three-gate inclusion framework per model and derive the full
    data-confidence taxonomy.

    Carried gate failures (uncorrupted_book, model_identity_stable) come from the
    ledger's persistent_model_status; the completeness gate is COMPUTED from this
    month's decision logs (it varies month to month — e.g. Gemini fails it in May
    with an otherwise-clean book). The clean-window source/value/trust come from
    the committed de-fab overhang correction (clean_results)."""
    comp_min = ledger["inclusion_gates"]["completeness_min"]
    pms = ledger.get("persistent_model_status", {})
    book_fail = {m for m, s in pms.items() if s.get("failed_gate") == "uncorrupted_book"}
    identity_fail = {m for m, s in pms.items() if s.get("failed_gate") == "model_identity_stable"}

    out = {}
    for mk in model_keys:
        # The ledger key a row's Phase-A status is read under: the key itself,
        # or in an epoch layer the book for its pilot-start epoch, else None
        # (no carried status, and the clean window does not apply).
        held = mk if carry is None else carry(mk)
        # The identity gate reads a model fact, applied by date (identity), not
        # the book status carried within its epoch (carry).
        model_held = mk if identity is None else identity(mk)
        comp = decision_completeness.get(mk)
        gate_completeness = comp is not None and comp >= comp_min
        gate_book = held not in book_fail
        gate_identity = model_held not in identity_fail
        model_spliced = model_held in identity_fail
        all_pass = gate_completeness and gate_book and gate_identity

        # ---- clean-window figure from the committed de-fab overhang correction ----
        cr = clean_results.get(mk, {})
        trust = cr.get("trust")
        delta_pp = cr.get("delta_pp")
        defab_ret = cr.get("defab_clean_return")
        if held is None:
            clean_source = "not_applicable"
            clean_value = None
            clean_confidence = "not_applicable"
        elif trust == "not_reliably_estimable" or defab_ret is None:
            clean_source = "not_estimable"
            clean_value = None
            clean_confidence = "not_reliably_estimable"
        else:
            # source label: de-fab CONFIRMS raw within rounding (|delta|<0.05pp) -> "raw";
            # otherwise a real bounded correction was applied -> "defab". The emitted
            # VALUE is always the de-fab figure (round 4); the label conveys trust basis.
            clean_source = "raw" if abs(delta_pp) < 0.05 else "defab"
            clean_value = round(defab_ret, 4)
            clean_confidence = "estimable"

        # ---- taxonomy (gate priority: book > identity > completeness) ----
        if not gate_book:
            data_confidence = "non_estimable_corrupt_book"
            profile_status = "non_estimable"
        elif not gate_identity:
            data_confidence = "exploratory_model_splice"
            profile_status = "provisional_model_splice"
        elif not gate_completeness:
            data_confidence = "exploratory_completeness"
            profile_status = "performance_only"
        else:
            data_confidence = "estimable"
            profile_status = "estimable_primary"

        # ---- risk_basis: gates certify the POINT return, not the daily-risk path.
        # A de-fab-corrected series is basis-sensitive for Sharpe/vol/DD even when
        # the point return is estimable (gate_scope_refinement). ----
        if clean_source == "not_applicable":
            risk_basis = "raw"
        elif clean_source == "not_estimable":
            risk_basis = "non_estimable"
        elif model_spliced:
            risk_basis = "spliced"
        elif clean_source == "defab":
            risk_basis = "raw_basis_sensitive"
        else:  # clean_source == "raw"
            risk_basis = "raw"

        out[mk] = {
            "gate_completeness": gate_completeness,
            "gate_uncorrupted_book": gate_book,
            "gate_model_identity_stable": gate_identity,
            "all_pass": all_pass,
            "model_spliced": model_spliced,
            "clean_source": clean_source,
            "clean_value": clean_value,
            "clean_confidence": clean_confidence,
            "data_confidence": data_confidence,
            "profile_status": profile_status,
            "rq_trust_flag": data_confidence,  # same four-tier taxonomy
            "risk_basis": risk_basis,
        }
    return out


def _rq1_reason(gate):
    """The single-word RQ1 exclusion reason from a model's gate result."""
    if not gate["gate_uncorrupted_book"]:
        return "corrupt_book"
    if not gate["gate_model_identity_stable"]:
        return "model_splice"
    if not gate["gate_completeness"]:
        return "completeness"
    return None


# ==========================================================================
# Conservation audit — carried for registered months, EXECUTED for the build
# month
# ==========================================================================

# The audit is direction-complete (all four sides), unlike the BUY/SELL-only
# RQ trade metrics (_executed_trades).
_AUDIT_FILL_SIDES = ("BUY", "SELL", "SHORT", "COVER")
# Replay cash headroom. Conservation is delta-based (equity before vs after the
# fill AT the fill price), so the level is irrelevant to the check — but the
# live risk layer enforced cash feasibility at execution time against books the
# clean-seeded replay cannot reproduce exactly (carried phantom cash/shorts),
# so the replay must never fail a fill on cash it "doesn't have".
_AUDIT_SEED_CASH = 10_000_000.0
_AUDIT_TOL = 1e-6


def _audit_fills(rec):
    """Executed fills of a decision record, in record order, all four sides."""
    return [ex for ex in (rec.get("executions") or [])
            if ex.get("executed") and ex.get("side") in _AUDIT_FILL_SIDES]


def _next_month(month: str) -> str:
    y, m = (int(x) for x in month.split("-"))
    return f"{y + m // 12}-{m % 12 + 1:02d}"


def _conservation_audit_block(ledger, full_records, month_records, month, win_start,
                              epochs=None, settings=None):
    """The state_integrity.audit block for `month`.

    A month registered in the ledger's audit_certifications is emitted VERBATIM
    (its certification is closed history — this is the reproduce path; May's
    committed block round-trips exactly). The month immediately after the latest
    registration is COMPUTED: per-model decision-run coverage over the build
    month plus a conservation replay of the month's fills through the real
    Portfolio accounting. Any in-month violation HALTS the build — a clean
    certification is never written over a dirty finding.

    Replay semantics: fills are replayed from inception (chronological, per
    model) so month fills act on the book they actually acted on; steps BEFORE
    the build month are seeding only (infeasible steps and discontinuities there
    are logged as warnings — those months are certified by their registered
    blocks, not re-certified here). A fill that sweeps a sub-epsilon residual
    (at or below venue precision, Portfolio.no_position_shares)
    discards |residual| * price by design; a step is clean if its discontinuity
    is within that intended sweep allowance.
    """
    lw = ledger["integrity_events"]["launch_window_corruption"]
    certs = lw["audit_certifications"]
    if month in certs:
        return certs[month]

    base_month = max(certs)
    if month != _next_month(base_month):
        raise RuntimeError(
            f"CONSERVATION AUDIT HALT: build month {month} does not immediately "
            f"follow the latest registered audit certification ({base_month}); "
            f"register the interim months' certifications in "
            f"audit_certifications before building {month}.")
    base = certs[base_month]

    # ---- coverage: per-model decision-run count over the build month ----
    # In an epoch layer coverage is compared within each epoch: books in
    # different epochs of one month run different sessions by construction.
    counts = {mk: len(recs) for mk, recs in month_records.items()}
    cover = defaultdict(dict)
    for mk, n in counts.items():
        ek = parse_epoch_key(mk)
        cover[None if ek is None else f"{ek.start}..{ek.end or ''}"][mk] = n
    for grp in cover.values():
        if len(set(grp.values())) != 1:
            raise RuntimeError(
                "CONSERVATION AUDIT HALT: per-model decision-run counts diverge over "
                f"{month}: {grp} — a cohort coverage discontinuity is a dirty "
                "finding; do not certify.")
    month_runs = (next(iter(counts.values())) if not epochs
                  else {span: next(iter(grp.values())) for span, grp in sorted(cover.items())})

    # ---- conservation replay ----
    eps = Portfolio.no_position_shares()
    violations: list[str] = []
    seed_warnings = 0
    dust_sweeps = 0
    for mk, recs in full_records.items():
        p = Portfolio(model_key="__audit__", cash=_AUDIT_SEED_CASH, holdings={},
                      inception_value=_AUDIT_SEED_CASH, inception_date="")
        last_prices: dict[str, float] = {}
        for rec in recs:
            in_month = rec.get("date", "") >= win_start
            for ex in _audit_fills(rec):
                ticker = str(ex.get("ticker", "")).upper()
                side = str(ex.get("side", "")).upper()
                shares = float(ex.get("shares") or 0.0)
                price = float(ex.get("fill_price") or 0.0)
                # Constant-price mark with the traded name at its fill price:
                # the only thing that can move equity at this step is the fill.
                marks = {**last_prices, ticker: price}
                equity_before = p.total_value(marks)
                held_before = ticker in p.holdings
                desc = f"{mk} {rec.get('date')} {side} {shares:g} {ticker} @ {price:g}"
                try:
                    if side == "BUY":
                        p.buy(ticker, shares, price)
                    elif side == "SELL":
                        p.sell(ticker, shares, price)
                    elif side == "SHORT":
                        p.short(ticker, shares, price)
                    elif side == "COVER":
                        p.cover(ticker, shares, price)
                except ValueError as e:
                    if in_month:
                        violations.append(f"{desc}: replay infeasible ({e})")
                    else:
                        seed_warnings += 1
                    last_prices = marks
                    continue
                disc = p.total_value(marks) - equity_before
                if abs(disc) > _AUDIT_TOL:
                    swept_dust = (held_before and ticker not in p.holdings
                                  and abs(disc) <= eps * price + _AUDIT_TOL)
                    if swept_dust:
                        dust_sweeps += 1
                    elif in_month:
                        violations.append(f"{desc}: equity discontinuity {disc:+.6f}")
                    else:
                        seed_warnings += 1
                last_prices = marks

    if violations:
        raise RuntimeError(
            f"CONSERVATION AUDIT HALT: {len(violations)} conservation violation(s) "
            f"in {month} — do not write a clean certification over a dirty "
            "finding:\n  " + "\n  ".join(violations[:20]))
    if seed_warnings:
        logger.warning(
            "Conservation audit: %d pre-window seed irregularities (launch-window "
            "artifacts; those months are certified by their registered blocks, "
            "not re-certified here)", seed_warnings)
    logger.info("Conservation audit %s: %s per-model runs, 0 violations, %d "
                "intended dust sweeps", month, month_runs, dust_sweeps)

    month_name = datetime.strptime(win_start, "%Y-%m-%d").strftime("%B").lower()
    clean_runs = {k: v for k, v in base["clean_runs"].items()
                  if k != f"early_{month_name}"}
    clean_runs[month_name] = month_runs
    total_runs = sum(len(recs) for recs in full_records.values())
    if epochs:
        # Cumulative over whole books, every epoch, through the build month.
        _end = f"{month}-31"
        total_runs = sum(
            len([r for r in load_decision_records(b) if r.get("date", "") <= _end
                 and (public_date_floor(b, settings) is None
                      or r.get("date", "") >= public_date_floor(b, settings))])
            for b in sorted({ep.book for ep in epochs.values()}))
    block = {
        # Cumulative decision runs across all models, inception through the
        # build month, floored to the hundred (the carried blocks' convention).
        "runs": f"{total_runs // 100 * 100}+",
        "clean_after": base["clean_after"],
        "clean_runs": clean_runs,
        "unit": "per_model_runs",
        "anomalies": int(base.get("anomalies", 0)),
    }
    logger.info("Audit registration line for audit_certifications on build "
                "acceptance: \"%s\": %s", month, json.dumps(block))
    return block


def _apply_integrity(layer, ledger, gates, model_keys, win_start, win_end, month,
                     spy_clean_value, spy_descriptive_sharpe, audit_block, epochs=None):
    """Emit the integrity / provenance layer onto the freshly-built non-integrity
    layer. Computes nothing about returns/behavior (those are the base build);
    only ADDS the integrity framework — gate taxonomy, clean-window figures, the
    persistent caveats from the ledger, the RQ supersession, and provenance.

    Mirrors the field set ratified in scripts/backfill_may_data_layer.apply_backfill,
    but every per-model value is COMPUTED (gates/clean-window) or read from the
    ledger (persistent facts), not hand-coded."""
    rm = layer["report_meta"]
    rf = ledger["risk_free_rate"]

    # ---- report_meta ----
    rm["schema_version"] = "1.0"
    rm["risk_free_rate"] = {"value": rf["value"], "as_of": rf["as_of"]}
    # rf as-of correction (inception-pinned), preserving the rest of the note text.
    if isinstance(rm.get("risk_free_rate_note"), str) and "as of 2026-06-01" in rm["risk_free_rate_note"]:
        rm["risk_free_rate_note"] = rm["risk_free_rate_note"].replace(
            "as of 2026-06-01", f"as of {rf['as_of']} (inception-pinned)")
    mn = rm.get("methodology_notes", {})
    if isinstance(mn.get("risk_free_rate"), str) and "source date 2026-06-01" in mn["risk_free_rate"]:
        mn["risk_free_rate"] = mn["risk_free_rate"].replace(
            "source date 2026-06-01", f"as-of inception {rf['as_of']}")

    # DeepSeek snapshot first-date correction: only when the model identity
    # spliced WITHIN this month (multi-leg). Correct each leg's first_date to the
    # canonical transition boundary from the ledger (config-repoint date), which
    # the month-local log scan cannot see across the month boundary.
    splice = ledger["integrity_events"]["deepseek_identity_splice"]
    ds_snap = rm.get("pinned_snapshots", {}).get("deepseek", {})
    legs = ds_snap.get("may_snapshots") or ds_snap.get("snapshots") or []
    if len(legs) > 1:
        boundary = {f"deepseek-{t['to']}": t["date"] for t in splice["transitions"]}
        for leg in legs:
            if leg.get("snapshot_id") in boundary:
                leg["first_date"] = boundary[leg["snapshot_id"]]

    rm["spy_benchmark"]["descriptive_sharpe"] = spy_descriptive_sharpe

    # ---- leaderboard: rename + clean/confidence + SPY row ----
    spy_cum_inception = rm["spy_benchmark"].get("cumulative_return_since_inception")
    spy_month = rm["spy_benchmark"].get("monthly_return")
    for row in (layer["leaderboard"] if epochs else []):
        # Epoch layer: rows are final; add the gate figures, and one SPY row per
        # (group, epoch) is already in the table.
        g = gates.get(row["model"])
        if g:
            row["cumulative_return_clean"] = {
                "value": g["clean_value"], "source": g["clean_source"],
                "confidence": g["clean_confidence"], "model_spliced": g["model_spliced"]}
            row["data_confidence"] = g["data_confidence"]
        else:
            row["cumulative_return_clean"] = {"value": None, "source": "benchmark",
                                              "confidence": "benchmark", "model_spliced": False}
            row["data_confidence"] = "benchmark"
    for row in ([] if epochs else layer["leaderboard"]):
        if "cumulative_return" in row and "cumulative_return_inception" not in row:
            row["cumulative_return_inception"] = row.pop("cumulative_return")
        mk = row["model"]
        g = gates.get(mk)
        if g:
            row["cumulative_return_clean"] = {
                "value": g["clean_value"], "source": g["clean_source"],
                "confidence": g["clean_confidence"], "model_spliced": g["model_spliced"],
            }
            row["data_confidence"] = g["data_confidence"]
    if not epochs:
        layer["leaderboard"].append({
            "model": "spy_benchmark", "rank": None,
            "monthly_return": spy_month,
            "cumulative_return_inception": spy_cum_inception,
            "cumulative_return_clean": {"value": spy_clean_value, "source": "benchmark",
                                        "confidence": "benchmark", "model_spliced": False},
            "spy_relative_alpha": 0.0,
            "data_confidence": "benchmark",
        })

    # ---- performance: risk_basis + SPY row ----
    for mk in model_keys:
        p = layer["performance"].get(mk)
        if p is not None and gates.get(mk):
            p["risk_basis"] = gates[mk]["risk_basis"]
    layer["performance"]["spy_benchmark"] = {
        "monthly_return": spy_month, "max_drawdown": None, "volatility": None,
        "sharpe": spy_descriptive_sharpe, "trade_count": None, "win_rate": None,
        "turnover": None, "avg_hold_days": None, "risk_basis": "benchmark",
    }

    # ---- charts: shakedown-fabrication flag (re-anchored Phase-A invariant) ----
    # True iff the displayed equity curve spans the launch shakedown window (the
    # 4/9-4/22 fabricated segment). Computed from the actual curve span. Phase-A
    # equity curves re-anchor at clean_window_start, so a correctly built curve
    # never reaches back to/before shake_end and this is ALWAYS False. It is
    # retained as a standing tripwire: a True value means the curve reverted to
    # carrying the excluded window, which _self_validate treats as a halting
    # regression (the layer is not emitted).
    shake_end = ledger["shakedown_window"]["end"]
    curve_dates = sorted({pt["date"] for s in layer["charts"]["equity_curve"]["series"].values()
                          for pt in s})
    layer["charts"]["equity_curve_carries_shakedown_fabrication"] = bool(
        curve_dates and curve_dates[0] <= shake_end <= curve_dates[-1])

    # ---- cross_model_behavioral: restructure rq1 + episode register ----
    cmb = layer["cross_model_behavioral"]
    if "rq1_herding_point_estimate" in cmb and "rq1" not in cmb:
        numeric = cmb.pop("rq1_herding_point_estimate")
        numeric["reasons"] = {mk: _rq1_reason(gates[mk]) for mk in model_keys
                              if gates.get(mk) and _rq1_reason(gates[mk])}
        cmb["rq1"] = {
            "primary": {"status": "not_estimable", "reason": "single_pair_cohort",
                        "deferred_to": "phase_b"},
            "exploratory_pairwise": numeric,
        }
    cmb.setdefault("cross_model_episode_register", [])

    # ---- profiles: status, decision_completeness, suppress non-estimable ----
    dc = _decision_completeness(layer)
    for prof in layer["profiles"]:
        mk = prof["model"]
        g = gates.get(mk, {})
        prof["status"] = g.get("profile_status")
        prof["decision_completeness"] = dc.get(mk)
        if g.get("profile_status") == "non_estimable":
            em = prof.get("evidence_metrics", {})
            for f in ("rq2_disposition_difference", "rq3_confidence_outcome_corr"):
                if em.get(f) is not None:
                    em[f] = None
            # corrupt-book deployment/cash characterizations are uncertifiable -> null.
            # evidence/read are book-derived claims too (June-onward canonical shape;
            # keyed on presence so a May build's grandfathered key set is untouched).
            # note SURVIVES — it is the meta-explanation of the suppression itself.
            for f in ("style_tag", "risk_posture_tag", "strengths", "weaknesses",
                      "evidence", "read"):
                if f in prof:
                    prof[f] = None

    # ---- methodology_data_integrity_rq ----
    mdr = layer["methodology_data_integrity_rq"]
    lw = ledger["integrity_events"]["launch_window_corruption"]
    clean_window_figures_source = {mk: gates[mk]["clean_source"] for mk in model_keys if gates.get(mk)}
    mdr["known_caveats"] = {
        "state_integrity": {
            "bugs": lw["bugs"],
            "per_model_fabrication": lw["per_model_fabrication"],
            "audit": audit_block,
            "persistence": lw["persistence"],
            "clean_window_figures_source": clean_window_figures_source,
        },
        "model_identity": {
            "deepseek_model_splice": {
                "alias": splice["alias"],
                "transitions": splice["transitions"],
                "off_spec_window": splice["off_spec_window"],
                "detection": splice["detection"],
                "performance_status": splice["performance_status"],
                "decision_based_status": splice["decision_based_status"],
                "first_success_note": splice["first_success_note"],
            },
        },
    }
    # DeepSeek V4-GA boundary (disclosed gap): carried VERBATIM from the ledger
    # for every month from the GA month onward — the July+ reports must disclose
    # it with the same candor as the first splice (ledger status_impact).
    ga = ledger["integrity_events"].get("deepseek_v4_ga_boundary")
    if ga and month >= ga["ga_date"][:7]:
        mdr["known_caveats"]["model_identity"]["deepseek_v4_ga_boundary"] = ga
    # inclusion_gates: definitions from the ledger; passing cohort COMPUTED this
    # month. The cohort lives under the STABLE key `passing` (fixed schema: the
    # quarterly aggregator and every downstream consumer read one key, never a
    # month-built one). Month identity stays in report_meta.period.
    mdr["inclusion_gates"] = {
        "completeness_min": ledger["inclusion_gates"]["completeness_min"],
        "uncorrupted_book": True,
        "model_identity_stable": True,
        "passing": [mk for mk in model_keys if gates.get(mk, {}).get("all_pass")],
    }
    mdr["gate_scope_refinement"] = ledger["inclusion_gates"]["gate_scope_refinement"]

    # RQ point-estimate reclassification: RQ1 not estimable as primary (single-pair
    # cohort); RQ2/RQ3 six-model pools SUPERSEDED (they pool non-estimable + exploratory
    # models with the estimable cohort) -> per-model GPT/Grok reported primary.
    pe = mdr["rq_update"]["point_estimates"]
    if "RQ1" in pe:
        pe["RQ1"]["status"] = "not_estimable"
    rq_estimable = [mk for mk in model_keys
                    if gates.get(mk, {}).get("rq_trust_flag") == "estimable"]
    # exploratory / non-estimable enumeration for the supersession prose, in
    # model_keys order, with each model's exclusion reason derived from its gate.
    nonest = [mk for mk in model_keys
              if gates.get(mk, {}).get("profile_status") == "non_estimable"]
    _EXPL_REASON = {"performance_only": "completeness", "provisional_model_splice": "model-splice"}
    explor = [(mk, _EXPL_REASON[gates[mk]["profile_status"]]) for mk in model_keys
              if gates.get(mk, {}).get("profile_status") in _EXPL_REASON]
    _DISPLAY = {"gpt": "GPT", "grok": "Grok", "gemini": "Gemini",
                "deepseek": "DeepSeek", "claude": "Claude Sonnet", "claude_opus": "Claude Opus"}
    _COUNT = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}
    def _disp(m):
        ek = parse_epoch_key(m)
        name = _DISPLAY.get(book_of(m), book_of(m))
        return name if ek is None else f"{name} (from {ek.start})"
    est_and = " and ".join(_disp(m) for m in rq_estimable)        # "GPT and Grok"
    est_slash = "/".join(_disp(m) for m in rq_estimable)          # "GPT/Grok"
    est_refs = " and ".join(f"per_model.{m}" for m in rq_estimable)         # "per_model.gpt and per_model.grok"
    nonest_str = ", ".join(nonest)                                          # "claude, claude_opus"
    explor_str = "; ".join(f"{mk}: {why}" for mk, why in explor)            # "gemini: completeness; deepseek: model-splice"
    POOL_META = {
        "RQ2": {"metric": "disposition_difference", "pool_field": "pooled_disposition_difference",
                "n_field": "n_sale_records", "pool_phrase": "disposition difference",
                "primary_phrase": "disposition differences"},
        "RQ3": {"metric": "confidence_outcome_corr", "pool_field": "pooled_confidence_outcome_corr",
                "n_field": "n_closed_trades", "pool_phrase": "confidence-outcome correlation",
                "primary_phrase": "confidence-outcome correlations"},
    }
    for rq, meta in POOL_META.items():
        node = pe.get(rq)
        if node is None:
            continue
        node["status"] = "superseded_six_model_pool"
        node["reported"] = False
        node["reported_primary"] = {
            "basis": "per_model",
            "cohort": rq_estimable,
            "status": "estimable",
            "metric": meta["metric"],
            "value_ref": ", ".join(f"per_model.{mk}.{meta['metric']}" for mk in rq_estimable),
            "note": (
                f"Reported primary for {rq} is the per-model {est_and} {meta['primary_phrase']} -- "
                f"the {_COUNT.get(len(rq_estimable), len(rq_estimable))} models that clear the "
                "three-gate inclusion framework (uncorrupted book, stable model identity, "
                "completeness >= 0.80) and are each individually estimable. Authoritative values "
                f"live in {est_refs} and are unchanged."
            ),
        }
        node["supersession_note"] = (
            f"The six-model pooled {meta['pool_phrase']} ({meta['pool_field']}, "
            f"{meta['n_field']}={node.get(meta['n_field'])}) pools non-estimable models "
            f"({nonest_str}: corrupt book) and exploratory models ({explor_str}) together with "
            f"the estimable {est_slash} cohort, which contradicts the inclusion framework. It is "
            f"superseded by the per-model {est_slash} reported primary and is retained for "
            "provenance only -- not reported."
        )
        for mk, pm in node.get("per_model", {}).items():
            if gates.get(mk):
                pm["trust_flag"] = gates[mk]["rq_trust_flag"]

    # ---- provenance / source_commit (the one inherently two-step field) ----
    rm["source_commit"] = None  # reconcile after commit (see note)
    rm["provenance"] = {
        "generated_at_commit": _source_commit(),  # HEAD at build (build-time)
        "integrity_refs": {
            "ledger": "scripts/phase_a_integrity_ledger.json",
            "defab_overhang": "scripts/defab_clean_window.py",
            "schema": "docs/REPORT_SCHEMA.md",
        },
        "note": (
            "generated_at_commit is HEAD at build (build-time; on its own it predates this "
            "file and reproduces nothing). source_commit is null at emit: it must point at the "
            "commit that reproduces this report, which the builder cannot know before "
            "committing. MANDATORY RELEASE GATE -- a published monthly layer must NOT carry a "
            "null source_commit: after the data-layer commits, run "
            f"`git log -1 --format=%H -- reports/monthly/{month}/data_layer.json` and write that "
            "hash into report_meta.source_commit before the report is published. The integrity "
            "layer is emitted NATIVELY in this single build from integrity_refs (the Phase-A "
            "ledger + the committed de-fab overhang correction), superseding May's three-commit "
            "hand chain (generator -> integrity back-fill -> pool relabel)."
        ),
    }
    return layer


# ==========================================================================
# Self-validation: the builder errors out rather than emit a bad layer.
# ==========================================================================

def _schema_validate(layer):
    """Structural validation against docs/REPORT_SCHEMA.md: every required field
    present with the right type. Returns a list of issue strings (empty == pass)."""
    issues = []

    def req(cond, msg):
        if not cond:
            issues.append(msg)

    req(set(layer) >= {"report_meta", "leaderboard", "performance", "charts",
                       "cross_model_behavioral", "profiles", "methodology_data_integrity_rq"},
        "top-level keys missing")
    rm = layer.get("report_meta", {})
    req(rm.get("schema_version") == "1.0", "report_meta.schema_version != '1.0'")
    req(isinstance(rm.get("risk_free_rate"), dict) and "value" in rm["risk_free_rate"]
        and "as_of" in rm["risk_free_rate"], "report_meta.risk_free_rate not {value, as_of}")
    req(isinstance(rm.get("spy_benchmark"), dict)
        and rm["spy_benchmark"].get("descriptive_sharpe") is not None,
        "report_meta.spy_benchmark.descriptive_sharpe missing")
    prov = rm.get("provenance", {})
    req(isinstance(prov, dict) and "generated_at_commit" in prov, "report_meta.provenance.generated_at_commit missing")
    req("source_commit" in rm, "report_meta.source_commit missing (populate-or-null)")

    lb = {r.get("model"): r for r in layer.get("leaderboard", [])}
    epoch_layer = str(rm.get("period") or "") >= EPOCH_RULE_FROM
    req(any(r.get("book") == "spy_benchmark" for r in lb.values()) if epoch_layer
        else "spy_benchmark" in lb, "leaderboard missing spy_benchmark row")
    cum_field = "cumulative_return_epoch" if epoch_layer else "cumulative_return_inception"
    for mk, r in lb.items():
        req("cumulative_return" not in r, f"leaderboard[{mk}] still has old cumulative_return")
        req(cum_field in r, f"leaderboard[{mk}].{cum_field} missing")
        cc = r.get("cumulative_return_clean")
        req(isinstance(cc, dict) and {"value", "source", "confidence", "model_spliced"} <= set(cc),
            f"leaderboard[{mk}].cumulative_return_clean malformed")
        req("data_confidence" in r, f"leaderboard[{mk}].data_confidence missing")

    perf = layer.get("performance", {})
    req("spy_benchmark" in perf, "performance missing spy_benchmark row")
    for mk, p in perf.items():
        if p is None:
            continue
        req("risk_basis" in p, f"performance[{mk}].risk_basis missing")

    req("equity_curve_carries_shakedown_fabrication" in layer.get("charts", {}),
        "charts.equity_curve_carries_shakedown_fabrication missing")
    cmb = layer.get("cross_model_behavioral", {})
    req("rq1_herding_point_estimate" not in cmb, "cross_model_behavioral.rq1 not restructured")
    req(cmb.get("rq1", {}).get("primary", {}).get("status") == "not_estimable",
        "cross_model_behavioral.rq1.primary.status missing")
    req("observed_action_concordance" in cmb.get("rq1", {}).get("exploratory_pairwise", {}),
        "cross_model_behavioral.rq1.exploratory_pairwise.observed_action_concordance missing")
    req("cross_model_episode_register" in cmb, "cross_model_episode_register missing")

    # Canonical interpretive shape (REPORT_SCHEMA §6): evidence/read/note are
    # required from June 2026 onward; May is grandfathered to its committed key
    # set (strengths/weaknesses populated, the June-shape keys absent).
    period = str(rm.get("period") or "")
    profile_fields = ("status", "decision_completeness", "evidence_metrics", "notable_events",
                      "style_tag", "risk_posture_tag", "strengths", "weaknesses")
    if period > "2026-05":
        profile_fields += ("evidence", "read", "note")
    for prof in layer.get("profiles", []):
        mk = prof.get("model")
        for f in profile_fields:
            req(f in prof, f"profiles[{mk}].{f} missing (populate-or-null)")
        req("data_caveat" not in prof, f"profiles[{mk}].data_caveat not dropped")

    mdr = layer.get("methodology_data_integrity_rq", {})
    for f in ("data_integrity", "rq_update", "known_caveats", "inclusion_gates", "gate_scope_refinement"):
        req(f in mdr, f"methodology_data_integrity_rq.{f} missing")
    ig = mdr.get("inclusion_gates", {})
    req(ig.get("completeness_min") is not None and isinstance(ig.get("passing"), list),
        "inclusion_gates malformed (completeness_min / passing)")
    pe = mdr.get("rq_update", {}).get("point_estimates", {})
    req(pe.get("RQ1", {}).get("status") == "not_estimable", "RQ1.status != not_estimable")
    for rq in ("RQ2", "RQ3"):
        n = pe.get(rq, {})
        req(n.get("status") == "superseded_six_model_pool", f"{rq}.status not superseded")
        req(n.get("reported") is False, f"{rq}.reported != false")
        req(n.get("reported_primary", {}).get("status") == "estimable", f"{rq}.reported_primary missing")
        req(not str(n.get("status", "")).startswith("estimable"),
            f"{rq} pool flagged estimable while pooling non-estimable models")

    # July 2026 additions (v3/shorting regime), required populate-or-null from
    # the July build; grandfathered months carry none of these keys.
    if period > "2026-06":
        models = {p.get("model") for p in layer.get("profiles", [])}
        sa = layer.get("cross_model_behavioral", {}).get("short_activity") or {}
        req(set(sa.get("per_model") or {}) == models,
            "cross_model_behavioral.short_activity.per_model missing/incomplete")
        _SA_KEYS = {"short_opens", "covers", "n_closed_shorts", "short_hit_rate",
                    "short_realized_pnl", "avg_short_exposure_pct",
                    "mean_eod_gross_exposure_pct", "mean_eod_net_exposure_pct",
                    "mean_eod_gross_hhi"}
        for mk, row in (sa.get("per_model") or {}).items():
            req(_SA_KEYS <= set(row), f"short_activity.per_model[{mk}] missing keys")
        ds = mdr.get("rq_update", {}).get("direction_segmentation") or {}
        req({"per_model", "pooled"} <= set(ds),
            "rq_update.direction_segmentation missing/malformed")
        req({"long", "short"} <= set(ds.get("pooled") or {}),
            "direction_segmentation.pooled missing long/short segments")
        req("completeness_segmentation" in mdr.get("data_integrity", {}),
            "data_integrity.completeness_segmentation missing (populate-or-empty)")
        req({"open_at_month_end", "last_short_activity_date"} <= set(sa),
            "short_activity.open_at_month_end / last_short_activity_date missing")
        # Direction labelling on the canonical RQ2/RQ3 blocks (2026-08-19).
        # Populate-or-null from the shorting-activation month onward: an
        # unlabelled pooled figure in a month that could contain shorts is the
        # defect this gate exists to prevent.
        for rq in ("RQ2", "RQ3"):
            req(pe.get(rq, {}).get("segment") == "long",
                f"{rq}.segment must be labelled 'long' from the v3 regime onward")
            req("segment_note" in pe.get(rq, {}), f"{rq}.segment_note missing")
            ss = pe.get(rq, {}).get("short_segment")
            req(isinstance(ss, dict) and ss.get("segment") == "short",
                f"{rq}.short_segment missing/malformed (populate-or-null)")
            req("per_model" in (ss or {}), f"{rq}.short_segment.per_model missing")
        pvs = rm.get("prompt_version_stamps")
        req(isinstance(pvs, dict) and {"records", "counts"} <= set(pvs),
            "report_meta.prompt_version_stamps missing/malformed")
        mreg = ((rm.get("data_window") or {}).get("calendar_month") or {}).get("market_regime")
        req(isinstance(mreg, dict) and "dominant" in mreg,
            "report_meta.data_window.calendar_month.market_regime missing")
    return issues


def _rq_consistency_check(layer):
    """The read-only RQ-consistency cross-check, applied to any month's layer:
    the OBSERVATION-WEIGHTED off-diagonal action_concordance of the correlation
    matrix must equal the relocated RQ1 exploratory_pairwise concordance scalar.

    This is the identical reconciliation embedded in
    scripts/backfill_may_data_layer.verify (the definition-of-done). It is run
    UNCHANGED there against the reproduce-May candidate (Part 4); here it is
    applied generally so every monthly build is held to the same invariant.
    Returns (reconciles: bool, weighted, scalar)."""
    cm = layer["charts"]["correlation_matrix"]
    ac, ns, mods = cm["action_concordance"], cm["n_shared_ticks"], cm["models"]
    num = den = 0.0
    for a in mods:
        for b in mods:
            if a >= b:
                continue
            v, w = ac[a][b], ns[a][b]
            if v is not None and w:
                num += v * w
                den += w
    weighted = num / den if den else None
    scalar = layer["cross_model_behavioral"]["rq1"]["exploratory_pairwise"]["observed_action_concordance"]
    reconciles = weighted is not None and scalar is not None and abs(weighted - scalar) < 1e-9
    return reconciles, weighted, scalar


def _self_validate(layer):
    """Schema validation + the read-only RQ-consistency cross-check + SPY
    single-source invariant + the re-anchored equity-curve invariant. Returns
    (ok, report_lines). The builder errors out on any failure rather than emit a
    bad layer.

    NOTE: the full scripts/backfill_may_data_layer.verify carries May-specific
    literal asserts (SPY clean 0.0637, descriptive Sharpe 6.11) and post-authoring
    interpretive-field asserts — it is the May definition-of-done and is run
    UNCHANGED by the reproduce-May regression test, not here. This general
    per-build validator reuses verify's RQ-consistency reconciliation algorithm
    verbatim (_rq_consistency_check) so the same invariant holds every month."""
    schema_issues = _schema_validate(layer)

    reconciles, weighted, scalar = _rq_consistency_check(layer)
    rq_issue = [] if reconciles else [
        f"RQ-consistency FAIL: weighted off-diag mean {weighted} != scalar {scalar}"]

    # SPY descriptive-Sharpe single-source: the performance row and report_meta
    # must agree (general invariant, no month-specific literal).
    spy_perf = (layer["performance"].get("spy_benchmark") or {}).get("sharpe")
    spy_meta = (layer["report_meta"].get("spy_benchmark") or {}).get("descriptive_sharpe")
    spy_issue = [] if spy_perf == spy_meta else [
        f"SPY single-source FAIL: performance {spy_perf} != report_meta {spy_meta}"]

    # Re-anchored Phase-A invariant: the displayed equity curve must NOT carry the
    # launch/shakedown window. equity_curve_carries_shakedown_fabrication is
    # computed from the curve span; for a correctly re-anchored curve it is always
    # False. A True value is a regression (the curve reverted to spanning the
    # excluded 4/9-4/22 window) -> halt, do not emit.
    carries = (layer.get("charts") or {}).get("equity_curve_carries_shakedown_fabrication")
    anchor_issue = [] if carries is False else [
        f"equity-curve re-anchor INVARIANT FAIL: equity_curve_carries_shakedown_fabrication "
        f"is {carries!r} (must be False for a re-anchored Phase-A curve; the displayed curve "
        f"has reverted to carrying the excluded launch/shakedown window)"]

    epoch_layer = str((layer.get("report_meta") or {}).get("period") or "") >= EPOCH_RULE_FROM
    epoch_issues = _epoch_validate(layer) if epoch_layer else []
    lines = [
        f"  schema validation (REPORT_SCHEMA)                : {'PASS' if not schema_issues else 'FAIL'}",
        f"  RQ-consistency cross-check (matrix wmean==scalar): {'PASS' if reconciles else 'FAIL'}"
        + (f"  (w={weighted:.10f} s={scalar:.10f})" if weighted is not None and scalar is not None else ""),
        f"  SPY descriptive-Sharpe single-source             : {'PASS' if not spy_issue else 'FAIL'}",
        f"  equity-curve re-anchor invariant (no shakedown)  : {'PASS' if not anchor_issue else 'FAIL'}",
    ]
    if epoch_layer:
        lines.append(f"  epoch rules (labels, rank groups, bounds)        : "
                     f"{'PASS' if not epoch_issues else 'FAIL'}")
    all_issues = schema_issues + rq_issue + spy_issue + anchor_issue + epoch_issues
    if all_issues:
        lines.append("  ISSUES:")
        lines += [f"    - {i}" for i in all_issues]
    return (len(all_issues) == 0), lines


# ==========================================================================
# Regime / prompt-version label — DERIVED from decision-log stamps
# ==========================================================================

# A month's prompt_version_note is hand-authored provenance prose. May's was
# pinned at May-build time and references the then-current settings value (since
# superseded: settings.json now reads v3). It cannot be regenerated verbatim from
# current state, so it is frozen here to keep reproduce-May an EXACT MATCH. Every
# other month's note is generated from the derived stamps + the ledger boundary.
#
# July is frozen for a different reason: the note a published month emits depends
# on the ledger's regime_boundaries, which grow FORWARD in time. Registering the
# v3->v4 boundary (regime_boundaries.phase_b_long_only, 2026-10-23) gives v3 a
# forward boundary it did not have when July was built, so _derive_regime_label
# would start appending "Per the regime_boundaries ledger, v4 activates
# 2026-10-23 ...; July is the pre-boundary v3 regime." to a note already published
# in reports/monthly/2026-07/data_layer.json. The clause is true, but a rebuild
# must not silently rewrite a published artifact — so July's emitted note is
# pinned here verbatim. August (unpublished) correctly PICKS UP the new clause;
# the general rule is that a month's note freezes when its report publishes.
_FROZEN_PROMPT_VERSION_NOTES = {
    "2026-05": ("May decision records are entirely prompt_version=v1 (verified). "
                "settings.json now reads prompt_version=v2 (flipped 2026-05-31, "
                "commit deploys v2 from June); the May report pins the v1 regime the "
                "data was generated under, NOT the current settings value."),
    "2026-07": ("July decision records are entirely prompt_version=v3 (verified from "
                "the per-record decision-log stamps, the authoritative regime "
                "boundary). The July report pins the v3 regime the data was generated "
                "under, derived from the stamps, NOT the current settings value."),
}


def _month_prompt_versions(records_by_model: dict) -> list[str]:
    """Distinct prompt_version stamps across the month's decision records, sorted.

    decision_log.py stamps prompt_version on every run; it is the AUTHORITATIVE
    v1/v2/v3 boundary. settings.json reflects the CURRENT deployment, not the
    month the data was generated under — reading it would mislabel any past month
    (e.g. June, run entirely on v2, as the live v3)."""
    return sorted({
        (r.get("prompt_version") or "").strip()
        for recs in records_by_model.values() for r in recs
        if (r.get("prompt_version") or "").strip()
    })


def _derive_regime_label(month: str, win_start: str, records_by_model: dict,
                         ledger: dict) -> tuple:
    """Return (regime, prompt_version, prompt_version_note) derived from the
    month's per-record prompt_version stamps — never from live settings.

    Single-version month -> the scalar version string (May "v1", June "v2").
    A month spanning a boundary -> the joined set ("v2+v3"), with the boundary
    date pulled from the ledger's regime_boundaries and named in the note."""
    versions = _month_prompt_versions(records_by_model)
    month_name = datetime.strptime(win_start, "%Y-%m-%d").strftime("%B")
    boundaries = (ledger.get("regime_boundaries") or {})

    if len(versions) == 1:
        label = versions[0]
    elif len(versions) >= 2:
        label = "+".join(versions)
    else:
        label = None  # no stamped records — never expected for a real month

    if month in _FROZEN_PROMPT_VERSION_NOTES:
        note = _FROZEN_PROMPT_VERSION_NOTES[month]
    elif len(versions) == 1:
        v = versions[0]
        fwd = next((b for b in boundaries.values()
                    if (b.get("prompt_version") or {}).get("from") == v), None)
        if fwd:
            pv = fwd["prompt_version"]
            clause = (f" Per the regime_boundaries ledger, {pv['to']} activates "
                      f"{fwd['date']} ({fwd.get('change', '')}); {month_name} is the "
                      f"pre-boundary {v} regime.")
        else:
            clause = ""
        note = (f"{month_name} decision records are entirely prompt_version={v} "
                f"(verified from the per-record decision-log stamps, the authoritative "
                f"regime boundary).{clause} The {month_name} report pins the {v} regime "
                f"the data was generated under, derived from the stamps, NOT the current "
                f"settings value.")
    elif len(versions) >= 2:
        spans = []
        for b in boundaries.values():
            pv = b.get("prompt_version") or {}
            if pv.get("from") in versions and pv.get("to") in versions:
                spans.append(f"{pv['from']}->{pv['to']} on {b['date']}")
        span_clause = (" Boundary: " + "; ".join(spans) + ".") if spans else ""
        note = (f"{month_name} decision records span prompt_versions "
                f"{', '.join(versions)} (from the per-record decision-log stamps)."
                f"{span_clause} Derived from the stamps, NOT live settings.")
    else:
        note = ("No prompt_version stamps in this month's decision records; regime "
                "label unavailable.")
    return label, label, note


# ==========================================================================
# Driver
# ==========================================================================

# ==========================================================================
# Epoch layers (from August 2026): Reports' spec in hub H-OPS-100, with
# epoch_label_wording_2026-12-10.md section 3 and its amendment of the same date,
# and h_res_61_monthly_builder_rulings_2026-12-12.md.
#
# From the first unpublished month (h_res_61 section 4), the layer's rows are no
# longer books but (book, epoch) pairs. Each row is keyed by its epoch key
# (src/analytics/epoch_keys.py, e.g. "claude@2026-11-06..2026-12-04"), and the
# shared readers return only that epoch's records and closes, so every figure
# computed from them (returns, drawdowns, RQ replays, behavioural features)
# starts at the epoch's inception and stops at its end. Returns are measured
# from the epoch's own inception value at its anchored first admitted tick;
# curves are indexed to 100 there; ranks are within one rank group; every row
# carries its ruled label. The published months (May to July) are built exactly
# as before, for their reproduce gates only: May to July reproduce byte for byte.
# ==========================================================================

def _epoch_block(ep, anchor):
    """The epoch a row belongs to, as the layer states it."""
    return {
        "key": ep.key, "book": ep.book, "group": ep.group, "period": ep.period,
        "venue": ep.venue, "start": ep.start, "end": ep.end,
        "status": "closed" if ep.closed else "open",
        "inception_value_usd": _f(ep.capital),
        "label": ep.label,
        "label_source": LABEL_SOURCE["closed" if ep.closed else "open"],
        "rank_group": ep.rank_group,
        "spy_anchor": None if anchor is None else {
            "date": ep.start, "benchmark_value": _f(anchor["benchmark_value"]),
            "tick_utc": anchor.get("tick_utc"), "tick_commit": anchor.get("tick_commit"),
            "source": anchor["source"]},
    }


def _table_key(ep):
    """One table per role and epoch (h_res_61 section 6)."""
    return (ep.group, ep.start, ep.end)


def _table_anchor(eps, anchors):
    """The table's SPY anchor: the epoch's earliest admitted tick across its
    books, and the books that started later (h_res_57 section 1 item 4)."""
    rows = sorted(((anchors[ep.key].get("tick_utc") or "", ep.book, anchors[ep.key])
                   for ep in eps))
    first = rows[0][2]
    later = [{"book": b, "tick_utc": a.get("tick_utc"), "tick_commit": a.get("tick_commit"),
              "benchmark_value": _f(a["benchmark_value"])}
             for t, b, a in rows if t and t != rows[0][0]]
    if not later and len({a["benchmark_value"] for _, _, a in rows}) != 1:
        raise ValueError("books of one table share a first tick but not an anchor value")
    return first, later


def _epoch_path(series, base_value, base_date, win_start, win_end):
    """The month's path inside one epoch: (base, [(date, value) in the month]).
    `series` holds the epoch's closes only (the epoch-key reader)."""
    inwin = [(d, v) for d, v in series if win_start <= d <= win_end]
    before = [(d, v) for d, v in series if d < win_start]
    if before:
        base_date, base_value = before[-1]
    return base_date, base_value, inwin


def _spy_epoch(spy_series, ep, value, win_start, win_end):
    """SPY over one epoch, bought at `value` (an anchor) and held: (base, the
    month's points, cumulative to the month's last close, the month's return)."""
    spy_in = [(d, v) for d, v in spy_series if ep.start <= d <= win_end
              and (ep.end is None or d <= ep.end)]
    _bd, base, win = _epoch_path(spy_in, value, ep.start, win_start, win_end)
    cum = _f(win[-1][1] / value - 1.0) if win else None
    month = _f(win[-1][1] / base - 1.0) if base and win else None
    return base, win, cum, month


LEADS_RULE = ("h_res_59_60_64_rulings_2026-12-12.md section 2.3: the report says which figure "
              "leads, in prose (Reports); the layer carries both and does not choose.")


def _spy_comparison(ep, anchor, cumulative, spy_cum, last_value, spy_last, clean_start):
    """h_res_59_60_64 section 2.3: a pilot book's comparison with SPY over the
    pilot epoch gives, beside the figure from 2026-04-09, the figure from the
    clean pilot window, anchored at the book's first qualifying tick of
    clean_start (section 2.1's proofs), for both the book and SPY."""
    clean = first_tick_anchor(ep.book, clean_start)
    book_ret = _f(last_value / clean["book_value"] - 1.0)
    spy_ret = _f(spy_last / clean["benchmark_value"] - 1.0)
    return {
        "from_epoch_start": {
            "from": ep.start, "tick_utc": anchor.get("tick_utc"),
            "tick_commit": anchor.get("tick_commit"),
            "spy_anchor": _f(anchor["benchmark_value"]), "book_base": _f(ep.capital),
            "book_return": cumulative, "spy_return": spy_cum,
            "alpha": _f(cumulative - spy_cum) if None not in (cumulative, spy_cum) else None},
        "clean_window": {
            "from": clean_start, "tick_utc": clean["tick_utc"], "tick_commit": clean["tick_commit"],
            "spy_anchor": _f(clean["benchmark_value"]), "book_base": _f(clean["book_value"]),
            "book_return": book_ret, "spy_return": spy_ret, "alpha": _f(book_ret - spy_ret),
            "source": clean["source"]},
        "leads": None,
        "leads_rule": LEADS_RULE,
    }


def _epoch_figures(epochs, month_records, spy_series, anchors, win_start, win_end, risk_free_rate,
                   experiment_start=INCEPTION_DATE, clean_start=None):
    """Per (book, epoch) row: performance, curves, underwater, leaderboard,
    one SPY row per (group, epoch) table, and the tables. Every figure stays
    inside its epoch; each book's SPY and alpha use its own anchor, and the
    table's SPY row sits at the epoch's earliest admitted tick (h_res_61
    sections 1, 2 and 6). An epoch that began on the experiment's start also
    carries the clean-window comparison with SPY (h_res_59_60_64 section 2.3)."""
    perf, equity_series, underwater_series, rows = {}, {}, {}, []
    spy_rows = []
    by_table = defaultdict(list)
    for key, ep in epochs.items():
        by_table[_table_key(ep)].append(ep)
    for key, ep in epochs.items():
        series = _eod_series(key, cap=win_end)
        anchor = anchors[key]
        base_date, base, inwin = _epoch_path(series, ep.capital, ep.start, win_start, win_end)
        if not inwin:
            perf[key] = None
            continue
        path = [base] + [v for _, v in inwin]
        daily = list(np.diff(path) / np.array(path[:-1]))
        monthly_return = _f(path[-1] / base - 1.0)
        cumulative = _f(inwin[-1][1] / ep.capital - 1.0)

        # SPY over the same epoch: bought at this book's own anchor and held.
        _sb, _sw, spy_cum, spy_month = _spy_epoch(spy_series, ep, anchor["benchmark_value"],
                                                   win_start, win_end)
        comparison = None
        if clean_start and ep.start == experiment_start and inwin and _sw \
                and inwin[-1][0] >= clean_start:
            comparison = _spy_comparison(ep, anchor, cumulative, spy_cum, inwin[-1][1],
                                         _sw[-1][1], clean_start)

        perf[key] = {
            "monthly_return": monthly_return,
            "max_drawdown": _f(_max_drawdown(path)),
            "volatility": _ann_vol(daily),
            "sharpe": _descriptive_sharpe(daily, risk_free_rate),
            "trade_count": sum(len(_executed_trades(r, "long")) for r in month_records.get(key, [])),
            "win_rate": _f(float(np.mean([1.0 if x > 0 else 0.0 for x in daily]))) if daily else None,
            "turnover": None,
            "avg_hold_days": None,
            "label": ep.label,
            "return_base": {"date": base_date, "value": _f(base),
                            "kind": "epoch_inception" if base_date == ep.start and base == ep.capital
                            else "prior_close_in_epoch"},
        }
        # Indexed to 100 at the epoch's inception value; the inception point
        # opens the curve when the epoch starts inside the month.
        pts = []
        if ep.start >= win_start:
            pts.append({"date": ep.start, "point": "inception", "portfolio_value": _f(ep.capital),
                        "indexed_return": 100.0})
        pts += [{"date": d, "portfolio_value": _f(v), "indexed_return": _f(v / ep.capital * 100.0)}
                for d, v in inwin]
        equity_series[key] = pts
        # Drawdown against the running peak from the epoch's inception value.
        full = [ep.capital] + [v for _, v in series]
        uw = _underwater(full)[1:]
        underwater_series[key] = [{"date": d, "drawdown": uw[i]}
                                  for i, (d, _) in enumerate(series) if win_start <= d <= win_end]
        rows.append({
            "model": key, "book": ep.book, "label": ep.label, "group": ep.group,
            "epoch": _epoch_block(ep, anchor), "rank_group": ep.rank_group, "rank": None,
            "monthly_return": monthly_return,
            "cumulative_return_epoch": cumulative,
            "spy_relative_alpha_epoch": _f(cumulative - spy_cum)
            if cumulative is not None and spy_cum is not None else None,
            "spy_epoch": {"monthly_return": spy_month, "cumulative_return_epoch": spy_cum},
        })
        if comparison is not None:
            rows[-1]["spy_comparison"] = comparison

    # One SPY row per table, at the epoch's earliest admitted tick.
    tables = []
    for tk, eps in by_table.items():
        ep0 = min(eps, key=lambda e: e.book)
        first, later = _table_anchor(eps, anchors)
        _sb, spy_win, spy_cum, spy_month = _spy_epoch(spy_series, ep0, first["benchmark_value"],
                                                       win_start, win_end)
        members = [r for r in rows if _table_key(epochs[r["model"]]) == tk]
        spy_key = f"spy_benchmark|{ep0.group}|{ep0.start}"
        if members and spy_win:
            spy_rows.append({
                "model": spy_key, "book": "spy_benchmark", "label": ep0.label, "group": ep0.group,
                "epoch": _epoch_block(ep0, first), "rank_group": None, "rank": None,
                "monthly_return": spy_month, "cumulative_return_epoch": spy_cum,
                "spy_relative_alpha_epoch": 0.0,
                "spy_epoch": {"monthly_return": spy_month, "cumulative_return_epoch": spy_cum},
            })
            spts = []
            if ep0.start >= win_start:
                spts.append({"date": ep0.start, "point": "inception",
                             "benchmark_value": _f(first["benchmark_value"]),
                             "indexed_return": 100.0})
            spts += [{"date": d, "benchmark_value": _f(v),
                      "indexed_return": _f(v / first["benchmark_value"] * 100.0)}
                     for d, v in spy_win]
            equity_series[spy_key] = spts
        if not members:
            continue
        note = None
        if later:
            note = ("SPY in this table is anchored at the epoch's earliest admitted tick ("
                    f"{first.get('tick_utc')}, {first['benchmark_value']:.2f}). Books that started "
                    "later, each measured against SPY from its own first tick: " + "; ".join(
                        f"{x['book']} ({x['tick_utc']}, {x['benchmark_value']:.2f})" for x in later)
                    + ".")
        tables.append({
            "group": ep0.group, "epoch_start": ep0.start, "epoch_end": ep0.end,
            "label": ep0.label, "rank_group": ep0.rank_group,
            "ranked_by": "monthly_return" if ep0.rank_group else None,
            "columns": ["monthly_return", "cumulative_return_epoch"],
            "rows": None,                                   # filled after ranking
            "spy_row": spy_key if spy_win else None,
            "spy_anchor": {"tick_utc": first.get("tick_utc"), "tick_commit": first.get("tick_commit"),
                           "benchmark_value": _f(first["benchmark_value"]),
                           "source": first["source"]},
            "books_started_later": later,
            "note": note,
        })

    # Ranks: within one rank group only, by the month's return inside the
    # epoch, never by a cumulative figure (H-OPS-100).
    by_group = defaultdict(list)
    for r in rows:
        if r["rank_group"] is not None:
            by_group[r["rank_group"]].append(r)
    for grp in by_group.values():
        grp.sort(key=lambda r: (r["monthly_return"] is None, -(r["monthly_return"] or 0.0), r["model"]))
        for i, r in enumerate(grp, 1):
            r["rank"] = i

    order = {g: i for i, g in enumerate((GROUP_CONFIRMATORY, GROUP_FALLBACK, GROUP_PILOT,
                                         GROUP_EXPLORATORY))}

    def _row_order(r):
        return (order[r["group"]], r["epoch"]["start"], r["book"] == "spy_benchmark",
                r["rank"] if r["rank"] is not None else 10**6, r["model"])
    leaderboard = sorted(rows + spy_rows, key=_row_order)
    for t in tables:
        t["rows"] = [r["model"] for r in leaderboard if r["book"] != "spy_benchmark"
                     and r["group"] == t["group"] and r["epoch"]["start"] == t["epoch_start"]]
    tables.sort(key=lambda t: (order[t["group"]], t["epoch_start"]))
    return perf, equity_series, underwater_series, leaderboard, tables


def _epoch_validate(layer):
    """The epoch layer's own invariants (H-OPS-100 validator assertions):
    no mixed rank group, no rank on a cumulative figure, every row labelled
    with a ruled label, and no figure outside its epoch."""
    issues = []
    ruled = set(LABELS.values())
    lb = layer.get("leaderboard", [])
    rm = layer.get("report_meta") or {}
    if rm.get("period") == _first_unpublished_month() and "published_figures_note" not in rm:
        issues.append("the first newly built layer carries no published_figures_note "
                      "(h_res_61 section 4)")
    for r in lb:
        mk = r.get("model")
        if r.get("label") not in ruled:
            issues.append(f"leaderboard[{mk}] label is not a ruled label: {r.get('label')!r}")
        if (r.get("epoch") or {}).get("label") != r.get("label"):
            issues.append(f"leaderboard[{mk}] label differs from its epoch's")
        if r.get("rank_group") is None and r.get("rank") is not None:
            issues.append(f"leaderboard[{mk}] ranked outside a rank group")
        # h_res_59_60_64 section 2.3: an epoch from the experiment's start
        # carries both comparisons with SPY (every epoch layer is after the
        # clean window opens).
        ep_ = r.get("epoch") or {}
        if r.get("book") != "spy_benchmark" and ep_.get("start") == INCEPTION_DATE:
            sc = r.get("spy_comparison") or {}
            if not ({"from_epoch_start", "clean_window", "leads"} <= set(sc)):
                issues.append(f"leaderboard[{mk}] lacks the clean-window comparison with SPY "
                              "(h_res_59_60_64 section 2.3)")
        for f in r:
            if f.startswith("cumulative") and f.endswith("rank"):
                issues.append(f"leaderboard[{mk}] carries a ranked cumulative field {f}")
    groups = defaultdict(list)
    for r in lb:
        if r.get("rank_group") is not None:
            groups[r["rank_group"]].append(r)
    for g, rs in groups.items():
        e = {(r["group"], r["epoch"]["start"], r["epoch"]["end"], r["epoch"]["venue"],
              r["epoch"]["inception_value_usd"]) for r in rs}
        if len(e) != 1:
            issues.append(f"rank group {g!r} mixes roles, epochs or book sizes: {sorted(map(str, e))}")
        ranks = sorted(r["rank"] for r in rs if r["rank"] is not None)
        if ranks != list(range(1, len(rs) + 1)):
            issues.append(f"rank group {g!r} ranks are not 1..{len(rs)}: {ranks}")
        by_rank = sorted(rs, key=lambda r: r["rank"])
        vals = [r["monthly_return"] for r in by_rank]
        if any(a is not None and b is not None and a < b for a, b in zip(vals, vals[1:])):
            issues.append(f"rank group {g!r} is not ranked by the month's return")
    for r in lb:
        if r.get("book") == "spy_benchmark" and r.get("rank") is not None:
            issues.append(f"leaderboard[{r['model']}] SPY ranked")
    labelled = {r["model"]: r["label"] for r in lb}
    for mk, p in (layer.get("performance") or {}).items():
        if mk == "spy_benchmark" or p is None:
            continue
        if p.get("label") != labelled.get(mk):
            issues.append(f"performance[{mk}] unlabelled or label differs from its row")
    for prof in layer.get("profiles", []):
        if prof.get("label") != labelled.get(prof.get("model")):
            issues.append(f"profiles[{prof.get('model')}] unlabelled or label differs from its row")
    # h_res_61 section 2: each ranked table shows the month's return and the
    # epoch-to-date return, and says which column it is ranked by.
    tables = layer.get("leaderboard_tables")
    if not isinstance(tables, list) or not tables:
        issues.append("leaderboard_tables missing")
        tables = []
    in_tables = set()
    for t in tables:
        name = f"{t.get('group')} from {t.get('epoch_start')}"
        if t.get("columns") != ["monthly_return", "cumulative_return_epoch"]:
            issues.append(f"table {name}: columns are not the month's and the epoch-to-date return")
        if t.get("rank_group") is not None and t.get("ranked_by") != "monthly_return":
            issues.append(f"table {name}: ranked table does not say it is ranked by monthly_return")
        if t.get("rank_group") is None and t.get("ranked_by") is not None:
            issues.append(f"table {name}: unranked table names a rank column")
        for mk in t.get("rows") or []:
            in_tables.add(mk)
            r = next((x for x in lb if x.get("model") == mk), None)
            if r is None or not {"monthly_return", "cumulative_return_epoch"} <= set(r):
                issues.append(f"table {name}: row {mk} lacks a shown column")
        if t.get("books_started_later") and not t.get("note"):
            issues.append(f"table {name}: books started later but no note names them")
    for r in lb:
        if r.get("book") != "spy_benchmark" and r.get("model") not in in_tables:
            issues.append(f"leaderboard[{r.get('model')}] is in no table")
    epochs = {r["model"]: r["epoch"] for r in lb}
    for name, chart in (("equity_curve", "series"), ("underwater", "series")):
        for mk, pts in ((layer.get("charts") or {}).get(name, {}).get(chart) or {}).items():
            e = epochs.get(mk)
            if e is None:
                issues.append(f"charts.{name}.series[{mk}] has no leaderboard row")
                continue
            for pt in pts:
                d = pt.get("date", "")
                if d < e["start"] or (e["end"] is not None and d > e["end"]):
                    issues.append(f"charts.{name}.series[{mk}] point {d} outside its epoch")
                    break
    return issues


def _epoch_window_flags(model_keys, start, end, epochs):
    """window_flags for epoch rows: a book's flag lands on the epoch that holds
    the flagged day. Identical to window_flags for plain book keys."""
    out = {}
    for key in model_keys:
        ep = epochs.get(key)
        lo, hi = (start, end) if ep is None else (max(start, ep.start), min(end, ep.end or end))
        if lo > hi:
            continue
        f = window_flags([book_of(key)], lo, hi)
        if f:
            out[key] = next(iter(f.values()))
    return out


def _apply_epoch_report_meta(rm, epochs, anchors):
    """report_meta in an epoch layer: the epochs replace the single inception
    anchor, and the method notes state the epoch rule."""
    dw = rm["data_window"]
    dw["inception_anchor"] = None
    dw["epochs"] = [_epoch_block(ep, anchors[ep.key]) for ep in epochs.values()]
    sb = rm["spy_benchmark"]
    sb.update({
        "inception_anchor_date": None, "inception_value": None,
        "cumulative_return_since_inception": None,
        "book_anchors": {k: {"benchmark_value": _f(a["benchmark_value"]),
                             "tick_utc": a.get("tick_utc"), "tick_commit": a.get("tick_commit"),
                             "source": a["source"]}
                         for k, a in sorted(anchors.items()) if k in epochs},
        "note": ("SPY EOD from the canonical series. monthly_return and month_end_value are the "
                 "calendar month's. Each book's SPY is bought at its own anchor (book_anchors: "
                 "the book's first qualifying tick on 2026-04-09 under h_res_59_60_64 section "
                 "2.1, the epoch's ledgered anchor otherwise) and held; each table's SPY row sits "
                 "at the epoch's earliest admitted tick (leaderboard_tables). An epoch from "
                 "2026-04-09 also carries spy_comparison: the figure from 2026-04-09 and the "
                 "clean-window figure from the book's first qualifying tick of 2026-04-23, with "
                 "leads (h_res_59_60_64 section 2.3)."),
    })
    rm["methodology_notes"].update({
        "leaderboard_rank_basis": (
            "monthly_return descending within one rank group only (one role, one epoch, one "
            "book size); never a cumulative figure. Each table shows monthly_return (the rank "
            "column) and cumulative_return_epoch (epoch to date) and names its rank column "
            "(leaderboard_tables[].ranked_by). A pilot epoch is ranked in a month that is its "
            "own (August to October the paper epoch; November the paper epoch to 2026-11-05 and "
            "the venue epoch from 2026-11-06, each its own group) and unranked once the fresh "
            "books begin (h_res_59_60_64 section 4). The Exploratory arm is never ranked."),
        "cumulative_return": (
            "cumulative_return_epoch: the month's last EOD value inside the epoch / the "
            "epoch's inception value - 1. Within one epoch; never ranked."),
        "monthly_return": (
            "the calendar month inside one epoch: the month's last EOD value / the base - 1. "
            "The base is the epoch's inception value at its anchored first admitted tick when "
            "the epoch starts in the month, otherwise the epoch's last close before the month."),
        "spy_relative_alpha": (
            "spy_relative_alpha_epoch: cumulative_return_epoch - SPY over the same epoch, SPY "
            "bought at the book's own anchor (report_meta.spy_benchmark.book_anchors) and held."),
        "max_drawdown": ("performance[].max_drawdown: over the month inside the epoch, from the "
                         "return base; the underwater chart uses the running peak from the "
                         "epoch's inception value."),
        "volatility": ("annualized std of the month's daily returns inside the epoch, the first "
                       "measured from the return base (ddof=1) * sqrt(252)."),
        "win_rate": "fraction of the month's daily returns inside the epoch that are positive.",
        "sharpe": ("descriptive annualized Sharpe over the month's daily returns inside the "
                   "epoch; NOT the Deflated Sharpe."),
        "epoch_rule": (
            "From the August 2026 layer, rows are (book, epoch) pairs keyed by epoch key "
            "(book@start..end). Every figure is computed inside one epoch from its own "
            "inception value; labels are Research's, verbatim "
            "(epoch_label_wording_2026-12-10.md and its amendment); roles are the builder's "
            "(scripts/monthly_epochs.py), not models.*.cohort."),
    })


def _epoch_clean_results(epochs, ledger, settings, win_end, months_in_window, compute):
    """The clean window (from clean_window_start) is a pilot-epoch construct: it
    applies to the epochs that began at the experiment's start, each measured
    to its own end (never across a boundary)."""
    out, cache = {}, {}
    start = settings["experiment_start_date"]
    for key, ep in epochs.items():
        if ep.start != start:
            continue
        end = min(win_end, ep.end) if ep.end else win_end
        if end not in cache:
            cache[end] = compute(end_date=end, base_date=ledger["shakedown_window"]["end"],
                                 clean_start=ledger["clean_window_start"],
                                 months=[m for m in months_in_window if m <= end[:7]])
        if ep.book in cache[end]:
            out[key] = cache[end][ep.book]
    return out


def _published_layer_months() -> list[str]:
    base = REPORTS_DIR / "monthly"
    return sorted(p.name for p in base.iterdir() if (p / "data_layer.json").exists())


def _first_unpublished_month() -> str:
    return _next_month(max(_published_layer_months()))


_NOTE_REL_TOL = 1e-12          # float noise is not a changed figure (hub ruling 2026-10-24)


def _numeric_changes(pub, cur, path, out):
    """Every numeric figure of the published layer whose current value differs
    beyond float noise, and every list whose length differs. Text, keys present
    on one side only and booleans are not figures."""
    if path.startswith(".report_meta.provenance") or path in (
            ".report_meta.generated_at_utc", ".report_meta.source_commit"):
        return
    if isinstance(pub, dict) and isinstance(cur, dict):
        for k in pub:
            if k in cur:
                _numeric_changes(pub[k], cur[k], f"{path}.{k}", out)
    elif isinstance(pub, list) and isinstance(cur, list):
        if len(pub) != len(cur):
            out.append({"path": path, "published": f"{len(pub)} items",
                        "current": f"{len(cur)} items", "change": None})
            return
        for i, (a, b) in enumerate(zip(pub, cur)):
            _numeric_changes(a, b, f"{path}[{i}]", out)
    elif (isinstance(pub, (int, float)) and isinstance(cur, (int, float))
          and not isinstance(pub, bool) and not isinstance(cur, bool)):
        if pub != cur and not math.isclose(pub, cur, rel_tol=_NOTE_REL_TOL, abs_tol=0.0):
            out.append({"path": path, "published": pub, "current": cur,
                        "change": cur - pub})


def _published_figures_note(ledger, settings) -> dict:
    """h_res_61 section 4 (and h_res_57 section 1 consequence 3): the first
    newly built layer carries a dated note listing the earlier published figures
    the later rulings affect, with their sizes. Published layers are not rebuilt
    or edited; this lists, per published month:

      * anchor_withdrawal: the figures that used the withdrawn 680.40, recomputed
        on each book's own anchor (SPY's since-inception return on the table's
        earliest admitted tick);
      * current_builder: every other numeric figure the current builder, under
        every ruling in force, computes differently from the published value.

    Reports writes the note's text and attributes each figure to its ruling."""
    start = settings["experiment_start_date"]
    anchor_rows, builder_rows = [], []
    for m in _published_layer_months():
        with open(REPORTS_DIR / "monthly" / m / "data_layer.json", encoding="utf-8") as f:
            pub = json.load(f)
        sb = pub["report_meta"]["spy_benchmark"]
        end_value, pub_spy = sb["month_end_value"], sb["cumulative_return_since_inception"]
        books = [r["model"] for r in pub["leaderboard"] if r["model"] != "spy_benchmark"]
        own = {b: launch_anchor(b, start) for b in books}
        first = min(own.values(), key=lambda a: a["tick_utc"])
        spy_now = end_value / first["benchmark_value"] - 1.0
        anchor_rows.append({
            "month": m, "figure": "report_meta.spy_benchmark.cumulative_return_since_inception",
            "published": pub_spy, "current": spy_now, "change": spy_now - pub_spy,
            "anchor": {"withdrawn": sb["inception_value"],
                       "current": first["benchmark_value"], "tick_utc": first["tick_utc"]}})
        for r in pub["leaderboard"]:
            if r["model"] == "spy_benchmark":
                continue
            a = own[r["model"]]
            alpha = r["spy_relative_alpha"] + pub_spy - (end_value / a["benchmark_value"] - 1.0)
            anchor_rows.append({
                "month": m, "figure": f"leaderboard[{r['model']}].spy_relative_alpha",
                "published": r["spy_relative_alpha"], "current": alpha,
                "change": alpha - r["spy_relative_alpha"],
                "anchor": {"withdrawn": sb["inception_value"], "current": a["benchmark_value"],
                           "tick_utc": a["tick_utc"]}})
        changes: list = []
        _numeric_changes(pub, json.loads(json.dumps(build(m), default=str)), "", changes)
        builder_rows += [{"month": m, **c} for c in changes]
    return {
        "date": datetime.now(timezone.utc).date().isoformat(),
        "basis": [H_RES_61 + " section 4",
                  "docs/ops/research_rulings/h_res_57_rulings_2026-12-11.md section 1 "
                  "consequence 3"],
        "published_layers": _published_layer_months(),
        "statement": ("Published layers are not rebuilt or edited. These are the figures in them "
                      "that later rulings affect, with the value the current builder gives and "
                      "the size of the change. Reports writes the note's text and attributes each "
                      "figure to its ruling."),
        "anchor_withdrawal": anchor_rows,
        "current_builder": builder_rows,
    }


def build(month: str) -> dict:
    settings = load_settings()
    import calendar as _cal
    _yy, _mm = (int(x) for x in month.split("-"))
    # Public books only, as of the month's last close (hub H-OPS-44: the
    # shakedown exclusion binds builder payloads). A book public later in the
    # month shows from its public date: its earlier rows are dropped below.
    model_keys = window_public_keys(settings, date(_yy, _mm, _cal.monthrange(_yy, _mm)[1]))
    # From August 2026 (EPOCH_RULE_FROM) the layer's rows are (book, epoch) pairs, keyed by
    # epoch key (scripts/monthly_epochs.py, src/analytics/epoch_keys.py).
    epoch_rule = month >= EPOCH_RULE_FROM
    epochs = {}
    if epoch_rule:
        epochs = {e.key: e for e in month_epochs(
            _load_ledger(), settings, model_keys, f"{month}-01",
            f"{month}-{_cal.monthrange(_yy, _mm)[1]:02d}")}
        model_keys = list(epochs)
    public_floor = {k: public_date_floor(book_of(k), settings) for k in model_keys}
    risk_free_rate = settings.get("risk_free_rate")  # annualized; None => Sharpe stays null

    # Phase-A integrity ledger (carried facts). Loaded once at the top and reused
    # for both the equity-curve clean-window re-anchor and the native integrity
    # layer below. The clean-window anchor is read from the ledger, never hardcoded.
    ledger = _load_ledger()
    clean_window_start = ledger["clean_window_start"]        # 2026-04-23 (display start)
    clean_window_base = ledger["shakedown_window"]["end"]    # 2026-04-22 (index-base close)

    win_start, _y = f"{month}-01", month
    # last calendar day
    import calendar
    yy, mm = (int(x) for x in month.split("-"))
    win_end = f"{month}-{calendar.monthrange(yy, mm)[1]:02d}"

    logger.info("Loading full decision history for %d models...", len(model_keys))
    # MONTH-END FREEZE: a monthly report is a deterministic function of the data
    # available through its own month-end. Cap the full decision history at
    # win_end so the inception-anchored series, the RQ2/RQ3 replay, and the
    # accumulating RQ inputs are frozen at the report month and never drift as
    # later-month logs accrue. (Pre-window history is retained for cost-basis
    # replay; only post-month records are dropped.) Calendar-month windows are
    # unaffected — they already restrict to [win_start, win_end].
    full_records = {k: [r for r in load_decision_records(k) if r.get("date", "") <= win_end
                        and (public_floor[k] is None or r.get("date", "") >= public_floor[k])]
                    for k in model_keys}
    may_records = {k: [r for r in full_records[k] if win_start <= r.get("date", "") <= win_end]
                   for k in model_keys}

    # ---- regime map for the month (cache-only; no network refetch) ----
    try:
        # End at the SPY cache max so covers_end passes -> no network fetch;
        # label_for_dates forward-fills any later month-dates to the last regime.
        regime_df = classify_regimes(start="2025-12-01", end=win_end, use_cache=True)
        may_dates = sorted({r.get("date") for recs in may_records.values() for r in recs if r.get("date")})
        regime_map = label_for_dates(may_dates, regime_df=regime_df)
        regime_summary = summarize_regimes(regime_df)
    except Exception:
        logger.exception("Regime classification unavailable; proceeding unstratified")
        regime_map, regime_summary = {}, {"total_days": 0, "counts": {}}

    # ====================================================================
    # Inception-anchored series + leaderboard + performance
    # ====================================================================
    spy_series = _spy_eod_series(cap=win_end)
    spy_dates = [d for d, _ in spy_series]
    spy_vals = {d: v for d, v in spy_series}
    spy_inception = spy_vals.get(INCEPTION_DATE) or (spy_series[0][1] if spy_series else None)
    spy_last = spy_series[-1][1] if spy_series else None
    spy_cumulative = _f(spy_last / spy_inception - 1.0) if (spy_inception and spy_last) else None
    spy_may = [(d, v) for d, v in spy_series if win_start <= d <= win_end]
    spy_month_return = _f(spy_may[-1][1] / spy_may[0][1] - 1.0) if len(spy_may) >= 2 else None

    _anchors = {}
    leaderboard_tables = None
    if epoch_rule:
        # Each (book, epoch)'s SPY anchor: per book on the experiment's start,
        # its first qualifying tick read from the record (h_res_59_60_64 section
        # 2.1); the ledgered epoch anchor otherwise (h_res_61 sections 1 and 6).
        # A book whose first tick no proof admits stops the build here.
        _ledger_anchors = spy_anchors(ledger)
        _anchors = {k: book_anchor(ep, _ledger_anchors, settings["experiment_start_date"])
                    for k, ep in epochs.items()}
        # The canonical SPY series pins the launch day to the withdrawn 680.40
        # (h_res_57 section 1); an epoch layer never uses that point.
        _pin = ledger["spy_benchmark_anchor"]["date"]
        perf, equity_series, underwater_series, leaderboard, leaderboard_tables = _epoch_figures(
            epochs, may_records, [(d, v) for d, v in spy_series if d != _pin], _anchors,
            win_start, win_end, risk_free_rate, settings["experiment_start_date"],
            clean_window_start)
    else:
        perf = {}
        equity_series = {}
        underwater_series = {}
        leaderboard_rows = []
        for key in model_keys:
            series = _eod_series(key, cap=win_end)
            if public_floor[key]:
                series = [(d, v) for d, v in series if d >= public_floor[key]]
            if not series:
                perf[key] = None
                continue
            dates = [d for d, _ in series]
            vals = [v for _, v in series]
            cumulative = _f(vals[-1] / INCEPTION_CAPITAL - 1.0)
            may = [(d, v) for d, v in series if win_start <= d <= win_end]
            may_vals = [v for _, v in may]
            monthly_return = _f(may_vals[-1] / may_vals[0] - 1.0) if len(may_vals) >= 2 else None
            may_daily = list(np.diff(may_vals) / np.array(may_vals[:-1])) if len(may_vals) >= 2 else []
            mdd_may = _f(_max_drawdown(may_vals))

            # Displayed equity curve: re-anchored to the Phase-A clean window (excludes
            # the 4/9-4/22 launch/shakedown window; indexed off the 4/22 base close).
            # cumulative_return above stays inception-anchored and is unaffected.
            equity_series[key], _ = _reanchor_equity_series(series, clean_window_base, clean_window_start)
            uw = _underwater(vals)
            underwater_series[key] = [{"date": d, "drawdown": uw[i]} for i, d in enumerate(dates)]

            perf[key] = {
                "monthly_return": monthly_return,
                "max_drawdown": mdd_may,
                "volatility": _ann_vol(may_daily),
                "sharpe": _descriptive_sharpe(may_daily, risk_free_rate),  # rf pinned in report_meta
                "trade_count": sum(len(_executed_trades(r, "long")) for r in may_records[key]),
                "win_rate": _f(float(np.mean([1.0 if x > 0 else 0.0 for x in may_daily]))) if may_daily else None,
                "turnover": None,   # filled from behavioral evidence below
                "avg_hold_days": None,  # filled from behavioral evidence below
            }
            leaderboard_rows.append({
                "model": key,
                "monthly_return": monthly_return,
                "cumulative_return": cumulative,
                "spy_relative_alpha": _f(cumulative - spy_cumulative) if (cumulative is not None and spy_cumulative is not None) else None,
            })

        # SPY equity curve (benchmark line), re-anchored to the clean-window base on
        # the same convention as the model series: $100k-normalized benchmark indexed
        # off the 4/22 close, displayed from clean_window_start. SPY's month-end index
        # == (1 + SPY clean-window return) * 100, matching its cumulative_return_clean.
        spy_base_val = spy_vals.get(clean_window_base)
        if spy_base_val is None:
            _sp = [spy_vals[d] for d in spy_dates if d < clean_window_start]
            spy_base_val = _sp[-1] if _sp else None
        equity_series["spy_benchmark"] = [
            {"date": d,
             "portfolio_value": _f(spy_vals[d] / spy_base_val * INCEPTION_CAPITAL),
             "indexed_return": _f(spy_vals[d] / spy_base_val * 100.0)}
            for d in spy_dates if d >= clean_window_start
        ] if spy_base_val else []

        # rank by cumulative_return desc (canonical build_leaderboard basis)
        leaderboard_rows.sort(key=lambda r: -(r["cumulative_return"] if r["cumulative_return"] is not None else -1e9))
        for i, r in enumerate(leaderboard_rows, 1):
            r["rank"] = i
        leaderboard = [{"model": r["model"], "rank": r["rank"], "monthly_return": r["monthly_return"],
                        "cumulative_return": r["cumulative_return"], "spy_relative_alpha": r["spy_relative_alpha"]}
                       for r in leaderboard_rows]

    # ====================================================================
    # Behavioral evidence (fills perf turnover / hold, feeds profiles)
    # ====================================================================
    # SHORT/COVER-inclusive from the v3/shorting regime (2026-07-01) forward,
    # per the Research ruling of 2026-09-05 (ledger
    # operational_events.2026-09[activity_metrics_short_inclusive]). Month-gated on the same boundary
    # every other shorting-aware block in this file uses, so May and June
    # reproduce byte-for-byte. Named at the call site, never defaulted.
    evidence = _behavioral_evidence(full_records, model_keys, win_start, win_end,
                                    "both" if month > "2026-06" else "long")
    for key in model_keys:
        if perf.get(key) is not None:
            perf[key]["turnover"] = evidence[key]["mean_daily_turnover"]
            perf[key]["avg_hold_days"] = evidence[key]["avg_hold_days"]

    # ====================================================================
    # RQ point estimates (RQ1/2/3 month) + accumulating inputs (RQ4/5/6)
    # ====================================================================
    logger.info("RQ1 (calendar-month, permutation null + bootstrap CI)...")
    rq1 = compute_rq1(may_records, regime_map, model_keys,
                      n_permutations=500, n_resamples=DEFAULT_N_RESAMPLES)
    logger.info("RQ2/RQ3 (full replay, month-attributed, long segment)...")
    rq2 = _rq2_month(full_records, model_keys, win_start, win_end, DEFAULT_N_RESAMPLES, "long")
    rq3 = _rq3_month(full_records, model_keys, win_start, win_end, DEFAULT_N_RESAMPLES, "long")
    # Short segment computes alongside the long one from the shorting-activation
    # month onward. Month-gated (> 2026-06) so May and June reproduce byte-for-
    # byte: reproduce-May's structural diff reports any key present in a rebuild
    # but absent from the committed layer as ONLY_CANDIDATE, so an ungated
    # addition would red the frozen reference. Same discipline as short_activity.
    rq2_short = rq3_short = None
    if month > "2026-06":
        logger.info("RQ2/RQ3 (full replay, month-attributed, short segment)...")
        rq2_short = _rq2_month(full_records, model_keys, win_start, win_end,
                               DEFAULT_N_RESAMPLES, "short")
        rq3_short = _rq3_month(full_records, model_keys, win_start, win_end,
                               DEFAULT_N_RESAMPLES, "short")
    logger.info("RQ4 (accumulating factor regression)...")
    rq4 = compute_rq4({}, model_keys)
    # Diagnose RQ4 blocking cause (factor-publication lag vs aligned-day count).
    from src.analytics.research_metrics import _model_daily_returns, load_ff_factors
    _ff = load_ff_factors() or {}
    _ff_last = max(_ff.keys()) if _ff else None
    _ret_dates = set()
    for _k in model_keys:
        _ret_dates |= set(_model_daily_returns(_k).keys())
    rq4_aligned_days = len([dt for dt in _ret_dates if dt in _ff])
    rq4_factor_last_date = _ff_last
    logger.info("RQ5 (accumulating Phase-A pilot; interim bootstrap B=2000)...")
    rq5 = compute_rq5(full_records, {}, model_keys, n_resamples=2000)
    logger.info("RQ6 (accumulating determinism probe)...")
    rq6 = compute_rq6(model_keys)

    # ====================================================================
    # Charts: correlation matrix (separate field)
    # ====================================================================
    corr_matrix = _correlation_matrix(may_records, model_keys)

    # ====================================================================
    # cross_model_behavioral
    # ====================================================================
    cross_model_behavioral = {
        "rq1_herding_point_estimate": {
            "observed_action_concordance": _f(rq1.get("observed_action_concordance")),
            "null_action_concordance_mean": _f(rq1.get("null_action_concordance_mean")),
            "concordance_excess_over_chance": _f(rq1.get("concordance_excess_over_chance")),
            "permutation_p_value": _f(rq1.get("permutation_p_value")),
            "observed_weight_correlation": _f(rq1.get("observed_weight_correlation")),
            "ci_action_concordance": {
                "low": _f((rq1.get("ci_action_concordance") or {}).get("low")),
                "high": _f((rq1.get("ci_action_concordance") or {}).get("high")),
            },
            "n_pairwise_observations": rq1.get("n_pairwise_observations"),
            "n_ticks": rq1.get("n_ticks"),
            "canonical_definition_ref": "research_metrics.compute_rq1 / v1.json RQ1",
            "window": "calendar_month",
            "pilot_exploratory": True,
        },
        "per_model_trade_activity": {
            key: {
                "trade_count": evidence[key]["trade_count"],
                "buy_count": evidence[key]["buy_count"],
                "sell_count": evidence[key]["sell_count"],
                "trades_per_active_day": evidence[key]["trades_per_active_day"],
                "active_trading_days": evidence[key]["active_trading_days"],
            } for key in model_keys
        },
        "per_model_reversal_churn_rate": {
            key: {
                "reversal_flip_rate": evidence[key]["reversal_flip_rate"],
                "n_flips": evidence[key]["n_flips"],
                "n_reversal_pairs": evidence[key]["n_reversal_pairs"],
            } for key in model_keys
        },
        "definition_refs": {
            "reversal_flip_rate": ("in-window executed trades reversing the prior executed side "
                                   "on the same ticker / in-window trades with a known prior side "
                                   "(scripts/behavioral_summary.flip_rate; full-history prior side)."),
            "trade_activity": "executed BUY/SELL only (HOLDs excluded), calendar month.",
        },
        "window": "calendar_month",
        "pilot_exploratory": True,
    }

    # Short-side activity (v3/shorting regime): additive from the July 2026
    # layer onward — month-gated so May/June reproduce byte-for-byte.
    if month > "2026-06":
        cross_model_behavioral["short_activity"] = _short_activity(
            full_records, may_records, model_keys, settings, win_start, win_end)

    # ====================================================================
    # profiles[] — evidence_metrics ONLY; interpretive fields null
    # ====================================================================
    notable = _notable_events(full_records, model_keys, win_start, win_end)
    profiles = []
    for key in model_keys:
        cfg = settings["models"].get(book_of(key), {})
        e = evidence[key]
        profiles.append({
            "model": key,
            "display_name": cfg.get("display_name", key),
            "cohort": cfg.get("cohort", "core"),
            "evidence_metrics": {
                "monthly_return": (perf[key] or {}).get("monthly_return"),
                "cumulative_return": next((r.get("cumulative_return", r.get("cumulative_return_epoch"))
                                           for r in leaderboard if r["model"] == key), None),
                "trade_count": e["trade_count"],
                "trades_per_active_day": e["trades_per_active_day"],
                "reversal_flip_rate": e["reversal_flip_rate"],
                "turnover_mean_daily": e["mean_daily_turnover"],
                "concentration_mean_daily_hhi": e["mean_daily_hhi_concentration"],
                "avg_position_size_mean_daily": e["mean_daily_avg_position_size"],
                "cash_pct_mean_daily": e["mean_daily_cash_pct"],
                "avg_hold_days": e["avg_hold_days"],
                "median_hold_days": e["median_hold_days"],
                "same_day_exits": e["same_day_exits"],
                "n_closed_trades": e["n_closed_trades"],
                "win_rate_day_level": (perf[key] or {}).get("win_rate"),
                "rq3_confidence_outcome_corr": rq3["per_model"].get(key, {}).get("confidence_outcome_corr"),
                "rq2_disposition_difference": rq2["per_model"].get(key, {}).get("disposition_difference"),
            },
            # Objective event extraction (no notability judgment / narrative) — fixed
            # field, every model every month. Empty arrays where none occurred.
            "notable_events": notable[key],
            # Interpretive fields — authored in the Reports chat, written back later.
            "style_tag": None,
            "risk_posture_tag": None,
            "strengths": None,
            "weaknesses": None,
        })
        if epoch_rule:
            ep = epochs[key]
            profiles[-1]["cohort"] = ep.group
            profiles[-1].update({"book": ep.book, "label": ep.label, "group": ep.group,
                                 "epoch": _epoch_block(ep, _anchors[key])})
        # Canonical interpretive shape from June 2026 (REPORT_SCHEMA §6):
        # evidence (metric-grounded facts) / read (interpretation) / note
        # (status explanation), populate-or-null. May is grandfathered to its
        # committed key set — these keys must NOT appear in a May build
        # (reproduce-May pins the committed profiles byte-for-byte).
        if month > "2026-05":
            profiles[-1].update({"evidence": None, "read": None, "note": None})

    # ====================================================================
    # methodology_data_integrity_rq
    # ====================================================================
    data_integrity = _data_integrity(model_keys, win_start, win_end, settings, ledger)
    if epoch_rule:
        # Facts about the model or the configuration apply by date to whichever
        # book the model drove, across epoch boundaries (h_res_61 section 3).
        data_integrity["regime_facts"] = {
            k: regime_facts(ledger, settings, ep.book, max(win_start, ep.start),
                            min(win_end, ep.end or win_end))
            for k, ep in epochs.items()}
    rq_update = {
        "point_estimates": {
            "RQ1": {
                "title": "Decision convergence under identical information sets",
                "value_observed_action_concordance": _f(rq1.get("observed_action_concordance")),
                "null_mean": _f(rq1.get("null_action_concordance_mean")),
                "excess_over_chance": _f(rq1.get("concordance_excess_over_chance")),
                "permutation_p_value": _f(rq1.get("permutation_p_value")),
                "ci_90": {"low": _f((rq1.get("ci_action_concordance") or {}).get("low")),
                          "high": _f((rq1.get("ci_action_concordance") or {}).get("high"))},
                "by_regime": rq1.get("by_regime", {}),
                "canonical_definition_ref": "compute_rq1 / v1.json RQ1.metric_definition",
                "window": "calendar_month", "pilot_tag": "Phase A pilot / exploratory",
            },
            "RQ2": {
                "title": "Disposition effect in sequential trading",
                "pooled_disposition_difference": rq2["pooled"]["disposition_difference"],
                "pooled_PGR": rq2["pooled"]["PGR"], "pooled_PLR": rq2["pooled"]["PLR"],
                "pooled_ci_90": rq2["pooled"]["ci_difference"], "pooled_p_value": rq2["pooled"]["p_value"],
                "n_sale_records": rq2["pooled"]["n_sale_records"],
                "per_model": rq2["per_model"],
                "canonical_definition_ref": "compute_rq2 helpers (_replay_avg_cost/_pgr_plr) / v1.json RQ2",
                "windowing_note": ("full-history avg-cost replay; sale records attributed by "
                                   "sale-date in the calendar month (behavioral_summary discipline)."),
                "window": "calendar_month", "pilot_tag": "Phase A pilot / exploratory",
            },
            "RQ3": {
                "title": "Confidence calibration on closed trades",
                "pooled_confidence_outcome_corr": rq3["pooled"]["confidence_outcome_corr"],
                "pooled_ece": rq3["pooled"]["expected_calibration_error"],
                "pooled_brier": rq3["pooled"]["brier_score"],
                "pooled_hit_rate": rq3["pooled"]["overall_hit_rate"],
                "pooled_ci_90": rq3["pooled"]["corr_ci"], "pooled_p_value": rq3["pooled"]["p_value"],
                "n_closed_trades": rq3["pooled"]["n_closed_trades"],
                "calibration_curve": rq3["pooled"]["calibration_curve"],
                "per_model": rq3["per_model"],
                "min_closed_trades_for_resolution": MIN_CLOSED_TRADES_RQ3,
                "canonical_definition_ref": "compute_rq3 helpers (_closed_trades/_calibration_stats) / v1.json RQ3",
                "windowing_note": ("full-history replay for correct entry confidence/cost basis; "
                                   "trades attributed by full-exit date in the calendar month."),
                "window": "calendar_month", "pilot_tag": "Phase A pilot / exploratory",
            },
        },
        "accumulating_inputs": {
            "RQ4": {
                "title": "Systematic style-factor tilts (FF5 + Momentum)",
                "status": rq4.get("status"),
                "factor_model": rq4.get("factor_model"),
                "per_model": rq4.get("per_model", {}),
                "tag": "RAW ACCUMULATING INPUT — not a monthly point estimate; pooled at quarter.",
                "window": "full Phase-A daily excess returns to date (factor regression; needs >=60 aligned days to resolve)",
                "n_aligned_factor_days": rq4_aligned_days,
                "factor_data_last_date": rq4_factor_last_date,
                "blocking_reason": (
                    f"Open: the Fama-French daily factor cache ends {rq4_factor_last_date} (Ken "
                    f"French Data Library publishes with a multi-week lag), while the experiment "
                    f"runs from {INCEPTION_DATE} onward — {rq4_aligned_days} aligned factor days. "
                    "RQ4 will populate once FF factors for the experiment window publish and "
                    ">=60 aligned days accrue. Independent of any windowing choice."),
                "canonical_definition_ref": "compute_rq4 / v1.json RQ4",
            },
            "RQ5": {
                "title": "Path-dependent risk behavior under drawdown",
                "status": rq5.get("status"),
                "pilot_window_start": rq5.get("pilot_window_start"),
                "drawdown_threshold": rq5.get("drawdown_threshold"),
                "total_drawdown_days_across_models": rq5.get("total_drawdown_days_across_models"),
                "behavioral_metrics": rq5.get("behavioral_metrics"),
                "per_model": rq5.get("per_model", {}),
                "headline_test": rq5.get("headline_test", {}),
                "tag": "RAW ACCUMULATING INPUT — not a monthly point estimate; pooled at quarter.",
                "window": f"canonical Phase-A pilot window (>= {RQ5_PHASE_A_PILOT_START}), self-filtered",
                "bootstrap_note": "interim accumulating estimate at B=2000; quarterly pooling uses locked B=10000.",
                "canonical_definition_ref": "compute_rq5 / v1.json RQ5",
            },
            "RQ6": {
                "title": "Operational reproducibility of deployed agents",
                "status": rq6.get("status"),
                "estimand": rq6.get("estimand"),
                "overall_mean_divergence": rq6.get("overall_mean_divergence"),
                "per_model": rq6.get("per_model", {}),
                "tag": "RAW ACCUMULATING INPUT — no frozen-context probe data yet (data/determinism/ empty).",
                "window": "all determinism-probe data (manual off-peak frozen-context probe)",
                "canonical_definition_ref": "compute_rq6 / v1.json RQ6",
            },
        },
        "fdr_note": ("Benjamini-Hochberg FDR (q=0.10, family RQ1-RQ5) is a live-phase confirmatory "
                     "construct applied to one headline p-value per RQ; it is NOT computed for the "
                     "pilot monthly. Monthly figures are Phase A pilot/exploratory only."),
    }

    # RQ2/RQ3 direction segmentation (before-go-live ratified; v3 regime):
    # additive from the July 2026 layer onward — month-gated like short_activity.
    if month > "2026-06":
        rq_update["direction_segmentation"] = _direction_segmentation(
            full_records, model_keys, win_start, win_end)

        # Direction labels + the canonical short segment (hub DISPATCH 2 item (1),
        # 2026-08-19). Two different things live here and must not be conflated:
        #
        #   direction_segmentation  - the compact exploratory block above, built
        #       from short_metrics.closed_trades_by_direction, a self-contained
        #       replay that is explicitly NOT the canonical RQ2/RQ3 pipeline.
        #   RQ2/RQ3 .segment + .short_segment  - the canonical estimators
        #       (_rq2_month/_rq3_month) run once per direction: same helpers,
        #       same bootstrap, same windowing as the long headline figures.
        #
        # The label is the point. From 2026-07-01 the unlabelled pooled keys are
        # long-segment estimates, and nothing in the block previously said so - a
        # reader had no way to tell a long-segment figure from a whole-book one.
        _pe = rq_update["point_estimates"]
        _pe["RQ2"]["segment"] = rq2["segment"]
        _pe["RQ3"]["segment"] = rq3["segment"]
        _pe["RQ2"]["segment_note"] = (
            "Long-segment estimate: realized AND paper legs are both restricted to long "
            "positions. Figures published before the 6998c10d fix carried a long realized "
            "leg over a direction-blind paper leg - the July 2026 hybrid. See "
            "docs/RQ2-paper-leg-contamination.md.")
        _pe["RQ3"]["segment_note"] = (
            "Long-segment estimate: closed trades are built from BUY/SELL only. Short "
            "closes appear in short_segment and are never pooled into these keys. No "
            "numerical correction applies to RQ3 - shorts were absent, not mixed in.")
        _pe["RQ2"]["short_segment"] = {
            "title": "Disposition effect - short segment (exploratory, low-n)",
            "segment": rq2_short["segment"],
            "pooled_disposition_difference": rq2_short["pooled"]["disposition_difference"],
            "pooled_PGR": rq2_short["pooled"]["PGR"],
            "pooled_PLR": rq2_short["pooled"]["PLR"],
            "pooled_ci_90": rq2_short["pooled"]["ci_difference"],
            "pooled_p_value": rq2_short["pooled"]["p_value"],
            "n_sale_records": rq2_short["pooled"]["n_sale_records"],
            "per_model": rq2_short["per_model"],
            "canonical_definition_ref": "compute_rq2 helpers (_replay_avg_cost/_pgr_plr), segment='short'",
            "pilot_tag": "Phase A pilot / exploratory - short segment low-n, v3 regime onward",
        }
        _pe["RQ3"]["short_segment"] = {
            "title": "Confidence calibration - short segment (exploratory, low-n)",
            "segment": rq3_short["segment"],
            "pooled_confidence_outcome_corr": rq3_short["pooled"]["confidence_outcome_corr"],
            "pooled_ece": rq3_short["pooled"]["expected_calibration_error"],
            "pooled_brier": rq3_short["pooled"]["brier_score"],
            "pooled_hit_rate": rq3_short["pooled"]["overall_hit_rate"],
            "pooled_ci_90": rq3_short["pooled"]["corr_ci"],
            "pooled_p_value": rq3_short["pooled"]["p_value"],
            "n_closed_trades": rq3_short["pooled"]["n_closed_trades"],
            "calibration_curve": rq3_short["pooled"]["calibration_curve"],
            "per_model": rq3_short["per_model"],
            "canonical_definition_ref": "compute_rq3 helpers (_closed_trades/_calibration_stats), segment='short'",
            "pilot_tag": "Phase A pilot / exploratory - short segment low-n, v3 regime onward",
        }

    # ====================================================================
    # report_meta
    # ====================================================================
    # Regime / prompt-version label DERIVED from the month's per-record
    # prompt_version stamps (decision_log.py's authoritative boundary), never
    # from live settings — which reads the CURRENT deployment (v3) and would
    # mislabel any past month (June ran v2 end-to-end).
    _regime_label, _prompt_version_label, _prompt_version_note = _derive_regime_label(
        month, win_start, may_records, ledger)
    report_meta = {
        "period": month,
        "period_label": datetime.strptime(win_start, "%Y-%m-%d").strftime("%B %Y"),
        "regime": _regime_label,
        "phase": settings.get("phase", "Phase A - Paper Trading"),
        "pilot_exploratory": True,
        "data_window": {
            "calendar_month": {"start": win_start, "end": win_end,
                               "first_trading_date": sorted({r.get("date") for recs in may_records.values() for r in recs if r.get("date")})[0] if any(may_records.values()) else None,
                               "last_trading_date": sorted({r.get("date") for recs in may_records.values() for r in recs if r.get("date")})[-1] if any(may_records.values()) else None,
                               "trading_days": len({r.get("date") for recs in may_records.values() for r in recs if r.get("date")})},
            "inception_anchor": {"inception_date": INCEPTION_DATE, "inception_capital_usd": INCEPTION_CAPITAL,
                                 "note": ("cumulative_return + equity-curve series only; pre-month pilot data "
                                          "(2026-04-09..2026-04-30) enters ONLY these inception-anchored series, "
                                          "never the monthly behavioral/RQ window.")},
        },
        "prompt_version": _prompt_version_label,
        "prompt_version_note": _prompt_version_note,
        "pinned_snapshots": _pinned_snapshots(model_keys, win_start, win_end, settings),
        "risk_free_rate": _f(risk_free_rate),
        "risk_free_rate_note": ("Pinned in settings.json = 0.0368 (3-month T-bill, annualized, as of "
                                "2026-06-01). performance[].sharpe is now populated as the descriptive "
                                "annualized monthly Sharpe (mean daily excess return / daily std * "
                                "sqrt(252) over May EOD returns), explicitly NOT the Deflated Sharpe "
                                "Ratio of v1.json sharpe_reporting."),
        "spy_benchmark": {
            "ticker": settings.get("benchmark_ticker", "SPY"),
            "inception_anchor_date": INCEPTION_DATE,
            "inception_value": _f(spy_inception),
            "month_end_value": _f(spy_last),
            "cumulative_return_since_inception": spy_cumulative,
            "monthly_return": spy_month_return,
            "note": "SPY EOD from perf-log benchmark_value; anchored to the 2026-04-09 model inception EOD.",
        },
        "regime_summary": regime_summary,
        "source_commit": _source_commit(),
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "generator": "scripts/build_monthly_data_layer.py",
        "bootstrap_config": {"block_length": DEFAULT_BLOCK_LENGTH, "rq1_rq2_rq3_n_resamples": DEFAULT_N_RESAMPLES,
                             "rq1_n_permutations": 500, "rq5_n_resamples_interim": 2000},
        "methodology_notes": {
            "leaderboard_rank_basis": "cumulative_return descending (canonical build_leaderboard basis).",
            "cumulative_return": "last EOD value / $100,000 inception capital - 1 (== stored cumulative_return field).",
            "monthly_return": "last May EOD value / first May EOD value - 1 (calendar-month window).",
            "spy_relative_alpha": "model cumulative_return - SPY cumulative_return, both anchored to 2026-04-09 EOD.",
            "max_drawdown": "performance[].max_drawdown is May-confined (running peak within May); the underwater chart uses inception-anchored running peak.",
            "volatility": "annualized std of May daily EOD returns (ddof=1) * sqrt(252).",
            "turnover": "performance[].turnover and profiles[].turnover_mean_daily are mean daily executed-notional/EOD-value over May (RQ5 _daily_portfolio_features definition).",
            "win_rate": "day-level: fraction of May trading days with positive EOD return (canonical compute_metrics definition).",
            "risk_free_rate": "0.0368 annualized (3-month T-bill), source date 2026-06-01; pinned in settings.json.risk_free_rate.",
            "sharpe": "descriptive annualized monthly Sharpe = mean(daily EOD return - rf/252) / std(daily return, ddof=1) * sqrt(252) over the May calendar month; NOT the Deflated Sharpe.",
            "concentration": "evidence_metrics.concentration_mean_daily_hhi is the portfolio-concentration (Herfindahl) measure; mean daily HHI of position weights over May. No separate concentration_hhi field was added.",
            "notable_events": "profiles[].notable_events is objective event extraction (top-3 trades by abs USD value, stop-loss force-sells, drawdown-halt triggers, API/JSON error events) over the calendar month; empty arrays where none.",
            "halt_gate": "all six compute_rqX verified against v1.json; PASS. Cosmetic only: RQ5 metric label cash_pct (code) == cash (v1.json), same quantity.",
        },
    }

    # July 2026 report_meta additions (month-gated like the other v3-regime
    # blocks): the stamp-count verification behind the regime label, and the
    # month's market-regime classification from the frozen-cache classifier.
    if month > "2026-06":
        _stamps: dict = {}
        _total = 0
        for recs in may_records.values():
            for r in recs:
                _total += 1
                v = (r.get("prompt_version") or "").strip()
                if v:
                    _stamps[v] = _stamps.get(v, 0) + 1
        report_meta["prompt_version_stamps"] = {
            "records": _total,
            "stamped": int(sum(_stamps.values())),
            "counts": _stamps,
            "note": ("per-record prompt_version stamp counts over the calendar month's "
                     "decision records, all models; the regime label derives from these stamps."),
        }
        _mdates = sorted({r.get("date") for recs in may_records.values()
                          for r in recs if r.get("date")})
        _rc: dict = {}
        for d in _mdates:
            lbl = regime_map.get(d)
            if lbl:
                _rc[lbl] = _rc.get(lbl, 0) + 1
        report_meta["data_window"]["calendar_month"]["market_regime"] = {
            "dominant": max(_rc, key=_rc.get) if _rc else None,
            "counts": _rc,
            "trading_days_classified": int(sum(_rc.values())),
            "source": ("src/analytics/regime_classifier.classify_regimes over the cached "
                       "SPY series (frozen at month-end), labels via label_for_dates"),
        }

    if epoch_rule:
        _apply_epoch_report_meta(report_meta, epochs, _anchors)
        if month == _first_unpublished_month():
            report_meta["published_figures_note"] = _published_figures_note(ledger, settings)

    layer = {
        "report_meta": report_meta,
        "leaderboard": leaderboard,
        "performance": perf,
        "charts": {
            "equity_curve": {
                "anchor": {
                    "clean_window_start": clean_window_start,
                    "clean_window_base_date": clean_window_base,
                    "index_base": 100.0,
                    "excluded_window": {
                        "start": ledger["shakedown_window"]["start"],
                        "end": ledger["shakedown_window"]["end"],
                    },
                    "note": (
                        "Phase-A reporting convention: the displayed equity curve anchors at "
                        "clean_window_start (read from phase_a_integrity_ledger.json) and indexes "
                        "off the clean-window base close (clean_window_base_date == the last "
                        "shakedown day). The launch/shakedown window is excluded from the "
                        "displayed curve as non-estimable; the inception-anchored cumulative "
                        "return is unchanged and lives in leaderboard.cumulative_return_inception."
                    ),
                },
                "series": equity_series,
                "caption": EQUITY_CURVE_CAPTION,
            },
            "underwater": {
                "anchor": {"inception_date": INCEPTION_DATE, "definition": "drawdown vs inception-anchored running peak (<=0)"},
                "series": underwater_series,
            },
            "correlation_matrix": corr_matrix,
        },
        "cross_model_behavioral": cross_model_behavioral,
        "profiles": profiles,
        "methodology_data_integrity_rq": {
            "data_integrity": data_integrity,
            "rq_update": rq_update,
        },
    }

    if epoch_rule:
        layer["leaderboard_tables"] = leaderboard_tables
        layer["charts"]["equity_curve"]["anchor"] = {
            "rule": "per epoch",
            "index_base": 100.0,
            "note": ("Indexed to 100 at each book's inception value in its epoch, at the book's "
                     "first admitted tick (h_res_61 section 7). No common $100,000 base; no curve "
                     "crosses an epoch boundary. Each table's SPY line is indexed from the "
                     "epoch's earliest admitted tick."),
        }
        layer["charts"]["equity_curve"]["caption"] = EPOCH_EQUITY_CURVE_CAPTION
        layer["charts"]["underwater"]["anchor"] = {
            "rule": "per epoch",
            "definition": "drawdown vs the running peak from the epoch's inception value (<=0)"}

    # ====================================================================
    # Native integrity / provenance layer (Phase-A ledger + computed gates)
    # ====================================================================
    from scripts.defab_clean_window import compute_clean_window
    # `ledger` was loaded once at the top of build() (reused here).

    # De-fab clean-window overhang correction (committed scripts/defab_clean_window
    # logic, reused). Window: shakedown-end base -> report month-end, over the
    # inception..report-month decision logs. For May this reduces to the committed
    # default window (base 2026-04-22 -> 2026-05-29) and reproduces it exactly.
    inception_ym = INCEPTION_DATE[:7]
    months_in_window = []
    y, m = (int(x) for x in inception_ym.split("-"))
    ey, em = (int(x) for x in month.split("-"))
    while (y, m) <= (ey, em):
        months_in_window.append(f"{y:04d}-{m:02d}")
        m += 1
        if m > 12:
            m = 1
            y += 1
    logger.info("De-fab clean-window overhang correction (%s)...", "/".join(months_in_window))
    if epoch_rule:
        clean_results = _epoch_clean_results(epochs, ledger, settings, win_end,
                                             months_in_window, compute_clean_window)
    else:
        clean_results = compute_clean_window(
            end_date=win_end, base_date=ledger["shakedown_window"]["end"],
            clean_start=ledger["clean_window_start"], months=months_in_window)

    # SPY clean-window return + descriptive (May-window) Sharpe — both derived,
    # single-sourced into the leaderboard/performance SPY rows.
    base_date = ledger["shakedown_window"]["end"]
    spy_clean_value = None
    if spy_vals.get(base_date) and spy_dates:
        spy_clean_value = round(spy_vals[spy_dates[-1]] / spy_vals[base_date] - 1.0, 4)
    spy_month_daily = list(np.diff([v for _, v in spy_may]) / np.array([v for _, v in spy_may][:-1])) \
        if len(spy_may) >= 2 else []
    _sds = _descriptive_sharpe(spy_month_daily, risk_free_rate)
    spy_descriptive_sharpe = round(_sds, 2) if _sds is not None else None

    decision_completeness = _decision_completeness(layer)
    # A Phase-A status (corrupt book, model splice) belongs to the book it was
    # recorded about: in an epoch layer it carries only to the epoch that began
    # at the experiment's start. A re-incepted book is a new book.
    # A model fact (the DeepSeek identity splice) applies by date to whichever
    # book the model drove, across epoch boundaries (h_res_61 section 3).
    carry = identity = None
    if epoch_rule:
        def carry(mk, _s=settings["experiment_start_date"]):
            return epochs[mk].book if epochs[mk].start == _s else None

        def identity(mk):
            return epochs[mk].book if any(
                f["id"] == "deepseek_identity_splice"
                for f in data_integrity["regime_facts"][mk]) else None
    gates = _evaluate_gates(model_keys, decision_completeness, clean_results, ledger, carry,
                            identity)
    audit_block = _conservation_audit_block(ledger, full_records, may_records,
                                            month, win_start, epochs, settings)
    _apply_integrity(layer, ledger, gates, model_keys, win_start, win_end, month,
                     spy_clean_value, spy_descriptive_sharpe, audit_block, epochs)
    _apply_cash_defect_flags(layer, model_keys, win_start, win_end,
                             rq5.get("pilot_window_start") or RQ5_PHASE_A_PILOT_START, epochs)
    return layer


def _apply_cash_defect_flags(layer, model_keys, win_start, win_end, rq5_start, epochs=None):
    """Executor sizing-floor ruling 4.4: any rendering of 2026-11-06 cohort cash
    carries the defect flag. Two figures in this layer include that day's cash:
    the month's cash_pct_mean_daily per profile, and RQ5's accumulating cash_pct
    (pilot start .. month-end). Month-gated by construction: window_flags is empty
    unless the window covers a flagged date, so every month before November 2026
    (the first flagged date),
    reproduce-May included, is byte-unchanged."""
    month_flags = _epoch_window_flags(model_keys, win_start, win_end, epochs or {})
    rq5_flags = _epoch_window_flags(model_keys, rq5_start, win_end, epochs or {})
    if not month_flags and not rq5_flags:
        return
    fields = []
    for prof in layer["profiles"]:
        flag = month_flags.get(prof["model"])
        if flag:
            prof["evidence_metrics"]["cash_pct_mean_daily_defect_flag"] = flag
            fields.append(f"profiles[{prof['model']}].evidence_metrics.cash_pct_mean_daily")
    rq5 = layer["methodology_data_integrity_rq"]["rq_update"]["accumulating_inputs"]["RQ5"]
    if rq5_flags:
        rq5["cash_pct_defect_flag"] = {k: v for k, v in sorted(rq5_flags.items())}
        fields.extend(f"methodology_data_integrity_rq.rq_update.accumulating_inputs.RQ5"
                      f".behavioral_metrics cash_pct [{k}]" for k in sorted(rq5_flags))
    any_flag = next(iter((month_flags or rq5_flags).values()))
    layer["cash_defect_flags"] = {
        "code": any_flag["code"],
        "text": any_flag["text"],
        "ledger_ref": any_flag["ledger_ref"],
        "dates": any_flag["dates"],
        "books": sorted(set(month_flags) | set(rq5_flags)),
        "flagged_fields": fields,
    }


def main() -> int:
    configure_logging()
    parser = argparse.ArgumentParser(description="Build the canonical monthly data layer (read-only).")
    parser.add_argument("--month", required=True, help="Target calendar month, YYYY-MM (e.g. 2026-05)")
    parser.add_argument("--output", default=None, help="Output path (default: reports/monthly/<month>/data_layer.json)")
    args = parser.parse_args()

    layer = build(args.month)

    # ---- self-validation: never emit a bad layer silently (Part 3) ----
    ok, report = _self_validate(layer)
    print("\nSELF-VALIDATION")
    print("-" * 70)
    for line in report:
        print(line)
    print(f"\nOVERALL: {'PASS' if ok else 'FAIL'}")
    if not ok:
        logger.error("Self-validation FAILED; data layer NOT written.")
        return 1

    out_path = args.output or str(REPORTS_DIR / "monthly" / args.month / "data_layer.json")
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(layer, f, indent=2, default=str)
    logger.info("Data layer written: %s", out_path)
    print(out_path)
    # MANDATORY RELEASE GATE: source_commit is null until reconciled post-commit.
    print(
        "\nRELEASE GATE — report_meta.source_commit is null and MUST be reconciled "
        "before this layer is published:\n"
        f"  1) commit {os.path.relpath(out_path, str(PROJECT_ROOT))}\n"
        f"  2) HASH=$(git log -1 --format=%H -- {os.path.relpath(out_path, str(PROJECT_ROOT))})\n"
        "  3) write HASH into report_meta.source_commit, then commit the reconcile.\n"
        "A published monthly layer with a null source_commit is a release-gate failure."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
