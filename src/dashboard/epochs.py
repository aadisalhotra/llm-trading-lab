"""Epoch-aware leaderboard tables, closed epochs and anchored SPY for the dashboard.

Governed by h_res_24_rulings_2026-11-30.md section 4.4, h_res_45_rulings_2026-12-07.md
section 3, and dashboard_lane_scope_ruling_2026-12-09.md (sections 1 and 2).

Everything here is READ from configuration and the committed record; nothing is
written per date. That is what lets the 2027-01-04 transition change data, not
code (scope ruling section 2 item 1):

* a book's GROUP comes from configuration: the funded cohort
  (capital_structure.live_cohort_keys) is the confirmatory arms; any other book
  incepted at the registered book capital is a registered fallback; the rest
  (DeepSeek, a $100,000 paper book) is exploratory;
* a book's CURRENT epoch is its state file (performance.book_epoch);
* a CLOSED epoch is a directory of archived state files under
  data/state_archive/, each carrying inception_date, inception_value and
  last_updated; its endpoint is the book's end-of-day row on its last session;
* an epoch's SPY ANCHOR is the benchmark_value of the epoch's first admitted
  intraday tick (the first tick at or after 09:30 ET on the start date), except
  where the integrity ledger already pins the start date (2026-04-09:
  spy_benchmark_anchor, 680.40, the launch day's first real tick; the day's
  earlier rows are a pre-open seed).

No function here changes a book-level figure. Rows come from compute_metrics
unchanged; only rank, alpha, group label and table membership are assigned here.
"""
from __future__ import annotations

import json
import logging
from datetime import datetime, time
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import numpy as np

from ..analytics.performance import _sharpe, _spy_inception_anchor, load_eod_history
from ..config_loader import DATA_DIR, INTRADAY_DIR, book_public, live_cohort_keys

logger = logging.getLogger(__name__)

EASTERN = ZoneInfo("America/New_York")
STATE_ARCHIVE_DIR = DATA_DIR / "state_archive"
SESSION_OPEN = time(9, 30)

GROUP_CONFIRMATORY = "confirmatory"
GROUP_FALLBACK = "fallback"
GROUP_EXPLORATORY = "exploratory"
GROUP_ORDER = (GROUP_CONFIRMATORY, GROUP_FALLBACK, GROUP_EXPLORATORY)

# Table headings. The confirmatory heading for the validation month is Research's
# text verbatim (scope ruling section 1 item 1). The live heading follows
# h_res_24 section 4.4 item 6 ("labelled confirmatory").
HEADING_CONFIRMATORY_VALIDATION = (
    "Confirmatory arms — validation month, broker paper (not confirmatory data)")
HEADING_CONFIRMATORY_LIVE = "Confirmatory arms — live (confirmatory)"
HEADING_FALLBACK = "Registered fallbacks — internal paper"
HEADING_EXPLORATORY = "Exploratory — paper"

# Benchmark basis labels (scope ruling section 2 item 2).
BASIS_PRICE_ONLY = "SPY, price only"
BASIS_TOTAL_RETURN_PENDING = "price only; the registered benchmark is total return"

CALIBRATION_NOTE = ("Descriptive only: each book's trades in its current epoch, bucketed "
                    "by stated confidence. This is not the registered RQ3 estimator.")


# ------------------------------------------------------------------ groups
def book_group(model_key: str, settings: dict[str, Any]) -> str:
    """confirmatory / fallback / exploratory, read from configuration."""
    if model_key in live_cohort_keys(settings):
        return GROUP_CONFIRMATORY
    cfg = (settings.get("models") or {}).get(model_key) or {}
    if cfg.get("inception_capital") == "registered_book_capital":
        return GROUP_FALLBACK
    return GROUP_EXPLORATORY


def is_live_epoch(start: str, settings: dict[str, Any]) -> bool:
    """An epoch starting on or after Phase B's first session is the live phase."""
    return bool(settings.get("phase_b_start_date")) and start >= settings["phase_b_start_date"]


def epoch_label(start: str, group: str, settings: dict[str, Any]) -> str:
    """h_res_24 section 4.4 item 6: the live confirmatory table is labelled
    confirmatory; every table before it is labelled pilot."""
    return "confirmatory" if (group == GROUP_CONFIRMATORY and is_live_epoch(start, settings)) else "pilot"


def table_heading(group: str, start: str, settings: dict[str, Any]) -> str:
    if group == GROUP_CONFIRMATORY:
        return HEADING_CONFIRMATORY_LIVE if is_live_epoch(start, settings) else HEADING_CONFIRMATORY_VALIDATION
    if group == GROUP_FALLBACK:
        return HEADING_FALLBACK
    return f"{HEADING_EXPLORATORY}, since {start}"


def spy_basis(start: str, settings: dict[str, Any]) -> str:
    """Phase A's SPY is price-only. Phase B's registered benchmark is SPY total
    return with pay-date reinvestment; until that series is built, a Phase B
    epoch's SPY is labelled as price only against a total-return registration."""
    return BASIS_TOTAL_RETURN_PENDING if is_live_epoch(start, settings) else BASIS_PRICE_ONLY


# ------------------------------------------------------------------ anchors
def _intraday_first_tick(start: str, intraday_dir: Path | None = None) -> dict[str, Any] | None:
    """The earliest intraday row at or after 09:30 ET on `start` that carries a
    benchmark_value, over every book's intraday file for that date. The tick's
    SPY price is lab-wide (one fetch per tick), so the anchor is the session's
    first admitted tick whichever books a table holds."""
    intraday_dir = intraday_dir or INTRADAY_DIR
    best: tuple[datetime, float, str] | None = None
    if not intraday_dir.exists():
        return None
    for path in sorted(intraday_dir.glob(f"*_{start}.jsonl")):
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                    ts = datetime.fromisoformat(rec["timestamp"])
                except (ValueError, KeyError, json.JSONDecodeError):
                    continue
                if ts.tzinfo is None:
                    ts = ts.replace(tzinfo=EASTERN)
                et = ts.astimezone(EASTERN)
                if et.strftime("%Y-%m-%d") != start or et.time() < SESSION_OPEN:
                    continue
                bv = rec.get("benchmark_value")
                if bv is None or not np.isfinite(float(bv)) or float(bv) <= 0:
                    continue
                if best is None or ts < best[0]:
                    best = (ts, float(bv), rec["timestamp"])
    if best is None:
        return None
    return {"date": start, "benchmark_value": best[1], "timestamp": best[2],
            "source": "intraday_first_tick"}


def epoch_spy_anchor(start: str, intraday_dir: Path | None = None) -> dict[str, Any] | None:
    """The SPY anchor of an epoch starting on `start` (scope ruling section 1 item 4)."""
    pin = _spy_inception_anchor()
    if pin is not None and pin[0] == start:
        return {"date": start, "benchmark_value": float(pin[1]), "timestamp": None,
                "source": "ledger:spy_benchmark_anchor"}
    return _intraday_first_tick(start, intraday_dir)


# ------------------------------------------------------------------ SPY per epoch
def anchored_spy(start: str, capital: float, books: list[str], spy_df: Any,
                 settings: dict[str, Any], end: str | None = None,
                 intraday_dir: Path | None = None) -> dict[str, Any]:
    """SPY bought with `capital` at the epoch's anchor and held, through `end`
    (inclusive) or the latest close. The curve opens with the inception point
    (capital at the anchor), then one point per end-of-day close. Until both an
    anchor and a first close exist, the return is None."""
    anchor = epoch_spy_anchor(start, intraday_dir)
    out: dict[str, Any] = {
        "epoch_start": start, "epoch_end": end, "inception_value": float(capital),
        "books": sorted(books), "anchor": anchor, "basis": spy_basis(start, settings),
        "cumulative_return": None, "curve": [],
    }
    if anchor is None:
        return out
    base = float(anchor["benchmark_value"])
    shares = float(capital) / base
    curve = [{"date": start, "value": float(capital), "benchmark": base, "point": "inception"}]
    if spy_df is not None and len(spy_df):
        win = spy_df[spy_df["date_str"] >= start]
        if end is not None:
            win = win[win["date_str"] <= end]
        for _, r in win.iterrows():
            bv = float(r["benchmark_value"])
            curve.append({"date": r["date_str"], "value": bv * shares, "benchmark": bv})
    out["curve"] = curve
    if len(curve) >= 2:
        out["cumulative_return"] = curve[-1]["value"] / float(capital) - 1.0
    return out


def anchored_spy_benchmarks(epochs: dict[str, tuple[str, float]], spy_df: Any,
                            settings: dict[str, Any],
                            intraday_dir: Path | None = None) -> list[dict[str, Any]]:
    """One anchored SPY series per current epoch among the public books, each over
    that epoch's window and scaled to its inception value (h_res_24 section 4.4
    item 2; scope ruling section 1 item 4)."""
    groups: dict[tuple[str, float], list[str]] = {}
    for key, e in epochs.items():
        groups.setdefault((e[0], float(e[1])), []).append(key)
    return [anchored_spy(start, capital, books, spy_df, settings, intraday_dir=intraday_dir)
            for (start, capital), books in sorted(groups.items())]


def spy_row(spy: dict[str, Any], table_id: str) -> dict[str, Any] | None:
    """A leaderboard SPY row over one table's window, from its anchored series
    (h_res_24 section 4.4 item 2). Same shape as compute_metrics."""
    curve = spy.get("curve") or []
    if len(curve) < 2:
        return None
    values = np.array([p["value"] for p in curve], dtype=float)
    daily = np.diff(values) / values[:-1]
    running_max = np.maximum.accumulate(values)
    return {
        "model_key": "spy_benchmark",
        "window_start": spy["epoch_start"],
        "anchor": spy["anchor"],
        "basis": spy["basis"],
        "days": int(len(values) - 1),
        "cumulative_return": float(spy["cumulative_return"]),
        "daily_pnl_pct": float(daily[-1]) if len(daily) else None,
        "win_rate": float((daily > 0).sum() / len(daily)) if len(daily) else None,
        "sharpe_30d": _sharpe(daily[-30:]) if len(daily) >= 5 else None,
        "sharpe_90d": _sharpe(daily[-90:]) if len(daily) >= 5 else None,
        "max_drawdown": float(((values - running_max) / running_max).min()),
        "alpha_vs_spy": 0.0,
        "streak_count": 0,
        "streak_type": None,
        "current_value": float(values[-1]),
        "current_cash_pct": 0.0,
        "num_positions": 1,
        "halted": False,
        "last_api_success": True,
        "rank": None,
        "cohort": "benchmark",
        "display_name": f"SPY (Benchmark, {spy['basis']})",
        "recent_summaries": [],
        "table": table_id,
    }


def _rank_key(r: dict[str, Any]) -> tuple:
    """build_leaderboard's ordering, applied within one table."""
    return (bool(r.get("halted", False)), not bool(r.get("last_api_success", True)),
            r["cumulative_return"] is None, -(r["cumulative_return"] or 0), r["model_key"])


# ------------------------------------------------------------------ current tables
def leaderboard_tables(rows_by_key: dict[str, dict[str, Any]], epochs: dict[str, tuple[str, float]],
                       settings: dict[str, Any], spy_df: Any,
                       intraday_dir: Path | None = None) -> list[dict[str, Any]]:
    """One table per (group, current epoch). Ranks are within the table; the
    exploratory book is never ranked (h_res_24 section 4.4 items 1, 3, 5)."""
    buckets: dict[tuple[str, str, float], list[str]] = {}
    for key in rows_by_key:
        start, capital = epochs[key]
        buckets.setdefault((book_group(key, settings), start, float(capital)), []).append(key)
    tables = []
    for (group, start, capital), books in sorted(
            buckets.items(), key=lambda kv: (GROUP_ORDER.index(kv[0][0]), kv[0][1])):
        table_id = f"{group}:{start}"
        spy = anchored_spy(start, capital, books, spy_df, settings, intraday_dir=intraday_dir)
        rows = []
        for r in sorted((dict(rows_by_key[k]) for k in books), key=_rank_key):
            r["alpha_vs_spy"] = (r["cumulative_return"] - spy["cumulative_return"]
                                 if spy["cumulative_return"] is not None
                                 and r.get("cumulative_return") is not None else None)
            r["cohort"] = group
            r["table"] = table_id
            rows.append(r)
        for i, r in enumerate(rows, 1):
            r["rank"] = None if group == GROUP_EXPLORATORY else i
        tables.append({
            "id": table_id, "group": group, "heading": table_heading(group, start, settings),
            "label": epoch_label(start, group, settings), "status": "current",
            "epoch_start": start, "inception_value": capital, "ranked": group != GROUP_EXPLORATORY,
            "books": [r["model_key"] for r in rows], "rows": rows,
            "spy": spy, "spy_row": spy_row(spy, table_id),
        })
    return tables


def flatten_tables(tables: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The flat `leaderboard` list: each table's rows, then its SPY row."""
    out: list[dict[str, Any]] = []
    for t in tables:
        out.extend(t["rows"])
        if t["spy_row"] is not None:
            out.append(t["spy_row"])
    return out


# ------------------------------------------------------------------ closed epochs
def _session_date(last_updated: str) -> str | None:
    try:
        ts = datetime.strptime(str(last_updated)[:19], "%Y-%m-%d %H:%M:%S")
    except (TypeError, ValueError):
        return None
    return ts.replace(tzinfo=ZoneInfo("UTC")).astimezone(EASTERN).strftime("%Y-%m-%d")


def _eod_value_on(model_key: str, day: str) -> float | None:
    hist = load_eod_history(model_key)
    if hist.empty:
        return None
    row = hist[hist["date"].dt.strftime("%Y-%m-%d") == day]
    return float(row["total_value"].iloc[-1]) if not row.empty else None


def closed_epochs(settings: dict[str, Any], spy_df: Any, archive_dir: Path | None = None,
                  intraday_dir: Path | None = None) -> list[dict[str, Any]]:
    """Every closed epoch in the archive whose books were public, shown as closed
    with its recorded endpoint and SPY over the same window (h_res_24 section 4.4
    item 4; scope ruling section 1 item 2). An archive of books never public at
    the epoch's last close (the 12-01..12-04 shakedown) is not shown."""
    archive_dir = archive_dir or STATE_ARCHIVE_DIR
    if not archive_dir.exists():
        return []
    models = settings.get("models") or {}
    epochs: dict[tuple[str, float, str], list[dict[str, Any]]] = {}
    for d in sorted(p for p in archive_dir.iterdir() if p.is_dir()):
        for fp in sorted(d.glob("*.json")):
            try:
                st = json.loads(fp.read_text(encoding="utf-8"))
                key, start = st["model_key"], st["inception_date"]
                capital = float(st["inception_value"])
            except (OSError, ValueError, KeyError, TypeError):
                logger.warning("closed_epochs: unreadable archive state %s; skipped", fp)
                continue
            end = _session_date(st.get("last_updated"))
            if key not in models or end is None:
                continue
            close = datetime.combine(datetime.strptime(end, "%Y-%m-%d").date(), time(16, 0), EASTERN)
            if not book_public(key, settings, close):
                continue
            epochs.setdefault((start, capital, end), []).append(
                {"model_key": key, "archive": f"{d.name}/{fp.name}"})
    out = []
    for (start, capital, end), books in sorted(epochs.items()):
        keys = [b["model_key"] for b in books]
        epoch_id = f"closed:{start}..{end}"
        spy = anchored_spy(start, capital, keys, spy_df, settings, end=end, intraday_dir=intraday_dir)
        rows = []
        for b in books:
            endpoint = _eod_value_on(b["model_key"], end)
            cum = (endpoint / capital - 1.0) if endpoint is not None and capital > 0 else None
            rows.append({
                "model_key": b["model_key"],
                "display_name": (models.get(b["model_key"]) or {}).get("display_name", b["model_key"].upper()),
                "endpoint_date": end, "endpoint_value": endpoint, "cumulative_return": cum,
                "alpha_vs_spy": (cum - spy["cumulative_return"])
                if cum is not None and spy["cumulative_return"] is not None else None,
                "archive": b["archive"],
            })
        rows.sort(key=lambda r: (r["cumulative_return"] is None, -(r["cumulative_return"] or 0), r["model_key"]))
        for i, r in enumerate(rows, 1):
            r["rank"] = i
        out.append({
            "id": epoch_id, "status": "closed", "label": "confirmatory" if is_live_epoch(start, settings) else "pilot",
            "heading": f"Closed epoch, {start} to {end} (${capital:,.0f} books)",
            "epoch_start": start, "epoch_end": end, "inception_value": capital,
            "books": [r["model_key"] for r in rows], "rows": rows,
            "spy": spy, "spy_row": spy_row(spy, epoch_id),
        })
    return out


# ------------------------------------------------------------------ pooled readers
def keys_by_group(model_keys: list[str], settings: dict[str, Any]) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {g: [] for g in GROUP_ORDER}
    for k in model_keys:
        out[book_group(k, settings)].append(k)
    return out


def inception_curve_point(epoch: tuple[str, float]) -> dict[str, Any]:
    """The inception point a curve begins with (h_res_45 section 3.3 item 2)."""
    start, capital = epoch
    anchor = epoch_spy_anchor(start)
    return {"date": start, "value": float(capital),
            "benchmark": float(anchor["benchmark_value"]) if anchor else None, "point": "inception"}
