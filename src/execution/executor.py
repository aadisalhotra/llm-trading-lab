"""Trade executor — simulator, broker-paper, or live, switched by config.

Three modes, not two (see `execution/broker.py` for the mode taxonomy):

  * `paper`        — the in-process simulator that has run Phase A since April.
                     Fills are simulated at the latest market price and no
                     venue is contacted. Unchanged by the broker work.
  * `broker_paper` — the real order lifecycle against Alpaca's paper endpoint.
                     This is what the registered validation month (November 2026) runs:
                     the true submission / fill / rejection / reconciliation
                     path with zero capital at risk.
  * `live`         — the same path against the live endpoint, from 2026-12-01.

The rule that separates them from the old code: in both broker modes the book
is mutated ONLY from a terminal, broker-confirmed fill. Previously the book
moved at intent, so a rejected order still changed the portfolio — a
manufactured reconciliation divergence on every rejection, and, in the stop
path, a book that flattened while the venue position stayed open.
"""
from __future__ import annotations

import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Iterable

from ..config_loader import live_cohort_keys, load_settings
from ..data.price_validity import is_valid_price
from ..portfolio import Portfolio
from ..portfolio.settlement import settlement_days, settlement_enforcement_active
from .barrier import CycleBarrier, Intent
from ..record_class import EOD_STOP_NOT_EXECUTABLE
from .broker import (
    BROKER_MODES,
    MIN_ORDER_NOTIONAL,
    BrokerAPIError,
    BrokerClient,
    BrokerOrder,
    build_order_id,
    round_qty,
)

logger = logging.getLogger("llmlab.execution")


# Execution-constraint codes. These mark venue-imposed limits, not pipeline
# failures: the linkage worked and the order was correctly not sent. Under the
# registered censoring principle a blocked intention enters no behavioral
# outcome metric — which it cannot, since every behavioral reader filters on
# `executed`, and a blocked purchase is never executed.
#
# The purchase rule (docs/registrations/executor_sizing_floor_ruling.md section
# 1): a BUY is capped at available settled cash and sent. CAPPED is that order.
# The plain tag is left for the one case with no order to send: the cap computes
# under the $1 minimum and unsettled proceeds are what is holding it there.
CONSTRAINT_UNSETTLED_FUNDS = "UNSETTLED_FUNDS"        # nothing left to send
CONSTRAINT_UNSETTLED_FUNDS_CAPPED = "UNSETTLED_FUNDS_CAPPED"  # filled, but smaller

# Venue minimum order size ($1 cost basis, verified 2026-08-29). Fractional
# sizing can produce sub-$1 orders that whole-share sizing never could, so this
# is caught before submission rather than collected as a venue rejection.
#
# Registered 2026-09-15 (docs/prereg/tier2_novel_sections.md, "Below-venue-
# minimum execution constraint"): a legitimate venue limit, therefore
# G-EXEC-successful, by the same reasoning as the settled-funds block.
CONSTRAINT_BELOW_VENUE_MINIMUM = "BELOW_VENUE_MINIMUM"

# Registered 2026-08-29: an order still unfilled at the 5-minute fill deadline
# has its remainder cancelled; partial fills stand. Execution-SUCCESSFUL
# (occasional-unavailability class), and separately a disclosed per-model
# descriptor so chronic slippage cannot hide behind a passing G-EXEC.
CONSTRAINT_UNFILLED_AT_DEADLINE = "UNFILLED_AT_DEADLINE"

# The account-wide opposite-side collision: six books share one account, and
# the venue rejects a SELL on a symbol while any BUY on it is open (HTTP 403,
# verified 2026-08-29; ~7.7% of Phase A trading cycles contain the condition).
# This is an artifact of OUR account structure, not a market constraint, so it
# is deliberately NOT filed with legitimate rejections. This is what the P1
# barrier (below, and .barrier.CycleBarrier) exists to serialize away; a
# rejection still classified under THIS constant means the barrier either
# wasn't running (paper/no-barrier caller) or did not identify the order as
# contended (e.g. a stale open order from outside this cycle).
CONSTRAINT_WASH_TRADE_BLOCK = "WASH_TRADE_BLOCK"

# Registered 2026-09-15 (docs/prereg/tier2_novel_sections.md, Gate 4 amended):
# a wash-trade rejection on an order the P1 barrier DID gate (held pending its
# contender's terminal state) and STILL got rejected once released. This is
# G-EXEC-successful under Gate 4 — expectation ~=0; a nonzero rate is a
# barrier-implementation signal, not a routine venue collision.
CONSTRAINT_WASH_REJECT_POST_BARRIER = "WASH_REJECT_POST_BARRIER"

# The closed set of legal skip classes (executor_sizing_floor_ruling.md section
# 5.2). A new class must be registered before it can exist here. Gate 4's scorer
# reads this same set, so what the alarm accepts and what the gate accepts
# cannot drift apart.
REGISTERED_SKIP_CLASSES = frozenset({
    CONSTRAINT_UNSETTLED_FUNDS,
    CONSTRAINT_UNSETTLED_FUNDS_CAPPED,
    CONSTRAINT_BELOW_VENUE_MINIMUM,
    CONSTRAINT_WASH_REJECT_POST_BARRIER,
    # eod_stop_record_and_evaluation_ruling.md section 4, cases A/B; hub ruling
    # 2026-11-18 (pending Research's confirmation): the venue refusing an
    # after-close stop is a legitimate market rejection. Classification only:
    # set on the EOD administrative row's record (src/pipeline.py), never read
    # by anything that places, sizes or waits on an order.
    EOD_STOP_NOT_EXECUTABLE,
})

# NOT a class. The marker a skip carries when no registered class explains it.
# By the no-third-state clause (ruling section 3) that makes it an execution
# failure, and it raises the alarm below (ruling section 5.3).
CONSTRAINT_UNCLASSIFIED_SKIP = "UNCLASSIFIED_SKIP"

# NOT a constraint and NOT a skip class: the decision-log tag on an order the P1
# cycle barrier held behind a contending book (spike_rulings_parity_wash_barrier.md,
# Visibility). It rides on ExecutionResult.barrier_tag, never on `constraint`,
# so Gate 4 and the skip alarm see exactly what they saw before it existed.
BARRIER_DELAYED_TAG = "BARRIER_DELAYED"

# A classified event, not a skip class: a venue-confirmed BUY took the book's cash
# below zero. An order capped at exact cash is sized at the reference price and
# sent as a share quantity, so a fill above reference can overrun by cents. The
# record is truthful, so it is a WARN when slippage explains it. Anything
# slippage does not explain stays CRITICAL (hub ruling 2026-11-06).
EVENT_FILL_OVERRUN = "FILL_OVERRUN"

# Broker-side mapping (verified against the actual submission calls below,
# not assumed): BUY and COVER both submit as a broker "buy"; SELL and SHORT
# both submit as a broker "sell". This is also the wash-trade contention
# grouping the P1 barrier keys on — see .barrier.BUY_SIDE_ACTIONS.
_BROKER_SIDE = {"BUY": "buy", "COVER": "buy", "SELL": "sell", "SHORT": "sell"}


@dataclass
class ExecutionResult:
    decision: dict[str, Any]
    executed: bool
    side: str          # BUY / SELL / SHORT / COVER / HOLD / SKIP
    ticker: str
    shares: float
    fill_price: float
    notional: float
    order_id: str = ""
    error: str = ""
    # Set when a venue-level constraint shaped this result. Empty for ordinary
    # fills, holds and skips.
    constraint: str = ""
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    # Broker-authoritative order record, present only in broker modes. This is
    # the per-book side of the registered two-level conservation audit and the
    # tagged-order set G-EXEC computes over.
    broker_order: dict[str, Any] | None = None
    # True when a risk stop could not be placed at the venue. The book is
    # correctly left unchanged, which means the position is STILL OPEN — the
    # loudest possible failure in the system, and the pipeline alerts on it.
    stop_unprotected: bool = False
    # Identifies this decision within its book and cycle. Every skip carries
    # one, because a pre-submission skip has no order id, and without this the
    # event would name nothing.
    decision_id: str = ""
    # What the decision asked for, in dollars, before any cap: the intended side
    # of the intended-vs-expressed descriptor (ruling section 5.4). None when it
    # could not be computed, so a missing value never reads as zero.
    intended_notional: float | None = None
    # On the settled-funds tags: settled_usd, unsettled_usd and cap_usd, which is
    # what tells a cap caused by settlement from one caused by plain cash.
    constraint_detail: dict[str, Any] | None = None
    # The FILL_OVERRUN event, when this fill took the book's cash below zero.
    fill_overrun: dict[str, Any] | None = None
    # BARRIER_DELAYED_TAG when the P1 cycle barrier held this order behind a
    # contending book; "" otherwise. Logging only: set after the order has
    # resolved, read by nothing in the execution path.
    barrier_tag: str = ""
    barrier_detail: dict[str, Any] | None = None
    # force_liquidate's reason on every result it makes; "" on a model's
    # decision. Record only: no order reads it.
    administrative_reason: str = ""


def requires_skip_alarm(result: ExecutionResult) -> bool:
    """True for a skip no registered class explains (ruling section 5.3).

    A skip holding a broker order reached a terminal venue state, so the venue
    explains it. An unprotected stop has its own CRITICAL and is not repeated.
    """
    if result.side != "SKIP" or result.stop_unprotected or result.broker_order:
        return False
    return result.constraint not in REGISTERED_SKIP_CLASSES


def alarm_unclassified_skips(model_key: str, results: list[ExecutionResult],
                             send_alert_fn, cycle_id: str = "") -> int:
    """Raise one CRITICAL for this book's unclassified skips. Returns the count.

    `send_alert_fn` is passed in, the same seam reconciliation uses, so this
    module does not import the alerting stack.
    """
    failed = [r for r in results if requires_skip_alarm(r)]
    if failed:
        send_alert_fn(
            "CRITICAL", f"UNCLASSIFIED SKIP: {model_key}",
            "An intended order was suppressed with no registered constraint "
            "class. Under Gate 4's no-third-state clause this is an execution "
            "failure, not a clean cycle.",
            {"model": model_key, "count": str(len(failed)),
             "detail": "; ".join(f"{r.decision_id or r.ticker}: {r.error or r.constraint}"
                                 for r in failed)[:500]},
            kind="unclassified_skip",
            dedup_key=f"unclassified_skip:{model_key}:{cycle_id}")
    return len(failed)


def alarm_fill_overruns(model_key: str, results: list[ExecutionResult],
                        send_alert_fn, cycle_id: str = "") -> int:
    """WARN on an overrun slippage explains, CRITICAL on one it does not."""
    events = [r.fill_overrun for r in results if r.fill_overrun]
    for ev in events:
        explained = ev["explained"]
        send_alert_fn(
            "WARN" if explained else "CRITICAL",
            f"{EVENT_FILL_OVERRUN}: {model_key} {ev['ticker']}",
            ("A confirmed fill above the reference price took the book's settled "
             "cash below zero. Slippage on the order accounts for the balance."
             if explained else
             "The book's settled cash is below zero and slippage does not account "
             "for it. This is a balance-integrity failure until explained."),
            {"model": model_key, "order_id": ev["order_id"],
             "reference_price": str(ev["reference_price"]),
             "fill_price": str(ev["fill_price"]),
             "amount_usd": f"{ev['amount_usd']:.4f}",
             "settled_balance_after": f"{ev.get('settled_balance_after', ev['book_cash_after']):.4f}",
             "book_cash_after": f"{ev['book_cash_after']:.4f}"},
            kind="fill_overrun",
            dedup_key=f"fill_overrun:{model_key}:{cycle_id}:{ev['order_id']}")
    return len(events)


@dataclass
class _Placement:
    """What the venue actually did with one order."""
    filled_qty: float = 0.0
    fill_price: float = 0.0
    order_id: str = ""
    error: str = ""
    constraint: str = ""
    order: BrokerOrder | None = None

    @property
    def moved(self) -> bool:
        """Whether anything filled. The book moves iff this is True."""
        return self.filled_qty > 0 and self.fill_price > 0


# A full exit may round the book's float holding UP to the venue's 9-dp value
# by its float error (~1e-17). Anything above this is not float error.
FULL_EXIT_OVERSELL_GUARD = 1e-12


def _exit_quantity(delta_notional: float, price: float, held: float,
                   target_notional: float) -> float:
    """Shares to sell (or cover) for a reducing order on a held position.

    A full exit -- the decision's target is zero, so nothing should remain --
    sends the held quantity rounded to the nearest 9-dp venue quantity
    (broker.round_qty, ROUND_HALF_EVEN). The book holding is a float sum of
    9-dp fills, so rounding recovers the venue's exact position; truncating
    0.11479999999999999 would send 0.114799999 and strand 1e-9 share at the
    venue. Oversell guard: if rounding ever lands above the book's own value
    by more than FULL_EXIT_OVERSELL_GUARD, the holding was not a 9-dp
    quantity and the order is refused (raised, so the sizing failure is
    classified and alarmed, never sent). Ghost-position ruling §⑦ (c),
    docs/registrations/ghost_position_ruling.md: the 4-dp truncation below,
    applied to a full exit, re-derived the holding through a float round-trip
    (shares x price / price) and could fall 0.0001 short of it, leaving dust
    the venue minimum then made unsellable (Grok NVDA, 2026-11-09).

    A partial exit is unchanged: 4-dp truncation of the dollar delta, capped
    at the holding.
    """
    if target_notional <= 0:
        qty = round_qty(held)
        if qty - held > FULL_EXIT_OVERSELL_GUARD:
            raise ValueError(
                f"full-exit quantity {qty!r} exceeds the held {held!r} by "
                f"{qty - held:.3e} share: not a 9-dp holding; refusing to oversell")
        return qty
    return min(int(delta_notional / price * 10000) / 10000, held)


@dataclass
class _SizedOrder:
    """A decision sized into a concrete order, not yet submitted.

    Broker-mode-only intermediate shape (P1): `execute_decisions` sizes every
    decision in the batch first (so the settled-cash reservation accumulator
    can run across them) and only then submits, so no order is placed before
    every book has registered its intents with the cycle barrier.
    """
    decision: dict[str, Any]
    action: str            # BUY / SELL / SHORT / COVER
    ticker: str
    shares: float
    price: float            # reference price the size was computed against
    broker_side: str        # "buy" / "sell"
    constraint: str = ""    # pre-submission constraint, e.g. UNSETTLED_FUNDS_CAPPED
    constraint_detail: dict[str, Any] | None = None


class Executor:
    """Single executor across the simulator, broker-paper and live modes."""

    def __init__(self, cycle_id: str | None = None, *,
                 settings: dict[str, Any] | None = None,
                 venue_books: set[str] | frozenset[str] | None = None) -> None:
        # `settings` and `venue_books` are injection seams for callers that
        # must run the real broker path without the committed mode or cohort
        # -- the barrier probe (scripts/barrier_probe.py) runs broker_paper
        # with synthetic administrative books while production is still
        # `paper`. Production passes neither. They exist so no caller builds an
        # Executor with `__new__` and hand-set attributes: the 2026-10-05 probe
        # did, and died on the first attribute the constructor gained after it
        # was written (`venue_books`).
        self.settings = settings if settings is not None else load_settings()
        self.mode = self.settings["mode"]
        self.broker: BrokerClient | None = None
        # Order tagging. Every order carries its book identity via
        # client_order_id (registered partition control (1)); the cycle id
        # makes the tag unique, which the venue requires permanently — even a
        # cancelled id stays consumed.
        self.cycle_id = cycle_id or datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        self._order_seq: dict[str, int] = {}
        # Books that trade on the venue. Every other book runs the simulator
        # even in a broker mode (DeepSeek: exploratory, paper-only, hub-ruled).
        self.venue_books: frozenset[str] = frozenset()
        if self.mode in BROKER_MODES:
            self.venue_books = (frozenset(venue_books) if venue_books is not None
                                else frozenset(live_cohort_keys(self.settings)))
            exec_cfg = (self.settings.get("execution") or {})
            self.broker = BrokerClient(
                self.mode,
                fill_deadline_seconds=int(exec_cfg.get("fill_deadline_seconds", 300)),
                poll_interval_seconds=float(exec_cfg.get("poll_interval_seconds", 2.0)),
            )
            logger.info("Broker execution ACTIVE: mode=%s endpoint=%s deadline=%ds",
                        self.mode, self.broker.base_url,
                        self.broker.fill_deadline_seconds)
            # The pinned account (account_pin.py): with venue_account.<mode>.since
            # set, the keys must reach the account named by the
            # VENUE_ACCOUNT_<MODE> secret before any book runs. A mismatch or a
            # missing secret raises VenueAccountMismatch here, before the first order.
            from .account_pin import check_venue_account
            pinned = check_venue_account(self.broker, self.settings, self.mode)
            if pinned["pinned"]:
                logger.info("Venue account %s matches the pinned account for %s",
                            pinned["account"], self.mode)

    @property
    def broker_enabled(self) -> bool:
        """True when the venue is active for AT LEAST one book. Per-book
        routing is `on_venue`; this is the lab-level question (does a barrier
        or a reconciliation exist this cycle)."""
        return self.broker is not None

    def on_venue(self, book: str) -> bool:
        """True when `book`'s orders reach the venue. False for a non-cohort
        book in a broker mode, which runs through the simulator."""
        return self.broker is not None and book in self.venue_books

    def _next_order_id(self, book: str) -> str:
        seq = self._order_seq.get(book, 0)
        self._order_seq[book] = seq + 1
        return build_order_id(book, self.cycle_id, seq)

    # ----- settled-funds constraint (cash-account branch) -----

    def _run_date(self, run_date: str | None) -> str:
        return run_date or datetime.utcnow().strftime("%Y-%m-%d")

    def settlement_enforced(self, run_date: str | None = None) -> bool:
        """Whether the settled-funds constraint binds for this run.

        Inert until the cash branch is chosen and its activation arrives
        (originally 2026-09-16, now 2026-10-16); see portfolio/settlement.py.
        """
        return settlement_enforcement_active(self.settings, self._run_date(run_date))

    def advance_settlement(self, portfolio: Portfolio, run_date: str | None = None) -> float:
        """Mature any tranche whose T+1 date has arrived. Idempotent."""
        settled = portfolio.settlement.settle_through(self._run_date(run_date))
        if settled:
            logger.info("[%s] Settled %.2f of previously unsettled proceeds",
                        portfolio.model_key, settled)
        return settled

    def _record_proceeds(self, portfolio: Portfolio, amount: float,
                         run_date: str | None) -> None:
        """Book sale proceeds as unsettled when the constraint is active.

        Only tracked under enforcement: outside the cash branch the book has no
        settlement constraint, and carrying a phantom unsettled balance would
        misreport deployable cash in every paper-phase snapshot.
        """
        if not self.settlement_enforced(run_date):
            return
        portfolio.settlement.record_sale(
            amount, self._run_date(run_date), settlement_days(self.settings))

    def _spendable_cash(self, portfolio: Portfolio, run_date: str | None) -> float:
        return (portfolio.settled_cash() if self.settlement_enforced(run_date)
                else portfolio.cash)

    # ----- venue placement -----

    def _place(self, book: str, ticker: str, shares: float, side: str,
               reference_price: float) -> _Placement:
        """Submit one order and resolve it to a terminal broker-confirmed state.

        Returns what the venue actually did. The caller mutates the book from
        this and from nothing else — that is the whole point of the method.
        A rejection, a zero fill or a transport failure all return
        `moved == False`, and the book stays where it was.
        """
        assert self.broker is not None
        notional = abs(shares * reference_price)
        if notional < MIN_ORDER_NOTIONAL:
            # Caught before submission so it costs no venue round-trip and
            # never presents as a rejection we caused.
            logger.info("[%s] %s %s skipped: notional %.2f below the venue "
                        "minimum of %.2f", book, side, ticker, notional,
                        MIN_ORDER_NOTIONAL)
            return _Placement(
                constraint=CONSTRAINT_BELOW_VENUE_MINIMUM,
                error=(f"Order notional {notional:.2f} is below the venue "
                       f"minimum of {MIN_ORDER_NOTIONAL:.2f}"))

        client_order_id = self._next_order_id(book)
        try:
            order, hit_deadline = self.broker.place_and_confirm(
                ticker=ticker, shares=shares, side=side,
                client_order_id=client_order_id)
        except BrokerAPIError as e:
            if e.is_wash_trade:
                # Another book has an opposite-side order open on this symbol.
                # Ours is the one that arrived second. Logged at ERROR because
                # it is a partition leak, not a market event.
                logger.error(
                    "[%s] %s %s REJECTED as a wash trade — another book holds "
                    "an open opposite-side order on this symbol. This is the "
                    "account-structure collision; cross-book ordering is P1.",
                    book, side, ticker)
                return _Placement(order_id=client_order_id,
                                  constraint=CONSTRAINT_WASH_TRADE_BLOCK,
                                  error=f"Wash-trade rejection: {e}")
            if e.is_below_minimum:
                return _Placement(order_id=client_order_id,
                                  constraint=CONSTRAINT_BELOW_VENUE_MINIMUM,
                                  error=str(e))
            logger.error("[%s] %s %s submission failed: %s", book, side, ticker, e)
            return _Placement(order_id=client_order_id, error=str(e))

        placement = _Placement(
            filled_qty=order.filled_qty,
            fill_price=order.filled_avg_price,
            order_id=order.client_order_id,
            order=order,
        )
        if hit_deadline and order.filled_qty < order.requested_qty:
            placement.constraint = CONSTRAINT_UNFILLED_AT_DEADLINE
        if not placement.moved:
            placement.error = placement.error or (
                f"No fill: terminal status {order.status!r} "
                f"(filled {order.filled_qty:g} of {order.requested_qty:g})")
        return placement

    # ----- public API -----

    def execute_decisions(
        self,
        portfolio: Portfolio,
        decisions: list[dict[str, Any]],
        prices: dict[str, float],
        run_date: str | None = None,
        barrier: CycleBarrier | None = None,
    ) -> list[ExecutionResult]:
        """Execute one book's decisions for the cycle.

        `barrier` is the P1 cross-book submission barrier (see .barrier),
        shared by reference across every book's thread for this cycle. It is
        used only in broker modes — the simulator has no venue to collide on,
        so paper mode keeps the same loop, `_execute_one`, no reservation
        accounting and no barrier registration. Its sizing changed once, on
        2026-11-06: the one-share floor came out of both paths by ruling.
        """
        # Mature settled proceeds before anything is priced against them, so a
        # cycle never blocks a purchase on funds that settled this morning.
        self.advance_settlement(portfolio, run_date)
        if self.on_venue(portfolio.model_key):
            return self._execute_decisions_via_broker(portfolio, decisions, prices,
                                                       run_date, barrier)
        results: list[ExecutionResult] = []
        intended: list[float | None] = []
        for d in decisions:
            # Read before the call: on this path each fill moves the book.
            intended.append(self._intended_notional(portfolio, d, prices))
            try:
                r = self._execute_one(portfolio, d, prices, run_date)
            except Exception as e:
                logger.exception("Execution failed for %s: %s", d, e)
                r = ExecutionResult(
                    decision=d, executed=False, side="SKIP",
                    ticker=d.get("ticker", ""), shares=0, fill_price=0, notional=0,
                    error=str(e),
                )
            results.append(r)
        return self._finalize(portfolio.model_key, results, intended)

    # ----- skip classification and the intended side of the descriptor -----

    def _intended_notional(self, portfolio: Portfolio, decision: dict[str, Any],
                           prices: dict[str, float]) -> float | None:
        """Dollars this decision asked to move, before any cap.

        Mirrors the delta each sizing branch starts from. Floored at zero: an
        at-target decision intends no order. None if it cannot be computed.
        """
        try:
            action = decision["action"]
            if action == "HOLD":
                return 0.0
            ticker = decision["ticker"]
            target = portfolio.total_value(prices) * float(decision.get("target_weight", 0))
            price = prices.get(ticker)
            h = portfolio.holdings.get(ticker)
            current = abs(h.market_value(price)) if (h and price) else 0.0
            delta = (target - current) if action in ("BUY", "SHORT") else (current - target)
            return max(delta, 0.0)
        except Exception as e:
            logger.warning("Could not compute intended notional for %s: %s", decision, e)
            return None

    def _finalize(self, book: str, results: list[ExecutionResult],
                  intended: list[float | None]) -> list[ExecutionResult]:
        """Stamp every result and emit the classified event for every skip.

        This is the single exit of both paths, so no skip can leave untagged: one
        with no class gets the failure marker here, whichever line produced it.
        """
        for idx, r in enumerate(results):
            r.decision_id = f"{book}-{self.cycle_id}-d{idx:02d}"
            r.intended_notional = intended[idx]
            if r.side != "SKIP":
                continue
            if not r.constraint and not r.broker_order:
                r.constraint = CONSTRAINT_UNCLASSIFIED_SKIP
            log = logger.error if requires_skip_alarm(r) else logger.info
            log("SKIP [%s] %s %s constraint=%s: %s", r.decision_id,
                r.decision.get("action"), r.ticker, r.constraint, r.error)
        return results

    def _size_buy(
        self,
        portfolio: Portfolio,
        decision: dict[str, Any],
        ticker: str,
        price: float,
        delta_notional: float,
        spendable: float,
        available: float,
    ) -> tuple[float, str, dict[str, Any] | None] | ExecutionResult:
        """Cap a BUY at deployable cash and size it. Both paths come here.

        Returns (shares, constraint, detail), or a tagged skip when no order can
        exist. Every settled-funds tag carries the detail, so a cap from plain
        cash (unsettled_usd 0) reads differently from a cap from settlement.
        The floor is the registered $1 venue minimum and nothing else (ruling
        section 1). This logic used to exist in two copies, which is how the
        one-share floor came to have two sites.

        Sized fractionally to 4 dp, truncated rather than rounded so that
        shares * price stays within the cap. The minimum is tested on that
        truncated notional, since that is the order the venue would see.
        """
        settlement_bound = spendable < min(delta_notional, available)
        capped = spendable < delta_notional
        order_usd = min(delta_notional, max(spendable, 0.0))
        shares = int(order_usd / price * 10000) / 10000
        detail = {"settled_usd": portfolio.settled_cash(),
                  "unsettled_usd": portfolio.unsettled_cash(),
                  "cap_usd": max(spendable, 0.0)}
        if shares * price < MIN_ORDER_NOTIONAL:
            if settlement_bound and available >= MIN_ORDER_NOTIONAL:
                # Unsettled proceeds are all that stands between this book and a
                # sendable order: it has cash, just none deployable today.
                return ExecutionResult(
                    decision=decision, executed=False, side="SKIP",
                    ticker=ticker, shares=0, fill_price=price, notional=0,
                    order_id="EXEC_CONSTRAINT_UNSETTLED_FUNDS",
                    constraint=CONSTRAINT_UNSETTLED_FUNDS, constraint_detail=detail,
                    error=(f"Blocked at submission: settled cap computes under the "
                           f"${MIN_ORDER_NOTIONAL:.2f} minimum; settled {spendable:.2f}, "
                           f"unsettled {portfolio.unsettled_cash():.2f}"),
                )
            return ExecutionResult(
                decision=decision, executed=False, side="SKIP",
                ticker=ticker, shares=0, fill_price=price, notional=0,
                constraint=CONSTRAINT_BELOW_VENUE_MINIMUM,
                error=(f"Order notional {shares * price:.2f} is below the venue "
                       f"minimum of {MIN_ORDER_NOTIONAL:.2f}"),
            )
        if capped:
            return shares, CONSTRAINT_UNSETTLED_FUNDS_CAPPED, detail
        return shares, "", None

    # ----- broker-mode execution (P1: submit-all-then-poll-all, barrier-gated) -----

    def _execute_decisions_via_broker(
        self,
        portfolio: Portfolio,
        decisions: list[dict[str, Any]],
        prices: dict[str, float],
        run_date: str | None,
        barrier: CycleBarrier | None,
    ) -> list[ExecutionResult]:
        """Size every decision first (reservation-aware), THEN submit all of
        this book's orders concurrently and poll them all to terminal,
        instead of the simulator's submit-one-wait-confirm-then-size-the-next
        loop. Replaces the P0 broker path's per-decision `_execute_one` call
        for broker modes only; the simulator path above is untouched.
        """
        # Indexed by ORIGINAL decision position throughout, so the final
        # return preserves that order regardless of which decisions needed a
        # venue order and which resolved immediately (HOLD/SKIP/no-op).
        slots: list[ExecutionResult | None] = [None] * len(decisions)
        sized: list[tuple[int, _SizedOrder]] = []
        # Settled-cash reservation accumulator (P1 ratified constraint #2):
        # concurrent submission means no earlier order in this batch has
        # necessarily filled yet, so sizing the Nth BUY/COVER against
        # `portfolio.cash`/`settled_cash()` alone would let every one of this
        # book's own buys in the same cycle draw on the SAME unspent cash.
        # `reserved` is running-summed here (single-threaded — one book's own
        # decisions are still sized in order) and never applied twice: it is
        # subtracted from spendable at sizing time only, never touches
        # `portfolio.cash` itself, which still moves only on a confirmed fill.
        reserved = 0.0
        intended = [self._intended_notional(portfolio, d, prices) for d in decisions]
        for idx, d in enumerate(decisions):
            try:
                outcome = self._size_for_broker(portfolio, d, prices, run_date, reserved)
            except Exception as e:
                logger.exception("Sizing failed for %s: %s", d, e)
                slots[idx] = ExecutionResult(
                    decision=d, executed=False, side="SKIP",
                    ticker=d.get("ticker", ""), shares=0, fill_price=0, notional=0,
                    error=str(e))
                continue
            if isinstance(outcome, ExecutionResult):
                slots[idx] = outcome
                continue
            sized.append((idx, outcome))
            if outcome.broker_side == "buy":
                # BUY and COVER are the cash-consuming sides; reserve both,
                # per the registered rule, even though COVER's own sizing
                # (below) is not itself cash-gated — matching pre-P1 behavior.
                reserved += outcome.shares * outcome.price

        if sized:
            for idx, result in self._submit_and_poll(portfolio, sized, run_date, barrier):
                slots[idx] = result
        elif barrier is not None:
            # Nothing to submit this cycle, but the other books still need
            # this book's (empty) registration to complete the rendezvous.
            barrier.register(portfolio.model_key, [])
        return self._finalize(portfolio.model_key, slots, intended)

    def _size_for_broker(
        self,
        portfolio: Portfolio,
        decision: dict[str, Any],
        prices: dict[str, float],
        run_date: str | None,
        reserved: float,
    ) -> ExecutionResult | _SizedOrder:
        """Same sizing math as `_execute_one`, minus the submission call, plus
        the reservation offset on BUY's spendable-cash cap. BUY's cap itself is
        shared, in `_size_buy`.
        """
        action = decision["action"]
        ticker = decision["ticker"]

        if action == "HOLD":
            return ExecutionResult(decision=decision, executed=True, side="HOLD",
                                   ticker=ticker, shares=0, fill_price=0, notional=0,
                                   order_id="HOLD")

        price = prices.get(ticker)
        if not is_valid_price(price):
            return ExecutionResult(decision=decision, executed=False, side="SKIP",
                                   ticker=ticker, shares=0, fill_price=0, notional=0,
                                   error="No price available")

        target_weight = float(decision.get("target_weight", 0))
        total_value = portfolio.total_value(prices)

        if action == "BUY":
            target_notional = total_value * target_weight
            current_notional = portfolio.holdings[ticker].market_value(price) if ticker in portfolio.holdings else 0
            delta_notional = target_notional - current_notional
            if delta_notional <= 0:
                return ExecutionResult(decision=decision, executed=True, side="HOLD",
                                       ticker=ticker, shares=0, fill_price=price, notional=0,
                                       order_id="ALREADY_AT_TARGET")
            spendable = self._spendable_cash(portfolio, run_date) - reserved
            sized = self._size_buy(portfolio, decision, ticker, price, delta_notional,
                                   spendable, portfolio.cash - reserved)
            if isinstance(sized, ExecutionResult):
                return sized
            shares, constraint, detail = sized
            return _SizedOrder(decision=decision, action="BUY", ticker=ticker,
                               shares=shares, price=price, broker_side="buy",
                               constraint=constraint, constraint_detail=detail)

        if action == "SELL":
            if ticker not in portfolio.holdings:
                return ExecutionResult(decision=decision, executed=False, side="SKIP",
                                       ticker=ticker, shares=0, fill_price=price, notional=0,
                                       error="Not held")
            h = portfolio.holdings[ticker]
            current_notional = h.market_value(price)
            target_notional = total_value * target_weight
            delta_notional = current_notional - target_notional
            if delta_notional <= 0:
                return ExecutionResult(decision=decision, executed=True, side="HOLD",
                                       ticker=ticker, shares=0, fill_price=price, notional=0,
                                       order_id="ALREADY_BELOW_TARGET")
            shares = _exit_quantity(delta_notional, price, h.shares, target_notional)
            return _SizedOrder(decision=decision, action="SELL", ticker=ticker,
                               shares=shares, price=price, broker_side="sell")

        if action == "SHORT":
            if ticker in portfolio.holdings and not portfolio.holdings[ticker].is_short:
                return ExecutionResult(decision=decision, executed=False, side="SKIP",
                                       ticker=ticker, shares=0, fill_price=price, notional=0,
                                       error="Held long — cannot short; SELL first")
            target_notional = total_value * target_weight
            current_short = -portfolio.holdings[ticker].market_value(price) if ticker in portfolio.holdings else 0.0
            delta_notional = target_notional - current_short
            if delta_notional <= 0:
                return ExecutionResult(decision=decision, executed=True, side="HOLD",
                                       ticker=ticker, shares=0, fill_price=price, notional=0,
                                       order_id="ALREADY_AT_SHORT_TARGET")
            shares = int(delta_notional / price * 10000) / 10000
            if shares <= 0:
                return ExecutionResult(decision=decision, executed=False, side="SKIP",
                                       ticker=ticker, shares=0, fill_price=price, notional=0,
                                       constraint=CONSTRAINT_BELOW_VENUE_MINIMUM,
                                       error="Computed short quantity rounded to zero")
            return _SizedOrder(decision=decision, action="SHORT", ticker=ticker,
                               shares=shares, price=price, broker_side="sell")

        if action == "COVER":
            if ticker not in portfolio.holdings or not portfolio.holdings[ticker].is_short:
                return ExecutionResult(decision=decision, executed=False, side="SKIP",
                                       ticker=ticker, shares=0, fill_price=price, notional=0,
                                       error="Not held short")
            h = portfolio.holdings[ticker]
            current_short = -h.market_value(price)
            target_notional = total_value * target_weight
            delta_notional = current_short - target_notional
            if delta_notional <= 0:
                return ExecutionResult(decision=decision, executed=True, side="HOLD",
                                       ticker=ticker, shares=0, fill_price=price, notional=0,
                                       order_id="ALREADY_BELOW_SHORT_TARGET")
            shares = _exit_quantity(delta_notional, price, abs(h.shares), target_notional)
            return _SizedOrder(decision=decision, action="COVER", ticker=ticker,
                               shares=shares, price=price, broker_side="buy")

        return ExecutionResult(decision=decision, executed=False, side="SKIP",
                               ticker=ticker, shares=0, fill_price=price, notional=0,
                               error=f"Unknown action: {action}")

    def _submit_and_poll(
        self,
        portfolio: Portfolio,
        sized: list[tuple[int, _SizedOrder]],
        run_date: str | None,
        barrier: CycleBarrier | None,
    ) -> list[tuple[int, ExecutionResult]]:
        """Rule 2's sequencing (sell-side ids assigned before buy-side),
        then every order runs its own (wait-if-held -> submit -> poll ->
        release-if-winner) lifecycle in its own thread, so one held order
        never blocks an unrelated, uncontended order from this same book.
        Returns (original_decision_index, result) pairs — caller places them
        back into decision order.
        """
        book = portfolio.model_key
        if barrier is not None:
            barrier.register(book, [Intent(book=book, ticker=s.ticker, action=s.action)
                                    for _, s in sized])

        # Sell-side ids before buy-side ids — deterministic and auditable,
        # independent of whichever order's HTTP call actually lands first.
        # Returned results carry their original decision index regardless;
        # only client_order_id ASSIGNMENT follows the sells-first sequence.
        n = len(sized)
        id_order = sorted(range(n),
                          key=lambda i: (1 if sized[i][1].broker_side == "buy" else 0, i))
        client_order_ids: list[str] = [""] * n
        for i in id_order:
            client_order_ids[i] = self._next_order_id(book)

        # Index -> BARRIER_DELAYED detail for held orders. Each worker writes
        # only its own index; read after the pool has joined.
        barrier_holds: dict[int, dict[str, Any]] = {}

        def _run(i: int, s: _SizedOrder, client_order_id: str) -> _Placement:
            if barrier is not None:
                hold = barrier.wait_to_submit(book, s.ticker, s.action)
                if hold is not None:
                    barrier_holds[i] = hold
            try:
                placement = self._submit_one(book, s, client_order_id, barrier)
            finally:
                # Release anything held on this ticker regardless of outcome
                # (filled, cancelled, or rejected at submission) — a rejected
                # order never became open at the venue either, so a held
                # contender must not wait out the full release timeout for it.
                if barrier is not None:
                    barrier.notify_terminal(book, s.ticker, s.action)
            return placement

        placements: dict[int, _Placement] = {}
        with ThreadPoolExecutor(max_workers=max(1, n),
                                thread_name_prefix=f"order-{book}") as pool:
            futures = {pool.submit(_run, i, sized[i][1], client_order_ids[i]): i
                      for i in range(n)}
            for fut in as_completed(futures):
                placements[futures[fut]] = fut.result()

        # Applied one at a time: an earlier fill's slippage uses headroom a later
        # order was sized against, so explaining an overrun takes the batch's sum.
        applied: list[tuple[int, ExecutionResult]] = []
        batch_slippage = 0.0
        for i in range(n):
            result = self._apply_placement(portfolio, sized[i][1], placements[i], run_date,
                                           batch_slippage)
            if result.executed and result.side == "BUY":
                batch_slippage += (result.fill_price - sized[i][1].price) * result.shares
            if i in barrier_holds:
                result.barrier_tag = BARRIER_DELAYED_TAG
                result.barrier_detail = barrier_holds[i]
            applied.append((sized[i][0], result))
        return applied

    def _submit_one(
        self, book: str, s: _SizedOrder, client_order_id: str,
        barrier: CycleBarrier | None,
    ) -> _Placement:
        """Submit one order and resolve it to a terminal broker-confirmed
        state. Split out of `_run` so `notify_terminal` fires from a single
        `finally` regardless of which branch below returns."""
        notional = abs(s.shares * s.price)
        if notional < MIN_ORDER_NOTIONAL:
            logger.info("[%s] %s %s skipped: notional %.2f below the venue "
                        "minimum of %.2f", book, s.action, s.ticker, notional,
                        MIN_ORDER_NOTIONAL)
            return _Placement(
                constraint=CONSTRAINT_BELOW_VENUE_MINIMUM,
                error=(f"Order notional {notional:.2f} is below the venue "
                       f"minimum of {MIN_ORDER_NOTIONAL:.2f}"))
        was_gated = barrier is not None and barrier.gate_for(book, s.ticker, s.action) is not None
        try:
            order = self.broker.submit_market_order(
                ticker=s.ticker, shares=s.shares, side=s.broker_side,
                client_order_id=client_order_id)
        except BrokerAPIError as e:
            return self._classify_rejection(book, s, client_order_id, e, was_gated)
        try:
            order, hit_deadline = self.broker.await_terminal(order)
        except BrokerAPIError as e:
            return self._classify_rejection(book, s, client_order_id, e, was_gated)
        placement = _Placement(filled_qty=order.filled_qty, fill_price=order.filled_avg_price,
                               order_id=order.client_order_id, order=order)
        if hit_deadline and order.filled_qty < order.requested_qty:
            placement.constraint = CONSTRAINT_UNFILLED_AT_DEADLINE
        if not placement.moved:
            placement.error = placement.error or (
                f"No fill: terminal status {order.status!r} "
                f"(filled {order.filled_qty:g} of {order.requested_qty:g})")
        return placement

    def _classify_rejection(
        self, book: str, s: _SizedOrder, client_order_id: str,
        e: BrokerAPIError, was_gated: bool,
    ) -> _Placement:
        if e.is_wash_trade:
            if was_gated:
                # The barrier held this order and released it only once its
                # contender was terminal, and the venue still rejected it —
                # the registered ~=0-expectation case, not the routine
                # un-mediated collision.
                logger.error(
                    "[%s] %s %s REJECTED as a wash trade AFTER the P1 barrier "
                    "released it — barrier-implementation signal, not a "
                    "routine collision.", book, s.action, s.ticker)
                return _Placement(order_id=client_order_id,
                                  constraint=CONSTRAINT_WASH_REJECT_POST_BARRIER,
                                  error=f"Post-barrier wash-trade rejection: {e}")
            logger.error(
                "[%s] %s %s REJECTED as a wash trade — another book holds "
                "an open opposite-side order on this symbol. This is the "
                "un-mediated account-structure collision.", book, s.action, s.ticker)
            return _Placement(order_id=client_order_id,
                              constraint=CONSTRAINT_WASH_TRADE_BLOCK,
                              error=f"Wash-trade rejection: {e}")
        if e.is_below_minimum:
            return _Placement(order_id=client_order_id,
                              constraint=CONSTRAINT_BELOW_VENUE_MINIMUM,
                              error=str(e))
        logger.error("[%s] %s %s submission failed: %s", book, s.action, s.ticker, e)
        return _Placement(order_id=client_order_id, error=str(e))

    def _apply_placement(
        self, portfolio: Portfolio, s: _SizedOrder, placement: _Placement,
        run_date: str | None, prior_slippage: float = 0.0,
    ) -> ExecutionResult:
        """Mutate the book from a terminal broker placement. The venue
        counterpart of the simulator's `_do_buy`/`_do_sell`/`_do_short`/`_do_cover`.
        """
        if not placement.moved:
            logger.info("[%s] %s not executed: %s", s.action, s.ticker,
                        placement.error or "no fill")
            return ExecutionResult(
                decision=s.decision, executed=False, side="SKIP", ticker=s.ticker,
                shares=0, fill_price=0, notional=0, order_id=placement.order_id,
                error=placement.error, constraint=placement.constraint,
                broker_order=placement.order.to_dict() if placement.order else None,
            )

        shares, price = placement.filled_qty, placement.fill_price
        constraint = s.constraint or placement.constraint
        broker_order = placement.order.to_dict() if placement.order else None
        overrun = None

        if s.action == "BUY":
            # Measured on the SETTLED balance, not total cash: a capped BUY that
            # fills above reference overspends settled funds while unsettled
            # proceeds keep total cash positive (Sonnet ORCL 2026-11-11,
            # -$0.2855 settled, +$60.73 total, no event). With no unsettled
            # tranches the two are the same number, so nothing else changes.
            settled_before = portfolio.settled_balance()
            portfolio.buy(s.ticker, shares, price, venue_confirmed=True)
            if portfolio.settled_balance() < -1e-6:
                overrun = self._fill_overrun(portfolio, s, placement, settled_before,
                                             prior_slippage)
            if constraint == CONSTRAINT_UNSETTLED_FUNDS_CAPPED:
                logger.info("[%s] BUY %s capped at the settled balance (%.4f shares filled)",
                            portfolio.model_key, s.ticker, shares)
        elif s.action == "SELL":
            proceeds = portfolio.sell(s.ticker, shares, price)
            self._record_proceeds(portfolio, proceeds, run_date)
            swept = portfolio.sweep_ghost_positions()
            if swept:
                logger.info("Swept ghost positions after %s sell: %s", s.ticker, swept)
        elif s.action == "SHORT":
            proceeds = portfolio.short(s.ticker, shares, price)
            self._record_proceeds(portfolio, proceeds, run_date)
        elif s.action == "COVER":
            portfolio.cover(s.ticker, shares, price)
            swept = portfolio.sweep_ghost_positions()
            if swept:
                logger.info("Swept ghost positions after %s cover: %s", s.ticker, swept)

        return ExecutionResult(decision=s.decision, executed=True, side=s.action,
                               ticker=s.ticker, shares=shares, fill_price=price,
                               notional=shares * price, order_id=placement.order_id,
                               constraint=constraint, broker_order=broker_order,
                               constraint_detail=s.constraint_detail, fill_overrun=overrun)

    def _fill_overrun(self, portfolio: Portfolio, s: _SizedOrder, placement: _Placement,
                      settled_before: float, prior_slippage: float) -> dict[str, Any]:
        """Build the FILL_OVERRUN event and carry its explanation on the book.

        The balance is the unclamped settled balance (cash minus unsettled
        proceeds), which equals total cash when nothing is unsettled.
        Explained means slippage covers the whole negative balance, compared to
        the cent: this order's (fill - reference) x quantity, plus the batch's
        earlier fills, plus whatever earlier overrun is still on the book. It can
        exceed the balance, because the 4 dp truncation leaves the capped order a
        little under the cap, so the test is "accounts for", not equality.
        """
        shares, price = placement.filled_qty, placement.fill_price
        deficit = -portfolio.settled_balance()
        slippage = (price - s.price) * shares + prior_slippage + portfolio.fill_overrun_usd
        explained = round(deficit, 2) <= round(slippage, 2)
        if explained:
            portfolio.fill_overrun_usd = slippage
        event = {
            "event": EVENT_FILL_OVERRUN,
            "order_id": placement.order_id, "ticker": s.ticker,
            "reference_price": s.price, "fill_price": price, "quantity": shares,
            "amount_usd": deficit - max(-settled_before, 0.0),
            "book_cash_after": portfolio.cash,
            "settled_balance_after": -deficit, "slippage_usd": slippage,
            "explained": explained,
        }
        (logger.warning if explained else logger.critical)("%s %s", EVENT_FILL_OVERRUN, event)
        return event

    def force_liquidate(
        self,
        portfolio: Portfolio,
        tickers: list[str],
        prices: dict[str, float],
        reason: str = "RISK_STOP",
        run_date: str | None = None,
    ) -> list[ExecutionResult]:
        """Force-close specified tickers (used by risk stops).

        Never gated by the settled-funds constraint. A stop closes a position;
        it does not purchase, so settlement cannot block it — which is exactly
        why the cash branch keeps stops unconditional and is the registered
        Phase B venue shape. Proceeds are booked unsettled like any other sale.

        In broker modes the stop now places a real order and waits for a
        terminal broker-confirmed state before the book moves. Before this it
        mutated the book and contacted no venue at all, so in live mode the
        book would have flattened while the position stayed open at the broker
        — a risk control that reported success without closing anything.

        A stop that cannot be placed leaves the book untouched and returns
        `stop_unprotected=True`. That is the correct outcome (the book still
        reflects reality) and the most serious event this system can produce:
        the position is open and its safety did not fire.
        """
        results: list[ExecutionResult] = []
        for ticker in tickers:
            if ticker not in portfolio.holdings:
                continue
            h = portfolio.holdings[ticker]
            price = portfolio.mark(ticker, prices)
            # A short is closed by covering (buy-back); a long by selling.
            is_short = h.is_short
            shares = abs(h.shares)
            side = "COVER" if is_short else "SELL"
            d = {
                "action": side,
                "ticker": ticker,
                "target_weight": 0.0,
                "confidence": 10,
                "reasoning": f"Forced liquidation: {reason}",
            }
            try:
                if self.on_venue(portfolio.model_key):
                    results.append(self._force_close_via_venue(
                        portfolio, ticker, shares, price, side, d, reason, run_date))
                    continue
                if is_short:
                    portfolio.cover(ticker, shares, price)
                else:
                    self._record_proceeds(
                        portfolio, portfolio.sell(ticker, shares, price), run_date)
                results.append(ExecutionResult(
                    decision=d, executed=True, side=side, ticker=ticker,
                    shares=shares, fill_price=price, notional=shares * price,
                    order_id=f"FORCED_{reason}",
                ))
            except Exception as e:
                logger.exception("[%s] stop on %s failed: %s",
                                 portfolio.model_key, ticker, e)
                results.append(ExecutionResult(
                    decision=d, executed=False, side="SKIP", ticker=ticker,
                    shares=0, fill_price=0, notional=0, error=str(e),
                    stop_unprotected=True,
                ))
        for r in results:
            r.decision_id = f"{portfolio.model_key}-{self.cycle_id}-stop-{r.ticker}"
            r.administrative_reason = reason
            if r.side == "SKIP" and not r.constraint and not r.broker_order:
                r.constraint = CONSTRAINT_UNCLASSIFIED_SKIP
        return results

    def _force_close_via_venue(
        self, portfolio: Portfolio, ticker: str, shares: float, price: float,
        side: str, decision: dict[str, Any], reason: str,
        run_date: str | None,
    ) -> ExecutionResult:
        """Place a stop at the venue and move the book only on a confirmed fill."""
        broker_side = "buy" if side == "COVER" else "sell"
        placement = self._place(portfolio.model_key, ticker, shares,
                                broker_side, price)
        if not placement.moved:
            logger.critical(
                "[%s] STOP UNPROTECTED — %s %s (%s) did not execute at the "
                "venue: %s. The position remains OPEN and its stop did not "
                "fire. Book left unchanged (correctly): it reflects reality.",
                portfolio.model_key, side, ticker, reason,
                placement.error or "no fill")
            return ExecutionResult(
                decision=decision, executed=False, side="SKIP", ticker=ticker,
                shares=0, fill_price=0, notional=0,
                order_id=placement.order_id, error=placement.error,
                constraint=placement.constraint, stop_unprotected=True,
                broker_order=placement.order.to_dict() if placement.order else None,
            )

        filled, fill_price = placement.filled_qty, placement.fill_price
        if side == "COVER":
            portfolio.cover(ticker, filled, fill_price)
        else:
            self._record_proceeds(
                portfolio, portfolio.sell(ticker, filled, fill_price), run_date)
        portfolio.sweep_ghost_positions()

        # A partial stop fill leaves residual exposure. The book is accurate,
        # but the risk control only partly fired, so it is surfaced with the
        # same flag rather than reported as a clean stop.
        partial = filled < shares - 1e-9
        if partial:
            logger.critical(
                "[%s] STOP PARTIALLY FILLED — %s %s closed %g of %g shares. "
                "Residual exposure remains open.",
                portfolio.model_key, side, ticker, filled, shares)
        return ExecutionResult(
            decision=decision, executed=True, side=side, ticker=ticker,
            shares=filled, fill_price=fill_price, notional=filled * fill_price,
            order_id=placement.order_id, constraint=placement.constraint,
            stop_unprotected=partial,
            broker_order=placement.order.to_dict() if placement.order else None,
        )

    def liquidate_all(
        self,
        portfolio: Portfolio,
        prices: dict[str, float],
        reason: str = "PORTFOLIO_STOP",
        run_date: str | None = None,
        exclude: Iterable[str] = (),
    ) -> list[ExecutionResult]:
        """Flatten the whole book through the venue (portfolio-level stop).

        Replaces the direct `Portfolio.liquidate_all` call the pipeline used at
        the 30% drawdown halt, which had the same defect as the position stop:
        it mutated the book and placed no orders, so in a broker mode every
        position would have stayed open at the venue behind a book showing all
        cash. Routing through `force_liquidate` gives the halt the same
        confirmed-fill discipline and the same unprotected-stop reporting.
        `exclude` names holdings the caller must not order this tick.
        """
        return self.force_liquidate(
            portfolio, [t for t in portfolio.holdings if t not in exclude], prices, reason, run_date)

    # ----- internals -----

    def _execute_one(
        self,
        portfolio: Portfolio,
        decision: dict[str, Any],
        prices: dict[str, float],
        run_date: str | None = None,
    ) -> ExecutionResult:
        action = decision["action"]
        ticker = decision["ticker"]

        if action == "HOLD":
            return ExecutionResult(decision=decision, executed=True, side="HOLD",
                                   ticker=ticker, shares=0, fill_price=0, notional=0,
                                   order_id="HOLD")

        price = prices.get(ticker)
        if not is_valid_price(price):
            return ExecutionResult(decision=decision, executed=False, side="SKIP",
                                   ticker=ticker, shares=0, fill_price=0, notional=0,
                                   error="No price available")

        target_weight = float(decision.get("target_weight", 0))
        total_value = portfolio.total_value(prices)

        if action == "BUY":
            target_notional = total_value * target_weight
            current_notional = portfolio.holdings[ticker].market_value(price) if ticker in portfolio.holdings else 0
            delta_notional = target_notional - current_notional
            if delta_notional <= 0:
                return ExecutionResult(decision=decision, executed=True, side="HOLD",
                                       ticker=ticker, shares=0, fill_price=price, notional=0,
                                       order_id="ALREADY_AT_TARGET")
            # Cap at deployable cash. Under the cash branch's settled-funds
            # constraint that is the SETTLED balance, not total cash: proceeds
            # from a sale earlier in the session are in the account but are not
            # deployable until T+1.
            sized = self._size_buy(portfolio, decision, ticker, price, delta_notional,
                                   self._spendable_cash(portfolio, run_date), portfolio.cash)
            if isinstance(sized, ExecutionResult):
                return sized
            shares, constraint, detail = sized
            return self._do_buy(portfolio, ticker, shares, price, decision,
                                constraint=constraint, constraint_detail=detail)

        if action == "SELL":
            if ticker not in portfolio.holdings:
                return ExecutionResult(decision=decision, executed=False, side="SKIP",
                                       ticker=ticker, shares=0, fill_price=price, notional=0,
                                       error="Not held")
            h = portfolio.holdings[ticker]
            current_notional = h.market_value(price)
            target_notional = total_value * target_weight
            delta_notional = current_notional - target_notional
            if delta_notional <= 0:
                return ExecutionResult(decision=decision, executed=True, side="HOLD",
                                       ticker=ticker, shares=0, fill_price=price, notional=0,
                                       order_id="ALREADY_BELOW_TARGET")
            shares = _exit_quantity(delta_notional, price, h.shares, target_notional)
            return self._do_sell(portfolio, ticker, shares, price, decision, run_date)

        if action == "SHORT":
            # target_weight is the desired GROSS short weight (|short value| / equity).
            # Mirror of BUY: grow the short toward the target, never beyond it.
            if ticker in portfolio.holdings and not portfolio.holdings[ticker].is_short:
                return ExecutionResult(decision=decision, executed=False, side="SKIP",
                                       ticker=ticker, shares=0, fill_price=price, notional=0,
                                       error="Held long — cannot short; SELL first")
            target_notional = total_value * target_weight
            current_short = -portfolio.holdings[ticker].market_value(price) if ticker in portfolio.holdings else 0.0
            delta_notional = target_notional - current_short
            if delta_notional <= 0:
                return ExecutionResult(decision=decision, executed=True, side="HOLD",
                                       ticker=ticker, shares=0, fill_price=price, notional=0,
                                       order_id="ALREADY_AT_SHORT_TARGET")
            # No cash gate: a short sale generates proceeds, it does not consume cash.
            shares = int(delta_notional / price * 10000) / 10000
            if shares <= 0:
                return ExecutionResult(decision=decision, executed=False, side="SKIP",
                                       ticker=ticker, shares=0, fill_price=price, notional=0,
                                       constraint=CONSTRAINT_BELOW_VENUE_MINIMUM,
                                       error="Computed short quantity rounded to zero")
            return self._do_short(portfolio, ticker, shares, price, decision, run_date)

        if action == "COVER":
            if ticker not in portfolio.holdings or not portfolio.holdings[ticker].is_short:
                return ExecutionResult(decision=decision, executed=False, side="SKIP",
                                       ticker=ticker, shares=0, fill_price=price, notional=0,
                                       error="Not held short")
            h = portfolio.holdings[ticker]
            current_short = -h.market_value(price)              # positive magnitude
            target_notional = total_value * target_weight       # desired remaining short
            delta_notional = current_short - target_notional    # amount to cover
            if delta_notional <= 0:
                return ExecutionResult(decision=decision, executed=True, side="HOLD",
                                       ticker=ticker, shares=0, fill_price=price, notional=0,
                                       order_id="ALREADY_BELOW_SHORT_TARGET")
            shares = _exit_quantity(delta_notional, price, abs(h.shares), target_notional)
            return self._do_cover(portfolio, ticker, shares, price, decision)

        return ExecutionResult(decision=decision, executed=False, side="SKIP",
                               ticker=ticker, shares=0, fill_price=price, notional=0,
                               error=f"Unknown action: {action}")

    # The simulator's fills. A venue book never reaches these: execute_decisions
    # sends it down the broker path, and a fill made here would be invented.

    def _assert_simulator(self, book: str) -> None:
        if self.on_venue(book):
            raise RuntimeError(f"{book} trades on the venue and reached a simulated fill")

    def _do_buy(self, portfolio: Portfolio, ticker: str, shares: float,
                price: float, decision: dict[str, Any], constraint: str = "",
                constraint_detail: dict[str, Any] | None = None) -> ExecutionResult:
        self._assert_simulator(portfolio.model_key)
        order_id = f"PAPER_BUY_{ticker}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        portfolio.buy(ticker, shares, price)
        if constraint == CONSTRAINT_UNSETTLED_FUNDS_CAPPED:
            logger.info("[%s] BUY %s capped at the settled balance (%.4f shares filled)",
                        portfolio.model_key, ticker, shares)
        return ExecutionResult(decision=decision, executed=True, side="BUY",
                               ticker=ticker, shares=shares, fill_price=price,
                               notional=shares * price, order_id=order_id,
                               constraint=constraint, constraint_detail=constraint_detail)

    def _do_sell(self, portfolio: Portfolio, ticker: str, shares: float,
                 price: float, decision: dict[str, Any],
                 run_date: str | None = None) -> ExecutionResult:
        self._assert_simulator(portfolio.model_key)
        order_id = f"PAPER_SELL_{ticker}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        proceeds = portfolio.sell(ticker, shares, price)
        self._record_proceeds(portfolio, proceeds, run_date)
        # Sweep any dust left over from this or earlier fractional sells
        # so positions never linger as 0.0001-share ghosts on the dashboard.
        swept = portfolio.sweep_ghost_positions()
        if swept:
            logger.info("Swept ghost positions after %s sell: %s", ticker, swept)
        return ExecutionResult(decision=decision, executed=True, side="SELL",
                               ticker=ticker, shares=shares, fill_price=price,
                               notional=shares * price, order_id=order_id)

    def _do_short(self, portfolio: Portfolio, ticker: str, shares: float,
                  price: float, decision: dict[str, Any],
                  run_date: str | None = None) -> ExecutionResult:
        self._assert_simulator(portfolio.model_key)
        order_id = f"PAPER_SHORT_{ticker}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        proceeds = portfolio.short(ticker, shares, price)
        # A short sale is a sale: its proceeds are unsettled like any other.
        # Unreachable on the cash branch (a cash account cannot short), but
        # correct if the constraint is ever active alongside shorting.
        self._record_proceeds(portfolio, proceeds, run_date)
        return ExecutionResult(decision=decision, executed=True, side="SHORT",
                               ticker=ticker, shares=shares, fill_price=price,
                               notional=shares * price, order_id=order_id)

    def _do_cover(self, portfolio: Portfolio, ticker: str, shares: float,
                  price: float, decision: dict[str, Any]) -> ExecutionResult:
        self._assert_simulator(portfolio.model_key)
        order_id = f"PAPER_COVER_{ticker}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        portfolio.cover(ticker, shares, price)
        swept = portfolio.sweep_ghost_positions()
        if swept:
            logger.info("Swept ghost positions after %s cover: %s", ticker, swept)
        return ExecutionResult(decision=decision, executed=True, side="COVER",
                               ticker=ticker, shares=shares, fill_price=price,
                               notional=shares * price, order_id=order_id)
