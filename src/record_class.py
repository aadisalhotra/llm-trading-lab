"""Decision-log row classes — the one discriminator every reader uses.

Governing text: docs/registrations/eod_stop_record_and_evaluation_ruling.md §1
and §3. A row in data/trades/{book}_{month}.jsonl is either a model-call row or
an ADMINISTRATIVE row. One rule covers every reader:

  * model-call populations EXCLUDE administrative rows before any statistic is
    computed: completeness and G-COMPLETE, latency, cost, RQ1's decision sets
    and tick alignment, RQ3's confidence legs, RQ6, the spacing guard's "last
    decided" reference, the slot watcher and EOD backstop, the identifier-echo
    counts;
  * execution-replay populations INCLUDE them: book conservation, RQ2's
    average-cost replay, RQ3's closed-trade reconstruction, RQ5's pre-trade
    weights; and so does the model's memory feed, because an EOD stop must
    appear to the model exactly as an intraday stop does (§1);
  * no reader may crash on an administrative row's null model-call fields.

Discriminator: `record_class == "ADMINISTRATIVE"` (new rows) OR
`provider == "administrative"` (both eras: the two 2026-10-23 BOUNDARY_ADMIN
rows carry only the provider marker, and report `api_success: true`,
`api_attempt: 1`, `api_latency_seconds: 0.0` for a call that never happened —
§3 rules them out of model-call populations by this discriminator).

An EXECUTION is administrative when the executor created it by forced
liquidation -- a position stop, the drawdown halt's flatten, a boundary
force-cover -- whichever row it sits on and whatever the execution mode (§2).
`forced_exit_reason` is the one test for that.

Stdlib only, so any module can use it.
"""
from __future__ import annotations

import re
from typing import Any

RECORD_CLASS_ADMINISTRATIVE = "ADMINISTRATIVE"
ADMIN_PROVIDER = "administrative"

# Closed set (§1), extended only by registration.
ADMIN_CLASS_EOD_POSITION_STOP = "EOD_POSITION_STOP"
ADMIN_CLASS_BOUNDARY_ADMIN = "BOUNDARY_ADMIN"
# Written in the cycle the 30% drawdown halt's flatten executes
# (h_res_88_rulings_2026-12-15.md section 3): the trigger's valuation, peak and
# source, and the flatten's orders by id. Not a decision; it censors the book's
# decision series from that cycle.
ADMIN_CLASS_DRAWDOWN_HALT = "DRAWDOWN_HALT"
REGISTERED_ADMIN_CLASSES = frozenset({ADMIN_CLASS_EOD_POSITION_STOP, ADMIN_CLASS_BOUNDARY_ADMIN,
                                      ADMIN_CLASS_DRAWDOWN_HALT})

# §4 cases A/B: an EOD stop the venue cannot execute after the close (rejected,
# or accepted for the next open and cancelled at our fill deadline). Its own
# tag, deliberately NOT stop_unprotected (§4 consequence 1).
EOD_STOP_NOT_EXECUTABLE = "EOD_STOP_NOT_EXECUTABLE"


def is_administrative_row(row: Any) -> bool:
    """True for an administrative decision-log row of either era."""
    if not isinstance(row, dict):
        return False
    return (row.get("record_class") == RECORD_CLASS_ADMINISTRATIVE
            or row.get("provider") == ADMIN_PROVIDER)


# Executor.force_liquidate's marks, in every era: the simulator's order id, the
# decision id {book}-{cycle}-stop-{ticker} (from 2026-11-09), and the synthetic
# decision's reasoning.
_FORCED_ORDER_PREFIX = "FORCED_"
_FORCED_REASONING = "Forced liquidation:"
_FORCED_DECISION_ID = re.compile(r"^[^-]+-[^-]+-stop-.+$")


def forced_exit_reason(ex: Any) -> str:
    """Why the executor forced this execution ("POSITION_STOP", "PORTFOLIO_STOP",
    "BOUNDARY_ADMIN", ...), or "" for the model's own decision (§2 item 1).

    A venue order id cannot answer this: a stop's is {book}-{cycle}-{seq}-a{n},
    the same form as any sale's. The test (h_res_93_rulings_2026-12-15.md
    section 1) is the executor's marks only: the reason it stamps on every
    forced result, the simulator's FORCED_ order id it assigns, and the
    {book}-{cycle}-stop-{ticker} decision id. Reasoning text never decides: a
    model's own sale is behavioural whatever its reasoning says, including a
    sale whose reasoning opens with the executor's words. The reasoning only
    names the reason once a mark has decided. On the record through 2026-12-15
    no forced result lacks all three marks, so dropping the reasoning test
    changes no row.
    """
    if not isinstance(ex, dict):
        return ""
    if ex.get("administrative_reason"):
        return str(ex["administrative_reason"])
    order_id = str(ex.get("order_id") or "")
    reasoning = str((ex.get("decision") or {}).get("reasoning") or "")
    said = reasoning[len(_FORCED_REASONING):].strip() if reasoning.startswith(_FORCED_REASONING) else ""
    if order_id.startswith(_FORCED_ORDER_PREFIX):
        return order_id[len(_FORCED_ORDER_PREFIX):] or "FORCED"
    decision_id = str(ex.get("decision_id") or "")
    if decision_id:
        return (said or "FORCED") if _FORCED_DECISION_ID.match(decision_id) else ""
    return ""


def is_model_call_row(row: Any) -> bool:
    """True for a row that records a model call (successful or failed)."""
    return isinstance(row, dict) and not is_administrative_row(row)


def last_model_call_row(rows: list[dict[str, Any]]) -> dict[str, Any] | None:
    """The last row of `rows` that records a model call, or None."""
    for r in reversed(rows):
        if is_model_call_row(r):
            return r
    return None
