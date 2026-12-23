"""Append-only structured logs for decisions and daily snapshots.

Three log streams:
- /data/trades/{model}_{YYYY-MM}.jsonl              — every decision + execution result
- /data/performance/{model}.jsonl                   — EOD portfolio snapshots, one per trading day
- /data/intraday/{model}_{YYYY-MM-DD}.jsonl         — intraday valuation snapshots within a day
"""
from __future__ import annotations

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any

from ..config_loader import TRADES_DIR, PERFORMANCE_DIR, INTRADAY_DIR, load_settings
from ..price_checks import is_finite_number
from .call_inputs import response_flags
from .tick_spacing import slot_fields

_logger = logging.getLogger("llmlab.decision_log")

# The only closing-valuation source the pipeline writes from. The SIP fallback
# (`venue`) is written by the backfill path, never by the live run
# (price_validity_and_source_ruling.md §2: one date, one source, tagged).
PRICE_SOURCE_VENDOR = "vendor"


def _inception_date() -> str | None:
    """Configured experiment inception (YYYY-MM-DD), or None if unreadable.

    Fail-open: if settings can't be read we return None and the pre-inception
    writer guard is skipped rather than blocking an EOD snapshot.
    """
    try:
        return load_settings().get("experiment_start_date")
    except Exception:  # noqa: BLE001 — never block a write on a settings read error
        return None


def _month_tag(d: datetime, inception_date: str) -> str:
    """Convert a date to an experiment month tag like M1, M2, ...

    `inception_date` here is the EXPERIMENT's start, a lab-level constant. Pass
    settings["experiment_start_date"], never a book's own inception_date: a book
    incepted at a later epoch is not in its experiment's first month.
    """
    if not inception_date:
        return ""
    try:
        start = datetime.strptime(inception_date, "%Y-%m-%d")
    except ValueError:
        return ""
    months = (d.year - start.year) * 12 + (d.month - start.month) + 1
    return f"M{max(1, months)}"


def log_decision_run(
    model_key: str,
    run_date: datetime,
    decision_result: Any,
    accepted_decisions: list[dict[str, Any]],
    violations: list[Any],
    execution_results: list[Any],
    portfolio_snapshot_after: dict[str, Any],
    prompt_version: str,
    data_inputs_hash: str,
    execution_mode: str,
    inception_date: str,
    news_headlines_hash: str = "",
    news_sentiment: dict[str, float] | None = None,
    agreement_counts: dict[str, int] | None = None,
    screening_response: str = "",
    screening_shortlist: list[str] | None = None,
    screening_metadata: dict[str, Any] | None = None,
    memory_hit: bool = False,
    cycle_id: str = "",
    fetch_started_at: str = "",
    screening_latency_seconds: float | None = None,
    stop_dust_exempt: list[dict[str, Any]] | None = None,
    call_inputs: dict[str, Any] | None = None,
    prompt_frame: str | None = None,
    prompt_frame_fallback_reason: str | None = None,
    prompt_frame_filled_sessions: list[dict[str, str]] | None = None,
    prompt_frame_bar_interval: str | None = None,
    prompt_frame_bar_count: int | None = None,
    prompt_frame_first_bar: str | None = None,
    prompt_frame_last_bar: str | None = None,
    execution_frame_hash: str | None = None,
    barrier_registration_timeout: dict[str, Any] | None = None,
    abstained: bool | None = None,
) -> None:
    """Append a single line to /data/trades/{model}_{YYYY-MM}.jsonl with everything that happened.

    `call_inputs` is what src.logging.call_inputs.retain_call_inputs returned
    for this model's calls this cycle. A caller that passes none records
    input_retention_failed: true, which is what it means."""
    TRADES_DIR.mkdir(parents=True, exist_ok=True)
    month_str = run_date.strftime("%Y-%m")
    path = TRADES_DIR / f"{model_key}_{month_str}.jsonl"

    md = decision_result.metadata or {}
    record = {
        "date": run_date.strftime("%Y-%m-%d"),
        "timestamp": datetime.utcnow().isoformat(),
        # Slot identity (slot_identity_guard_ruling_2026-11-21 section 3.1):
        # slot_id, slot_index, slot_start_offset_s, and late_start (hub
        # H-OPS-05: the run's pipeline started more than 8.5 min into its
        # slot). From run_date, the pipeline's start. Tick position in every
        # analysis is slot_id from here on, never inferred from timestamps.
        **slot_fields(run_date),
        # The Executor's cycle_id (added 2026-09-16, empty on every record
        # before this) -- the join key between this book's executions and
        # that cycle's level-2 reconciliation record (data/reconciliation/),
        # since six books' own record timestamps drift by each model's own
        # latency and are not a reliable cross-book join key.
        "cycle_id": cycle_id,
        # Latency instrumentation (Hub registration, 2026-09-17): the single
        # per-tick market-data fetch that this decision saw, and the
        # screening call's own duration — both previously computed upstream
        # but never persisted, so fetch->decision and full-tick timing
        # couldn't be reconstructed after the fact. Log-shape only; neither
        # field is read by any control-flow path.
        "fetch_started_at": fetch_started_at,
        "screening_latency_seconds": screening_latency_seconds,
        "model_key": model_key,
        "model_id_configured": decision_result.model_id_configured,
        "model_id_returned": decision_result.model_id_returned,
        "provider": decision_result.provider,
        "execution_mode": execution_mode,
        "month_tag": _month_tag(run_date, inception_date),
        "prompt_version": prompt_version,
        # Daily history restoration (hub GO 2026-11-21, rulings 3 and 5):
        # data_inputs_hash is the sha256 of the frame the models saw;
        # execution_frame_hash the sha256 of the guard's intraday frame that
        # priced and executed. prompt_frame is "daily" or "intraday_fallback"
        # (then the reason says why). Before this change data_inputs_hash was
        # prompt_builder.hash_inputs (16 hex); absent new keys = an older row.
        "data_inputs_hash": data_inputs_hash,
        "prompt_frame": prompt_frame,
        "prompt_frame_fallback_reason": prompt_frame_fallback_reason,
        # H-RES-142 section 3.2 rule 8: the completed sessions of the daily
        # frame that came from the second source, [{"session", "source"}];
        # [] = none; null = no daily frame this tick. Absent key = an older row
        # (the 2026-12-24 fill, made before this field, is in the ledger).
        "prompt_frame_filled_sessions": prompt_frame_filled_sessions,
        # The window the prompts were built from (market_data_window_ruling.md
        # section 6 item 4; H-RES-143 reading 3): 1d / 31 bars / dates on a daily
        # tick. Absent key = an older row, whose window the day's cache proves.
        "prompt_frame_bar_interval": prompt_frame_bar_interval,
        "prompt_frame_bar_count": prompt_frame_bar_count,
        "prompt_frame_first_bar": prompt_frame_first_bar,
        "prompt_frame_last_bar": prompt_frame_last_bar,
        "execution_frame_hash": execution_frame_hash,
        # Hub H-OPS-88: null unless this book was held until the cycle barrier
        # built its plan at barrier_registration_timeout_seconds; then
        # {"tag": "BARRIER_REGISTRATION_TIMEOUT", "missing_books": [the books
        # that never registered], "registration_timeout_seconds", "plan_built_at"}.
        # Absent key = an older row.
        "barrier_registration_timeout": barrier_registration_timeout,
        # Hub H-OPS-90: true if this book registered with the cycle barrier
        # through abstain (it skipped execute_decisions), false through
        # register, null with no barrier (a paper book). Absent key = an older row.
        "abstained": abstained,
        "api_success": decision_result.success,
        "api_error": decision_result.error,
        # Failure class (logging package 2026-11-15): TIMEOUT / API_ERROR /
        # PARSE_FAILURE, null on success. A client-side timeout used to be
        # visible only in api_error text (api_call_timeout.md section 3). Absent
        # key = a record from before this package, not "no error".
        "api_error_class": getattr(decision_result, "error_class", None),
        # billing / quota beside an ACCOUNT_STATE class (rossi_review_rulings.md
        # section 2.4, reason field); null otherwise. Absent key = a record from
        # before 2026-11-19, not "no reason".
        "api_error_reason": getattr(decision_result, "error_reason", None),
        "api_latency_seconds": decision_result.latency_seconds,
        # Which call attempt produced the parsed decision. Every adapter
        # inherits the BaseAdapter retry loop: 1 on first-try success,
        # 2 on retry recovery, 2 with api_success=false on retry
        # exhaustion. Defaults to 1 if metadata is missing for any reason.
        "api_attempt": int(md.get("attempt") or 1),
        # Token usage + USD cost — drives the cost-performance comparison
        # in the daily report's expansion cohort section. None for failed
        # calls or providers we don't have a rate table for.
        "input_tokens": md.get("input_tokens"),
        "output_tokens": md.get("output_tokens"),
        "cost_usd": md.get("cost_usd"),
        # Failure forensics (adapters that expose them — Gemini today).
        # finish_reason distinguishes MAX_TOKENS from soft-stops; hidden
        # thought tokens bill against the output cap, so together they make
        # a truncated response explainable from the log alone.
        "api_finish_reason": md.get("finish_reason"),
        # The finish-reason rule and the decision deadline (refreshed arms;
        # absent key = a row from before them, null = not under them):
        # finish_class normal / truncated / refusal / abnormal; the D in force;
        # where a deadline cut fell; what became of a parse retry.
        "finish_class": md.get("finish_class"),
        "tick_deadline_seconds": md.get("tick_deadline_seconds"),
        "deadline_cut": md.get("deadline_cut"),
        "parse_retry": md.get("parse_retry"),
        # IDENTITY_MISMATCH (xai_probe_followup_ruling section 2): the model the
        # response named, and the leg it was named on.
        "response_model_named": md.get("model_named"),
        "identity_leg": md.get("identity_leg"),
        "thoughts_tokens": md.get("thoughts_tokens"),
        # Gemini's usage counts as reported, None when absent (hub H-OPS-45;
        # grok_cap_and_argon_reasoning_ruling_2026-11-27.md section 2 item 4):
        # reasoning = total - prompt - candidates when thoughts_tokens is
        # missing. Null on other providers. Absent keys = a row from before
        # 2026-11-30.
        "total_token_count": md.get("total_token_count"),
        "prompt_token_count": md.get("prompt_token_count"),
        "candidates_token_count": md.get("candidates_token_count"),
        # Provider-substitution telemetry (added 2026-09-09, DeepSeek today).
        # model_id_returned is only the alias echo, so it cannot see a provider
        # swapping the model BEHIND a constant alias — the 2026-09-10T04:00Z
        # V4-Pro -> V4.1-Flash forced substitution is exactly that case. The
        # build fingerprint can: it is set by the provider, not by us, and
        # unlike cost-per-call it does not depend on our own rate table.
        "api_system_fingerprint": md.get("system_fingerprint"),
        # Gemini only (logging package 2026-11-15): the response's raw
        # model_version, null when absent. model_id_returned falls back to the
        # configured id, so on its own it cannot tell "absent" from "echoed the
        # alias". Null on every other provider; `provider` disambiguates.
        "model_version_raw": md.get("model_version_raw"),
        # xAI only (logging package 2026-11-15): live-search provenance as xAI
        # reports it. The adapter sends no search tools, so the expected values
        # are 0 and null; anything else means Grok saw sources we did not ask
        # for. Null on every other provider.
        "num_sources_used": md.get("num_sources_used"),
        "citations": md.get("citations"),
        # Prompt-cache split. cost_rates.py prices every call at the cache-MISS
        # rate; these make that conservatism measurable rather than assumed.
        # Note the two accounting conventions: OpenAI/xAI/Gemini report an
        # input count INCLUSIVE of cached tokens (so miss = input - hit),
        # Anthropic reports it EXCLUSIVE (so miss = input). Each adapter
        # resolves that locally and stores the same two meanings here.
        "cache_hit_tokens": md.get("cache_hit_tokens"),
        "cache_miss_tokens": md.get("cache_miss_tokens"),
        # Anthropic only — cache WRITES bill at a premium, cache reads at a
        # discount, and cost_rates.py models neither.
        "cache_creation_tokens": md.get("cache_creation_tokens"),
        # Cohort-wide retention audit 2026-09-09. Every field below was already
        # on the wire and was being discarded by one or more adapters.
        # Free-text companion to api_finish_reason: Anthropic's stop_sequence,
        # Gemini's finish_message. The enum says a stop happened; this says why.
        "api_finish_detail": md.get("finish_detail"),
        # Gemini PROMPT-level block. A blocked prompt returns no candidates at
        # all, so api_finish_reason stays null and the run otherwise looks like
        # an unexplained empty response. Kept separate from api_finish_reason
        # so the Phase B MAX_TOKENS gate keeps counting exactly what it counts.
        "api_block_reason": md.get("block_reason"),
        # OpenAI/Anthropic service tier. Priority and Flex bill differently and
        # cost_rates.py models neither, so this is what makes the "standard
        # tier" assumption behind every cost figure checkable.
        "api_service_tier": md.get("service_tier"),
        # Raw model text, persisted ONLY when the call failed to parse —
        # July's 113 Gemini failures were unautopsiable because this was
        # discarded. Char-capped as a safety bound (observed failures are
        # well under 4 KB).
        "raw_response_on_failure": (
            (decision_result.raw_response or "")[:20000]
            if not decision_result.success else None
        ),
        # Logging package 2026-11-21 (output_budget_equalization_ruling.md rev. 2
        # section 3, hub ruling 2026-11-19): the model's full response text on
        # every call, successful or not, uncapped. The failure field above keeps
        # its 20,000-character cap for its existing readers; this one has none,
        # because the longest responses are the ones the ruling is about.
        "raw_response": decision_result.raw_response or "",
        # The response ended on its output budget (a budget-stop finish reason:
        # max_tokens / length / MAX_TOKENS), and the text that was parsed is
        # repair_json's output rather than the model's. Either one on a
        # successful call raises a WARN. Absent key = a record from before
        # 2026-11-21, not "false".
        **response_flags(decision_result),
        # News context — hash of the headline set the model saw, plus the
        # per-ticker compound sentiment dict at decision time. Lets us
        # correlate trades back to the exact news inputs they were made on.
        "news_headlines_hash": news_headlines_hash,
        "news_sentiment": news_sentiment or {},
        "overall_reasoning": decision_result.overall_reasoning,
        # v2 period-level reasoning fields. None/[] under v1 (the model never emits
        # them); the prompt_version stamp above is the authoritative v1/v2 boundary.
        # The three v2-new per-trade fields (confidence_justification, why_now,
        # reversal_justification on each decision) persist inside raw_decisions /
        # accepted_decisions below.
        "cash_rationale": getattr(decision_result, "cash_rationale", None),
        "position_reviews": getattr(decision_result, "position_reviews", None) or [],
        "no_trade_reason": getattr(decision_result, "no_trade_reason", None),
        "raw_decisions": decision_result.decisions,
        "accepted_decisions": accepted_decisions,
        "violations": [
            {"index": v.decision_index, "rule": v.rule, "detail": v.detail}
            for v in violations
        ],
        "executions": [
            serialize_execution(e, agreement_counts)
            for e in execution_results
        ],
        "portfolio_after": portfolio_snapshot_after,
        # Two-step screening data — what the model chose to focus on
        "screening_shortlist": screening_shortlist,
        "screening_response": screening_response[:2000] if screening_response else "",
        # The screening call's full response, uncapped (2026-11-21); the field
        # above keeps its 2,000-character form for its existing readers.
        "screening_raw_response": screening_response or "",
        "screening_cost_usd": (screening_metadata or {}).get("cost_usd"),
        "screening_tokens": (screening_metadata or {}).get("output_tokens"),
        # Screening INPUT tokens (added 2026-08-05, rider 1). Without this the
        # only way to reprice a historical screening call is to invert its
        # logged cost against the table that priced it — which works, but ties
        # every future reprice to a frozen legacy rate table. Logging the count
        # directly retires that dependency for all records from here forward.
        # All five adapters already return input_tokens in call metadata.
        "screening_input_tokens": (screening_metadata or {}).get("input_tokens"),
        # Screening-leg identity (hub H-OPS-12; lifecycle_and_identity_ruling
        # section 2.3: the two fields on both legs). The model the screening
        # response names; system_fingerprint where the provider sends one
        # (OpenAI, xAI, DeepSeek; null for Anthropic, which exposes the model
        # only, and Google, whose equivalent is model_version_raw); and the
        # screening finish reason. Absent keys = a row from before 2026-11-22.
        "screening_model_returned": (screening_metadata or {}).get("model_returned"),
        "screening_system_fingerprint": (screening_metadata or {}).get("system_fingerprint"),
        "screening_model_version_raw": (screening_metadata or {}).get("model_version_raw"),
        "screening_finish_reason": (screening_metadata or {}).get("finish_reason"),
        # The screening call's reasoning count and, on Gemini, its usage
        # counts (H-OPS-45): the 12-04 recomputation covers screening calls,
        # where 193 of Argon's 242 unknown counts fell in calibration.
        "screening_thoughts_tokens": (screening_metadata or {}).get("thoughts_tokens"),
        "screening_total_token_count": (screening_metadata or {}).get("total_token_count"),
        "screening_prompt_token_count": (screening_metadata or {}).get("prompt_token_count"),
        "screening_candidates_token_count": (screening_metadata or {}).get("candidates_token_count"),
        # Rolling memory impact — True when the model's reasoning on this
        # tick explicitly cites a prior decision ("already positioned",
        # "previously exited", etc.). Drives the monthly report's memory
        # impact section so we can see whether the recent-decisions context
        # is actually shaping behavior.
        "memory_hit": bool(memory_hit),
        # Ghost-position ruling §⑧: holdings the position stops did not
        # evaluate because they are dust ({ticker, shares, mark, notional}).
        # Always present on records from 2026-11-13 on ([] = no dust), so an
        # absent key means a pre-§⑧ record, not "no dust". Deliberately not in
        # `executions`: Gate 4 must never read it as an order or a skip. The
        # per-book, per-day count is the stop_dust_exemptions descriptor.
        "stop_dust_exempt": list(stop_dust_exempt or []),
        # Call-input retention (rq6_harness_and_call_input_retention_ruling.md
        # section 2): the sha256 of each text exactly as passed to the adapter,
        # the trading call's image count and each image's sha256 and length.
        # The texts themselves are in data/prompts/{YYYY-MM}/{cycle_id}.jsonl.
        # input_retention_failed true = that file or an image write failed, so
        # this decision point is not eligible for RQ6.
        **(call_inputs if call_inputs is not None else {
            "trade_system_sha256": None, "trade_user_sha256": None,
            "screen_system_sha256": None, "screen_user_sha256": None,
            "image_count": None, "images": [], "image_bytes_retained": False,
            "image_bytes_reason": None, "input_retention_failed": True}),
    }

    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")


def eod_row_exists(model_key: str, date_str: str) -> bool:
    """True iff the model's performance log already holds a row for `date_str`.

    Read-only, and touches no book. False on an unreadable log: the caller then
    runs the EOD pass, which is the fail-safe direction for a backup trigger.
    """
    path = PERFORMANCE_DIR / f"{model_key}.jsonl"
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                try:
                    if json.loads(line).get("date") == date_str:
                        return True
                except json.JSONDecodeError:
                    continue
    except OSError:
        return False
    return False


def log_daily_snapshot(
    model_key: str,
    run_date: datetime,
    snapshot: dict[str, Any],
    benchmark_value: float | None,
    api_success: bool = True,
    price_source: str = PRICE_SOURCE_VENDOR,
    drawdown_trigger: dict[str, Any] | None = None,
) -> None:
    """Append EOD portfolio value to /data/performance/{model}.jsonl.

    Refuses (CRITICAL log, no row) a non-finite total value, cumulative return
    or benchmark: the pipeline's EOD guard aborts first, so reaching that check
    is a defect, and a NaN row is never written. Every row carries price_source.

    Writer invariants (the perf log is the source of the canonical SPY series):
      * Pre-inception rows are refused with a hard raise — the launch window
        seeded 2026-04-08 rows that contaminated the SPY inception anchor, and a
        pre-inception EOD snapshot is never valid.
      * So are rows that predate the BOOK's own inception_date, read from the
        snapshot. Registered at the 2026-11-06 cutover: a row for a day before a
        book existed would sit inside an epoch that had not begun. The lab-wide
        check above cannot see this, because experiment_start_date predates
        every later inception. A raise, not a skip: the pipeline's EOD guard
        stops the known path first, so reaching this line is a defect.
      * Duplicate-date rows are refused via an idempotent no-op (below), NOT a
        raise: the EOD pipeline has two trigger paths — the intraday chain's
        post-close handoff (primary) and the 21:00 UTC cron (backup) — and both
        can fire on the same day. Raising would crash the backup path; the
        no-op keeps that redundancy while still guaranteeing one row per date,
        which every downstream analytic (and canonical_spy_series) assumes.
    """
    PERFORMANCE_DIR.mkdir(parents=True, exist_ok=True)
    path = PERFORMANCE_DIR / f"{model_key}.jsonl"
    today_str = run_date.strftime("%Y-%m-%d")

    bad = [k for k, v in (("total_value", snapshot.get("total_value")),
                          ("cumulative_return", snapshot.get("cumulative_return")),
                          ("benchmark_value", benchmark_value))
           if not is_finite_number(v)]
    if bad:
        _logger.critical("Refusing EOD row for %s on %s: non-finite %s",
                         model_key, today_str, ", ".join(bad))
        return

    inception = _inception_date()
    if inception and today_str < inception:
        raise ValueError(
            f"refusing pre-inception EOD snapshot for {model_key} on {today_str} "
            f"(inception {inception}); a pre-inception benchmark row is never valid"
        )
    book_inception = snapshot.get("inception_date")
    if book_inception and today_str < book_inception:
        raise ValueError(
            f"refusing EOD snapshot for {model_key} on {today_str}: it predates the "
            f"book's own inception {book_inception}"
        )

    if path.exists():
        try:
            with open(path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        rec = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if rec.get("date") == today_str:
                        # Already logged for today — EOD must have fired
                        # via the other trigger path already.
                        return
        except OSError:
            # Read failure — fall through and attempt the write. A
            # duplicate row is less bad than silently dropping the EOD.
            pass

    record = {
        "date": today_str,
        "model_key": model_key,
        "total_value": snapshot["total_value"],
        "cash": snapshot["cash"],
        "cash_pct": snapshot["cash_pct"],
        "num_positions": len(snapshot["holdings"]),
        "cumulative_return": snapshot["cumulative_return"],
        "halted": snapshot["halted"],
        "benchmark_value": benchmark_value,
        "api_success": api_success,
        # Exposure block — drawdown-conditional metrics for RQ5. Zero for a
        # long-only book, so historical rows are semantically unchanged.
        "gross_exposure_pct": snapshot.get("gross_exposure_pct", snapshot.get("long_exposure_pct", 0.0)),
        "net_exposure_pct": snapshot.get("net_exposure_pct"),
        "short_utilization": snapshot.get("short_utilization", 0.0),
        "num_shorts": snapshot.get("num_shorts", 0),
        "price_source": price_source,
    }
    # Present only while the book's drawdown halt has triggered and its flatten
    # is due at the next tick (h_res_88_rulings_2026-12-15.md section 2).
    if drawdown_trigger:
        record["drawdown_trigger"] = drawdown_trigger
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")


def log_intraday_snapshot(
    model_key: str,
    run_timestamp: datetime,
    snapshot: dict[str, Any],
    benchmark_value: float | None,
    trades_executed_this_run: int,
    trades_executed_today: int,
    runs_today: int,
    api_success: bool = True,
) -> None:
    """Append a per-run intraday valuation row to /data/intraday/{model}_{date}.jsonl.

    One file per (model, trading day). Each row is one 30-minute pipeline tick:
    timestamp, mark-to-market value, benchmark price, and the running trade
    counter so the dashboard can chart intraday equity vs SPY without having
    to rejoin against the trade log.
    """
    INTRADAY_DIR.mkdir(parents=True, exist_ok=True)
    date_str = run_timestamp.strftime("%Y-%m-%d")
    path = INTRADAY_DIR / f"{model_key}_{date_str}.jsonl"
    record = {
        "timestamp": run_timestamp.isoformat(),
        "date": date_str,
        "model_key": model_key,
        "total_value": snapshot["total_value"],
        "cash": snapshot["cash"],
        "cash_pct": snapshot["cash_pct"],
        "num_positions": len(snapshot["holdings"]),
        "cumulative_return": snapshot["cumulative_return"],
        "halted": snapshot["halted"],
        "benchmark_value": benchmark_value,
        "trades_executed_this_run": trades_executed_this_run,
        "trades_executed_today": trades_executed_today,
        "runs_today": runs_today,
        "api_success": api_success,
        # Exposure block — zero for a long-only book.
        "gross_exposure_pct": snapshot.get("gross_exposure_pct", snapshot.get("long_exposure_pct", 0.0)),
        "net_exposure_pct": snapshot.get("net_exposure_pct"),
        "short_utilization": snapshot.get("short_utilization", 0.0),
        "num_shorts": snapshot.get("num_shorts", 0),
    }
    # Held names valued on a classified fallback mark this cycle (MISSING_PRICE);
    # present only when there are any, so ordinary rows are unchanged.
    if snapshot.get("unpriced_holdings"):
        record["unpriced_holdings"] = snapshot["unpriced_holdings"]
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")


def serialize_execution(e: Any, agreement_counts: dict[str, int] | None = None) -> dict[str, Any]:
    """One execution result as the decision log records it. Shared by the
    model-call writer and the administrative writer, so an EOD stop's
    execution has exactly the schema of an intraday one."""
    row = {
        "ticker": e.ticker,
        "side": e.side,
        # Direction of the executed trade, encoded from go-live so the
        # short side is segmentable without reprocessing: SHORT/COVER ->
        # short, BUY/SELL -> long, HOLD/SKIP -> flat.
        "direction": (
            "short" if e.side in ("SHORT", "COVER")
            else "long" if e.side in ("BUY", "SELL")
            else "flat"
        ),
        "executed": e.executed,
        "shares": e.shares,
        "fill_price": e.fill_price,
        "notional": e.notional,
        "order_id": e.order_id,
        "error": e.error,
        # Venue-imposed execution constraint, when one shaped this
        # result (e.g. UNSETTLED_FUNDS under the cash branch's T+1
        # rule). Empty for ordinary fills, holds and skips. Blocked
        # purchases carry executed=false, so they are already invisible
        # to every behavioral reader; this field makes them countable
        # as execution-constraint events for Gate 4.
        "constraint": getattr(e, "constraint", ""),
        # Broker-authoritative order record; null in the simulator.
        # This is the tagged-order set G-EXEC computes over and the
        # per-book side of the two-level reconciliation, so it is
        # persisted from the first broker order rather than
        # retrofitted later.
        "broker_order": getattr(e, "broker_order", None),
        # A risk stop that did not close at the venue. Recorded on the
        # execution itself so the condition is visible in the committed
        # record and not only in an alert that may not have been read.
        "stop_unprotected": bool(getattr(e, "stop_unprotected", False)),
        # Which decision this was, and what it asked for before any cap
        # (executor_sizing_floor_ruling.md sections 5.1 and 5.4). A
        # pre-submission skip has no order id, so this is its identity.
        "decision_id": getattr(e, "decision_id", ""),
        "intended_notional": getattr(e, "intended_notional", None),
        # settled_usd / unsettled_usd / cap_usd on the settled-funds tags.
        "constraint_detail": getattr(e, "constraint_detail", None),
        # "BARRIER_DELAYED" when the P1 cycle barrier held this order
        # behind a contending book (spike_rulings_parity_wash_barrier.md,
        # Visibility: barrier-held orders are tagged in the decision
        # log). "" otherwise, and on every simulator record. Separate
        # from `constraint` on purpose: a hold is not a venue
        # constraint, Gate 4 must not count it as one, and a held order
        # can still carry a real constraint of its own.
        "barrier_tag": getattr(e, "barrier_tag", ""),
        # On BARRIER_DELAYED: winner_book, winner_action, released_by
        # (CONTENDER_TERMINAL | RELEASE_TIMEOUT), wait_seconds.
        "barrier_detail": getattr(e, "barrier_detail", None),
        # The classified FILL_OVERRUN event, when this fill made one.
        "fill_overrun": getattr(e, "fill_overrun", None),
        "timestamp": e.timestamp,
        "decision": e.decision,
        # How many models (including this one) hold this ticker at
        # execution time. Drives the consensus/agreement analysis.
        "agreement_count": (agreement_counts or {}).get(e.ticker),
    }
    # Present only on a forced exit (eod_stop_record_and_evaluation_ruling.md
    # section 2 item 2), so a model decision's row is unchanged.
    if getattr(e, "administrative_reason", ""):
        row["administrative_reason"] = e.administrative_reason
    return row


ADMIN_EOD_SENTENCE = (
    "Administrative row (EOD_POSITION_STOP): the end-of-day pass's position-stop sweep "
    "produced the forced results below. No model was called.")
ADMIN_HALT_SENTENCE = (
    "Administrative row (DRAWDOWN_HALT): the book was at or below 70% of its running peak. "
    "The forced results below are its flatten; drawdown_halt.state says whether it is "
    "complete. No model was called.")


def log_administrative_row(
    model_key: str,
    run_date: datetime,
    *,
    admin_class: str,
    cycle_id: str | None,
    executions: list[dict[str, Any]],
    portfolio_snapshot_after: dict[str, Any] | None,
    prompt_version: str,
    execution_mode: str,
    inception_date: str,
    stop_evaluation: list[dict[str, Any]],
    stop_dust_exempt: list[dict[str, Any]] | None = None,
    overall_reasoning: str = ADMIN_EOD_SENTENCE,
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Append one ADMINISTRATIVE row (eod_stop_record_and_evaluation_ruling.md
    section 1) to the book's decision log and return it.

    Every model-call field is null: no model was called, so no reader may take
    it for a call (src/record_class.py). `fetch_started_at` is "" because no
    fetch belongs to it and the slot readers must never see a tick here.
    `executions` are already serialized (serialize_execution) so the caller can
    record the EOD tag on them first.
    """
    TRADES_DIR.mkdir(parents=True, exist_ok=True)
    path = TRADES_DIR / f"{model_key}_{run_date.strftime('%Y-%m')}.jsonl"
    record: dict[str, Any] = {
        "record_class": "ADMINISTRATIVE",
        "admin_class": admin_class,
        "date": run_date.strftime("%Y-%m-%d"),
        "timestamp": datetime.utcnow().isoformat(),
        "cycle_id": cycle_id,
        "fetch_started_at": "",
        "screening_latency_seconds": None,
        "model_key": model_key,
        "model_id_configured": "n/a",
        "model_id_returned": "n/a",
        "provider": "administrative",
        "execution_mode": execution_mode,
        "month_tag": _month_tag(run_date, inception_date),
        "prompt_version": prompt_version,
        "data_inputs_hash": None,
        # Model-call fields: null, never zero (ruling section 1; section 3 is
        # what a 0.0 latency and a true api_success did to the 10-23 rows).
        "api_success": None,
        "api_error": None,
        "api_latency_seconds": None,
        "api_attempt": None,
        "input_tokens": None,
        "output_tokens": None,
        "cost_usd": None,
        "api_finish_reason": None,
        "thoughts_tokens": None,
        "overall_reasoning": overall_reasoning,
        "raw_decisions": [],
        "accepted_decisions": [],
        "violations": [],
        "executions": executions,
        "stop_evaluation": stop_evaluation,
        "portfolio_after": portfolio_snapshot_after,
        "memory_hit": False,
        "stop_dust_exempt": list(stop_dust_exempt or []),
    }
    if extra:
        record.update(extra)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")
    return record


def log_admission_withhold_row(
    model_key: str,
    run_date: datetime,
    *,
    withhold_class: str,
    slot_id: str,
    scope: str,
    guard: str,
    prompt_version: str,
    execution_mode: str,
    inception_date: str,
) -> dict[str, Any]:
    """Append the book's record for a slot an admission guard withheld it from
    (H-RES-133 section 1.3; hub H-OPS-198) and return it.

    One row per withheld book per slot, intraday or at end of day, carrying the
    registered withhold class and the slot identifier. The slot watcher counts
    it as the book's record for the slot (src/cycle_watch.py), so it writes no
    completeness row for the book; the withhold is scored by G-COMPLETE as a
    missed decision from the withhold event, not from here.

    It is an ADMINISTRATIVE row (src/record_class.py), so every model-call
    reader excludes it. Its admin_class is the withhold class, one of
    src/logging/tick_admission.REGISTERED_WITHHOLD_CLASSES, registered under
    tick_admission_guards_ruling.md section 4, not the administrative set.
    It carries no cycle_id (it must never account for a venue order in the
    (V) id test), no executions, no stop evaluation (the book took no part in
    the tick, or its stop sweep was suspended) and no portfolio snapshot (none
    was taken; the book's state is the one its last row recorded)."""
    effect = ("No model was called and no order was submitted for this book in this slot."
              if scope == "intraday" else
              "Its end-of-day stop sweep was suspended; its closing snapshot is recorded "
              "as usual.")
    return log_administrative_row(
        model_key, run_date, admin_class=withhold_class, cycle_id=None,
        executions=[], portfolio_snapshot_after=None, prompt_version=prompt_version,
        execution_mode=execution_mode, inception_date=inception_date, stop_evaluation=[],
        overall_reasoning=(f"Administrative row ({withhold_class}): the admission guard "
                           f"{guard} withheld this book for slot {slot_id}. {effect}"),
        extra={"withhold_class": withhold_class, "slot_id": slot_id, "scope": scope,
               "guard": guard})
