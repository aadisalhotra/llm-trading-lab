"""Per-book settled-cash ledger with T+1 settlement.

Registered as the *settled-funds execution constraint (cash-account branch)*:
Phase B books are cash accounts, sale proceeds settle T+1 and are not deployable
until settled, and enforcement is pipeline-level — each book carries a
settled-cash ledger and purchase orders are capped at the settled balance.

Why the constraint exists. On a cash account there is no pattern-day-trader
rule, so the 15% position stop stays unconditional: a same-day stop-close of a
same-day open is legal. That is what makes the cash branch the registered Phase
B venue shape. The price is redeployment latency, which this module models.

Why enforcement is structural rather than reactive. A purchase exceeding
settled funds is blocked *at submission* and never sent, so the venue never
observes a free-riding violation and the 90-day-restriction class is
unreachable. The ledger is therefore a pre-trade gate, not a post-trade audit.

Activation. Built now, binds at the branch: enforcement requires BOTH the
`settlement.enforce_settled_funds` flag (flipped at a signed-off pre-market
activation, same discipline as the 2026-07-01 shorting flip) AND the run date
being on or after `settlement.activation_date`. Until the branch decision picks
the cash branch, the flag stays false and every code path here is inert.
(Dates moved by the 2026-09-30 boundary move: branch decision 2026-10-15,
enforcement from 2026-10-16; the 2026-09-16 / September 15 originals never
fired.)

Accounting note. Paper fills credit sale proceeds to `Portfolio.cash`
immediately, exactly as a broker does — the money is in the account, it is just
not yet *deployable*. So the ledger tracks the unsettled portion and the settled
balance is a derived quantity: settled = cash - unsettled. It never holds cash
of its own, which means it cannot drift out of sync with the book's real
balance.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from typing import Any

logger = logging.getLogger("llmlab.settlement")

# T+1 is the current US equity settlement cycle (SEC Rule 15c6-1, since 2024).
DEFAULT_SETTLEMENT_DAYS = 1
# The registered activation of the cash branch's enforcement.
DEFAULT_ACTIVATION_DATE = "2026-09-16"


def _as_date(d: str | date | datetime) -> date:
    if isinstance(d, datetime):
        return d.date()
    if isinstance(d, date):
        return d
    return datetime.strptime(str(d)[:10], "%Y-%m-%d").date()


def next_trading_day(start: str | date | datetime, days: int = 1) -> str:
    """The date `days` NYSE sessions after `start`, as YYYY-MM-DD.
    See next_trading_day_checked for the fallback."""
    return next_trading_day_checked(start, days)[0]


def next_trading_day_checked(start: str | date | datetime, days: int = 1) -> tuple[str, bool]:
    """(date `days` NYSE sessions after `start`, used_weekday_fallback).

    Uses the NYSE calendar so settlement skips holidays as well as weekends.
    When the calendar cannot be read it falls back to a weekday skip and says
    so (hub H-OPS-57 (c)): the caller flags the record calendar_fallback: true
    and WARNs. The weekday fallback counts a holiday as a day, so its date can
    be EARLIER than the calendar's (a Wednesday sale before Thanksgiving gives
    Thursday, not Friday). With T+1 the proceeds still first become deployable
    at the same session, because funds are only spent on session days and no
    session lies between the two dates; with T+n for n > 1 it could be a
    session earlier. Settlement places and cancels no orders: this module only
    dates sale proceeds (the executor caps buys at the settled balance).
    (Until 2026-12-01 the docstring said the fallback could only be later.)
    """
    d0 = _as_date(start)
    if days <= 0:
        return d0.isoformat(), False
    try:
        import pandas_market_calendars as mcal

        nyse = mcal.get_calendar("NYSE")
        # Look ahead far enough to clear a long holiday weekend plus slack.
        sched = nyse.schedule(start_date=(d0 + timedelta(days=1)).isoformat(),
                              end_date=(d0 + timedelta(days=14 + days * 4)).isoformat())
        sessions = [s.date().isoformat() for s in sched.index]
        if len(sessions) >= days:
            return sessions[days - 1], False
        logger.warning("next_trading_day: NYSE schedule too short from %s; using weekday fallback", d0)
    except ImportError:
        logger.warning("next_trading_day: NYSE calendar not installed; using weekday fallback from %s", d0)
    except Exception:
        logger.exception("next_trading_day: NYSE calendar failed from %s; using weekday fallback", d0)

    d = d0
    remaining = days
    while remaining > 0:
        d += timedelta(days=1)
        if d.weekday() < 5:
            remaining -= 1
    return d.isoformat(), True


def _warn_calendar_fallback(tranche: "UnsettledTranche") -> None:
    """The WARN H-OPS-57 (c) requires for a record dated by the fallback. Once
    per trade date. Never raises: a settlement record is never lost to an
    alerting fault."""
    try:
        from ..alerts import send_alert
        send_alert(
            "WARN", "Settlement dated without the market calendar",
            (f"Sale proceeds of ${tranche.amount:,.2f} traded {tranche.trade_date} were dated "
             f"to settle {tranche.settles_on} by the weekday fallback: the NYSE calendar could "
             f"not be read. The record carries calendar_fallback: true. Settlement places no "
             f"orders."),
            {"numbers": {"Trade date": tranche.trade_date, "Settles on": tranche.settles_on}},
            kind="settlement_calendar_fallback",
            dedup_key=f"settlement_calendar_fallback:{tranche.trade_date}")
    except Exception:  # noqa: BLE001
        logger.exception("Could not dispatch the settlement calendar-fallback WARN")


def settlement_enforcement_active(settings: dict[str, Any], on_date: str | date | datetime) -> bool:
    """True when the settled-funds constraint binds for `on_date`.

    Requires both the branch flag and the activation date, so the machinery can
    ship now and start binding only when the cash branch is chosen and reaches
    its registered activation.
    """
    cfg = (settings or {}).get("settlement") or {}
    if not cfg.get("enforce_settled_funds", False):
        return False
    activation = str(cfg.get("activation_date") or DEFAULT_ACTIVATION_DATE)
    return _as_date(on_date).isoformat() >= activation


def settlement_days(settings: dict[str, Any]) -> int:
    cfg = (settings or {}).get("settlement") or {}
    try:
        return max(0, int(cfg.get("settlement_days", DEFAULT_SETTLEMENT_DAYS)))
    except (TypeError, ValueError):
        return DEFAULT_SETTLEMENT_DAYS


@dataclass
class UnsettledTranche:
    """Sale proceeds credited to cash but not yet deployable."""
    amount: float
    trade_date: str      # YYYY-MM-DD the sale filled
    settles_on: str      # YYYY-MM-DD the proceeds become deployable
    # True when settles_on came from the weekday fallback (calendar unreadable).
    # Written only when True, so existing records are unchanged.
    calendar_fallback: bool = False

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {"amount": self.amount, "trade_date": self.trade_date,
                             "settles_on": self.settles_on}
        if self.calendar_fallback:
            d["calendar_fallback"] = True
        return d

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "UnsettledTranche":
        return cls(amount=float(d.get("amount") or 0.0),
                   trade_date=str(d.get("trade_date") or ""),
                   settles_on=str(d.get("settles_on") or ""),
                   calendar_fallback=bool(d.get("calendar_fallback", False)))


@dataclass
class SettlementLedger:
    """The unsettled portion of a book's cash, as dated tranches."""

    tranches: list[UnsettledTranche] = field(default_factory=list)

    # ----- queries -----
    def unsettled_total(self) -> float:
        return float(sum(t.amount for t in self.tranches))

    def settled_cash(self, cash: float) -> float:
        """Deployable balance = cash minus everything still unsettled.

        Clamped at zero: a book cannot have negative deployable cash, and a
        rounding tail must never present as a spendable balance.
        """
        return max(0.0, float(cash) - self.unsettled_total())

    # ----- mutations -----
    def record_sale(self, amount: float, trade_date: str | date | datetime,
                    days: int = DEFAULT_SETTLEMENT_DAYS) -> UnsettledTranche | None:
        """Book sale proceeds as unsettled until T+`days`.

        Zero and negative amounts are ignored — only proceeds create an
        unsettled balance, and a cover or a buy consumes cash rather than
        producing it.
        """
        amount = float(amount)
        if amount <= 0:
            return None
        td = _as_date(trade_date).isoformat()
        settles_on, fallback = next_trading_day_checked(td, days)
        tranche = UnsettledTranche(amount=amount, trade_date=td, settles_on=settles_on,
                                   calendar_fallback=fallback)
        self.tranches.append(tranche)
        if fallback:
            _warn_calendar_fallback(tranche)
        return tranche

    def settle_through(self, on_date: str | date | datetime) -> float:
        """Mature every tranche whose settlement date has arrived.

        Idempotent: matured tranches are removed, so calling it twice in one
        session settles nothing the second time. Returns the amount settled.
        """
        today = _as_date(on_date).isoformat()
        matured = [t for t in self.tranches if t.settles_on <= today]
        if not matured:
            return 0.0
        self.tranches = [t for t in self.tranches if t.settles_on > today]
        total = float(sum(t.amount for t in matured))
        logger.debug("Settled %d tranche(s) totalling %.2f as of %s", len(matured), total, today)
        return total

    # ----- persistence -----
    def to_list(self) -> list[dict[str, Any]]:
        return [t.to_dict() for t in self.tranches]

    @classmethod
    def from_list(cls, raw: Any) -> "SettlementLedger":
        if not raw:
            return cls()
        out: list[UnsettledTranche] = []
        for d in raw:
            try:
                t = UnsettledTranche.from_dict(d)
            except (TypeError, ValueError, AttributeError):
                logger.warning("Discarding malformed settlement tranche: %r", d)
                continue
            if t.amount > 0 and t.settles_on:
                out.append(t)
        return cls(tranches=out)
