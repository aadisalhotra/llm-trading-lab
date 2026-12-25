"""The live account read back before the first live order (H-RES-126 section 1.3; Go/No-Go item 3).

`evaluate` is the one set of checks, used twice: by scripts/live_account_check.py
before the open, by hand, and by `require_baseline` in the first live run, before
any book can place an order.

BLOCKING (no live book trades; the run fails): a position or an open order in the
account, an account that is not active or is blocked, anything that extends credit
or allows a short (the registered live account is a cash account), fractional
trading off, or cash that is not, to the cent, the books' capital plus the
reserve plus the idle cash the Go record states (H-RES-151; hub H-OPS-245). The
three are recorded apart. $10,500.00 with five books, or with four and $2,000 idle.

The record, data/state/live_baseline.json, is written once and committed by that
run. While it exists nothing is read. If a run trades and its record is lost, the
next run finds positions and refuses: a person has to look.

Reads only: GET /v2/account, /v2/account/configurations, /v2/positions, /v2/orders.
No import from the package at the top, so the by-hand script can load this file
without the executor.
"""
from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from typing import Any, Callable

logger = logging.getLogger("llmlab.live_baseline")

RECORD = Path(__file__).resolve().parents[2] / "data" / "state" / "live_baseline.json"
ACCOUNT_FIELDS = ("status", "currency", "cash", "multiplier", "shorting_enabled", "trading_blocked",
                  "account_blocked", "trade_suspended_by_user", "options_trading_level",
                  "options_approved_level")
CONFIG_FIELDS = ("fractional_trading", "no_shorting", "suspend_trade", "max_margin_multiplier",
                 "max_options_trading_level")


class LiveBaselineError(RuntimeError):
    """The live account is not in the registered state; nothing was ordered."""


def read_live_account(get: Callable[..., Any]) -> dict[str, Any]:
    """What the venue says, by field name. `get(path, params)`. No identifier is kept."""
    account = get("/v2/account", None) or {}
    config = get("/v2/account/configurations", None) or {}
    orders = get("/v2/orders", {"status": "open", "limit": 500, "nested": "false"})
    positions = get("/v2/positions", None)
    if not isinstance(orders, list) or not isinstance(positions, list):
        raise LiveBaselineError("the position or order listing could not be read")
    return {"account": {k: account.get(k) for k in ACCOUNT_FIELDS},
            "configurations": {k: config.get(k) for k in CONFIG_FIELDS},
            "positions": len(positions), "open_orders": len(orders)}


def evaluate(reading: dict[str, Any], *, books_cash: float, reserve: float, idle: float) -> dict[str, Any]:
    """{"blocking": [...], "noted": [...], the cash figures}. A field the venue does
    not return is not a pass."""
    a, c = reading["account"], reading["configurations"]
    want = [
        ("account.status", a["status"], "ACTIVE"),
        ("account.multiplier", str(a["multiplier"]), "1"),
        ("account.shorting_enabled", a["shorting_enabled"], False),
        ("account.trading_blocked", a["trading_blocked"], False),
        ("account.account_blocked", a["account_blocked"], False),
        ("account.trade_suspended_by_user", a["trade_suspended_by_user"], False),
        ("configurations.no_shorting", c["no_shorting"], True),
        ("configurations.suspend_trade", c["suspend_trade"], False),
        ("configurations.fractional_trading", c["fractional_trading"], True),
        ("positions", reading["positions"], 0),
        ("open orders", reading["open_orders"], 0),
    ]
    blocking = [f"{name} is {got!r}, registered {exp!r}" for name, got, exp in want if got != exp]
    # Recorded, not blocking: neither can extend credit at multiplier 1, and no
    # code path orders an option. The by-hand check reports them before the open.
    noted = [f"{name} is {got!r}, registered {exp!r}" for name, got, exp in (
        ("account.options_trading_level", a["options_trading_level"], 0),
        ("configurations.max_margin_multiplier", str(c["max_margin_multiplier"]), "1")) if got != exp]
    difference, expected = None, books_cash + reserve + idle
    if a["cash"] is None:
        blocking.append("account.cash is not returned")
    else:
        exact = Decimal(str(a["cash"])) - Decimal(str(expected))
        difference = str(exact.quantize(Decimal("0.01")))
        if exact:
            blocking.append(f"account.cash is {a['cash']}, registered {expected:.2f} (books {books_cash:.2f}, "
                            f"reserve {reserve:.2f}, idle {idle:.2f}; difference {difference})")
    return {"blocking": blocking, "noted": noted, "expected_cash_usd": f"{expected:.2f}",
            "books_cash_usd": f"{books_cash:.2f}", "reserve_usd": f"{reserve:.2f}", "idle_cash_usd": f"{idle:.2f}",
            "cash_difference_usd": difference}


def require_baseline(broker: Any, settings: dict[str, Any], alert: Callable[..., Any],
                     *, slot: str) -> dict[str, Any] | None:
    """In live mode, before the first live order: read the account back and write
    the record. Raises LiveBaselineError, after a CRITICAL, when it is not in the
    registered state. Does nothing in any other mode or once the record exists."""
    if settings.get("mode") != "live" or RECORD.exists():
        return None
    from ..config_loader import idle_cash, registered_capital_base, reserve_master
    try:
        reading = read_live_account(lambda path, params: broker._request("GET", path, params=params))
        result = evaluate(reading, books_cash=registered_capital_base(settings),
                          reserve=reserve_master(settings), idle=idle_cash(settings))
        if result["blocking"]:
            raise LiveBaselineError("; ".join(result["blocking"]))
    except Exception as e:
        alert("CRITICAL", "Live account is not as registered: no live order was placed",
              f"The first live run read the account back and stopped before any order: {e}",
              {"slot": slot}, kind="live_baseline", dedup_key="live_baseline_blocked")
        raise
    record = {"read_at": datetime.now(timezone.utc).isoformat(), "slot": slot,
              "books": settings["capital_structure"]["live_cohort_keys"], **reading, **result}
    RECORD.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8", newline="\n")
    logger.info("Live baseline recorded: cash %s (books %s, reserve %s, idle %s)", result["expected_cash_usd"],
                result["books_cash_usd"], result["reserve_usd"], result["idle_cash_usd"])
    return record
