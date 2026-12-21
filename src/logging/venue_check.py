"""(V) — the pre-trade venue check: SHADOW by default, enforcing by flag.

Governing text: docs/registrations/tick_admission_guards_ruling.md rev. 5, §2
(P1, the primary and secondary tests, venue unreachable, the withhold scope,
the open-order check) and §3 condition 3 (shadow before enforce). Admission
class: it runs before a book's first possible order in the tick — ahead of the
pre-prompt stop sweep and of the fetch-start stamp — and its only outputs are
*proceed* and *would withhold*. In shadow it enforces nothing: every book
proceeds exactly as it would without this module, and the verdicts are only
recorded. The flip to enforcing is a configuration change recorded in the
ledger, made on the hub's call once §3 condition 3's criteria hold: the flag
`venue_check.enforced` in config/settings.json, with the first enforcing slot
`venue_check.enforced_from`, a slot identifier (H-RES-133 section 1.4; hub
H-OPS-197; `enforcement_state`). Absent, or for a slot before that one, the
check is in shadow. Enforcing, the rows carry `enforced: true` and
the pipeline acts on `withheld_books(rows)`: it writes the registered withhold
events (src/logging/tick_admission.py) and leaves the withheld books out of the
tick, or at end of day suspends their stop sweep. The same flag reverts it.

The tests, per venue book:

  Primary — by order id. A venue order whose client_order_id carries this
  book's segment is accounted for when its cycle_id appears in THIS book's
  committed decision log (administrative rows count) or in a ledgered repair
  record for this book (data/admission/repairs.jsonl). Another book's row for
  the same cycle does not account for it. The query window opens at the book's
  last committed cycle and never advances past an unaccounted order: every
  unaccounted order this check has recorded stays in the window until a repair
  accounts for it, because the window start is the earlier of the last
  committed cycle and the oldest still-unaccounted cycle in the prior verdicts.

  Secondary — by quantity. `reconcile` from src/execution/reconciliation.py,
  called unchanged at the registered post-cycle bounds with the same probe
  terms. Never recorded as a G-BOOK event and never handled here: no halt flag.

  Venue unreachable — if any venue query cannot be completed, P1 cannot be
  evaluated and every venue book would be withheld
  (TICK_WITHHELD_VENUE_UNREACHABLE). A venue query is a call into the venue
  client (`_VenueCalls`); nothing else is.

  Check error — any other error in the check, on our side (H-RES-133 section
  1.2): under enforcement every venue book is withheld, same scope and
  scoring, as TICK_WITHHELD_VENUE_CHECK_ERROR, not counted in the
  venue-availability descriptor. Recorded as rows with `check_error` set.

  Scope — the quantity test failing would withhold every venue book
  (TICK_WITHHELD_BOOKS_DIVERGED, naming any book the id test also failed);
  only the id test failing would withhold that book alone
  (BOOK_WITHHELD_UNACCOUNTED_ORDERS). Never a halt flag.

  Open-order check (rev. 5) — the venue's open-order count for the account is
  recorded at every check; nonzero is a CRITICAL. No withhold, in shadow or
  otherwise, until the hub rules on the shadow results.

Output: ONE verdict row per venue book per check, each carrying the count of
venue orders it examined (§3 condition 3(a): a shadow that did not run also
reports zero withholds, so completeness is checked by counting rows). Rows go
to data/admission/venue_check/{YYYY-MM}.jsonl — deliberately NOT the withhold
event file data/admission/{YYYY-MM}.jsonl, which the slot watcher reads as
"this slot was withheld". A shadow verdict is not a withhold.

Never raises into the pipeline: `run_shadow_check` catches everything, and a
failure of the check itself is recorded as a verdict row with
`check_error` set.
"""
from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Iterable
from zoneinfo import ZoneInfo

from ..config_loader import DATA_DIR, TRADES_DIR

logger = logging.getLogger("llmlab.venue_check")

VENUE_CHECK_DIRNAME = "venue_check"
REPAIRS_FILENAME = "repairs.jsonl"

TICK_WITHHELD_VENUE_UNREACHABLE = "TICK_WITHHELD_VENUE_UNREACHABLE"
BOOK_WITHHELD_UNACCOUNTED_ORDERS = "BOOK_WITHHELD_UNACCOUNTED_ORDERS"
TICK_WITHHELD_BOOKS_DIVERGED = "TICK_WITHHELD_BOOKS_DIVERGED"
# A fault in the check itself, not the venue's (H-RES-133 section 1.2; its
# amendment row registers it before the first enforcing tick).
TICK_WITHHELD_VENUE_CHECK_ERROR = "TICK_WITHHELD_VENUE_CHECK_ERROR"

PROCEED = "proceed"
WOULD_WITHHOLD = "would_withhold"

SCOPE_INTRADAY = "intraday"
SCOPE_EOD = "EOD"

# When a book has no committed cycle at all (a new book, or both months' logs
# absent) the window has no anchor. A week covers any gap the lab has had.
NO_ANCHOR_LOOKBACK = timedelta(days=7)
# Alpaca's `after` filters on submission time; a cycle's first order is
# submitted after its cycle_id stamp, so a minute of slack only widens.
WINDOW_SLACK = timedelta(minutes=1)
PAGE_LIMIT = 500

CYCLE_FORMAT = "%Y%m%dT%H%M%SZ"
EASTERN = ZoneInfo("America/New_York")


# The intraday slot grid (slot_identity_guard_ruling_2026-11-21): 13 slots,
# 09:30 to 15:30 ET on the hour and half hour. The EOD pass is its day's last
# admission point, after every intraday slot.
FIRST_SLOT = (9, 30)
LAST_SLOT = (15, 30)
EOD_SLOT = "EOD"


def slot_identifier(boundary: tuple[str, str] | None) -> str | None:
    """The slot identifier of a (V) pass: the boundary key (day, "HH:MM") or
    (day, "EOD") joined with "T", as "2027-01-04T09:30" or "2026-12-31TEOD".
    The intraday form is src/logging/tick_spacing.slot_identity's slot_id."""
    if not boundary:
        return None
    day, slot = boundary
    return f"{day}T{slot}"


def _slot_key(slot_id: Any, *, allow_eod: bool) -> tuple[str, int] | None:
    """(day, position in the day) for a valid slot identifier, else None.
    Intraday slots order by minute of the day; EOD comes after all of them."""
    if not isinstance(slot_id, str) or len(slot_id) < 12 or slot_id[10] != "T":
        return None
    day, slot = slot_id[:10], slot_id[11:]
    try:
        datetime.strptime(day, "%Y-%m-%d")
    except ValueError:
        return None
    if slot == EOD_SLOT:
        return (day, 24 * 60) if allow_eod else None
    if len(slot) != 5 or slot[2] != ":" or not (slot[:2].isdigit() and slot[3:].isdigit()):
        return None
    h, m = int(slot[:2]), int(slot[3:])
    if m not in (0, 30) or not FIRST_SLOT <= (h, m) <= LAST_SLOT:
        return None
    return day, h * 60 + m


def enforcement_state(settings: dict[str, Any] | None,
                      slot_id: str | None) -> tuple[bool, str | None]:
    """(enforcing?, problem or None) for the (V) pass of slot `slot_id`.

    The flag (H-RES-126 section 4.3; H-RES-133 section 1.4; hub H-OPS-197) is
    two keys of `settings["venue_check"]`:

      enforced       only the JSON literal `true` enforces;
      enforced_from  the slot identifier of the first enforcing slot, an
                     intraday slot on the grid ("2027-01-04T09:30"), never a
                     wall-clock time. (V) enforces for that slot and every
                     later one; every slot before it, the previous day's EOD
                     pass included, stays shadow.

    SHADOW BY DEFAULT: no block, `enforced` absent or false, or a slot before
    `enforced_from`. When `enforced` is anything but a boolean, or is true with
    `enforced_from` missing or not a valid slot identifier, or the pass has no
    valid slot identifier of its own, (V) also stays in shadow and the second
    value names the problem, for the caller to record. The flip is a deliberate
    configuration change recorded in the ledger, so a value that is not plainly
    that change is not it. The revert is the same flag."""
    block = (settings or {}).get("venue_check")
    if block is None:
        return False, None
    if not isinstance(block, dict):
        return False, f"venue_check is {block!r}, not an object"
    raw = block.get("enforced", False)
    if raw is False:
        return False, None
    if raw is not True:
        return False, f"venue_check.enforced is {raw!r}, not true or false"
    start_raw = block.get("enforced_from")
    start = _slot_key(start_raw, allow_eod=False)
    if start is None:
        return False, (f"venue_check.enforced is true but enforced_from {start_raw!r} is not "
                       "a slot identifier (YYYY-MM-DDTHH:MM, a slot from 09:30 to 15:30 ET)")
    here = _slot_key(slot_id, allow_eod=True)
    if here is None:
        return False, f"this (V) pass has no valid slot identifier ({slot_id!r})"
    return here >= start, None


def is_enforced(settings: dict[str, Any] | None, slot_id: str | None) -> bool:
    """True only when the flag enforces for slot `slot_id` (enforcement_state)."""
    return enforcement_state(settings, slot_id)[0]


def withheld_books(rows: list[dict[str, Any]]) -> dict[str, str]:
    """book -> withhold class, from ENFORCED rows only (shadow rows withhold nothing).

    A would-withhold verdict withholds at its own class and scope (decide()).
    A row whose check failed on our side (`check_error`) fails CLOSED under
    enforcement, as Gate A does: every venue book is withheld, under
    TICK_WITHHELD_VENUE_CHECK_ERROR (H-RES-133 section 1.2). A venue query that
    could not be completed is not a check error: run_check records it as the
    TICK_WITHHELD_VENUE_UNREACHABLE verdict."""
    out: dict[str, str] = {}
    for r in rows:
        if not r.get("enforced"):
            continue
        if r.get("check_error"):
            out[r["book"]] = TICK_WITHHELD_VENUE_CHECK_ERROR
        elif r.get("verdict") == WOULD_WITHHOLD and r.get("would_withhold_class"):
            out[r["book"]] = r["would_withhold_class"]
    return out


def admission_dir() -> Path:
    return DATA_DIR / "admission"


def venue_check_path(now_utc: datetime, directory: Path | None = None) -> Path:
    base = directory or (admission_dir() / VENUE_CHECK_DIRNAME)
    return base / f"{now_utc.astimezone(timezone.utc).strftime('%Y-%m')}.jsonl"


def cycle_of(client_order_id: str) -> tuple[str, str] | None:
    """(book, cycle_id) from `{book}-{cycle_id}-{seq:02d}-a{attempt}`, or None
    for an id not in that format."""
    parts = str(client_order_id or "").split("-")
    if len(parts) != 4 or not parts[3].startswith("a"):
        return None
    try:
        datetime.strptime(parts[1], CYCLE_FORMAT)
    except ValueError:
        return None
    return parts[0], parts[1]


def cycle_time(cycle_id: str) -> datetime:
    return datetime.strptime(cycle_id, CYCLE_FORMAT).replace(tzinfo=timezone.utc)


def _months(now_utc: datetime) -> list[str]:
    """This month and the previous one: the window may cross a month boundary
    (demonstration (vii))."""
    first = now_utc.astimezone(timezone.utc).replace(day=1)
    prev = (first - timedelta(days=1)).strftime("%Y-%m")
    return [prev, first.strftime("%Y-%m")]


@dataclass
class BookLog:
    cycles: set[str] = field(default_factory=set)
    last_cycle: str | None = None
    unparseable_lines: int = 0


def read_book_log(book: str, months: Iterable[str], trades_dir: Path | None = None) -> BookLog:
    """Every cycle_id in this book's committed decision log for `months`, any
    row kind (model-call or administrative). A torn line is counted, not fatal:
    the guards own torn-line policy; here it only means fewer accounted ids,
    which errs toward a would-withhold, never toward a silent proceed."""
    out = BookLog()
    base = trades_dir or TRADES_DIR
    for m in months:
        p = base / f"{book}_{m}.jsonl"
        if not p.exists():
            continue
        with open(p, encoding="utf-8", errors="replace") as f:
            for line in f:
                if not line.strip():
                    continue
                try:
                    c = json.loads(line).get("cycle_id")
                except (json.JSONDecodeError, AttributeError):
                    out.unparseable_lines += 1
                    continue
                if c:
                    out.cycles.add(str(c))
    out.last_cycle = max(out.cycles) if out.cycles else None
    return out


def read_repairs(book: str, path: Path | None = None) -> set[str]:
    """cycle_ids a ledgered repair record accounts for, for this book. A repair
    row: {"book", "cycle_id", "order_ids", "ledger_entry", "repaired_utc"}; one
    without `ledger_entry` is not ledgered and accounts for nothing
    (r4_notes_gate_a_and_repair.md §2 item 3)."""
    p = path or (admission_dir() / REPAIRS_FILENAME)
    out: set[str] = set()
    if not p.exists():
        return out
    for line in p.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            logger.warning("repairs.jsonl: unparseable line skipped")
            continue
        if r.get("book") == book and r.get("cycle_id") and r.get("ledger_entry"):
            out.add(str(r["cycle_id"]))
    return out


def prior_unaccounted(book: str, months: Iterable[str], directory: Path | None = None) -> set[str]:
    """Cycle ids the most recent prior verdict for this book recorded as
    unaccounted. Carrying them forward is what stops the window advancing past
    an unaccounted order once the book's log moves on."""
    latest: dict[str, Any] | None = None
    for m in months:
        p = (directory or (admission_dir() / VENUE_CHECK_DIRNAME)) / f"{m}.jsonl"
        if not p.exists():
            continue
        for line in p.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            # A row that could not see the venue carries no findings; it must
            # not erase the ones before it.
            if (r.get("book") == book and not r.get("check_error")
                    and r.get("venue_reachable") is not False):
                latest = r
    if not latest:
        return set()
    return {str(u["cycle_id"]) for u in latest.get("unaccounted") or [] if u.get("cycle_id")}


def fetch_orders_since(broker: Any, since: datetime) -> list[dict[str, Any]]:
    """Every venue order submitted after `since`, all statuses, paginated."""
    orders: dict[str, dict[str, Any]] = {}
    cursor = since
    while True:
        page = broker._request("GET", "/v2/orders", params={
            "status": "all", "after": cursor.isoformat(), "limit": PAGE_LIMIT,
            "direction": "asc", "nested": "false"})
        for o in page:
            orders[o["id"]] = o
        if len(page) < PAGE_LIMIT:
            return list(orders.values())
        cursor = datetime.fromisoformat(str(page[-1]["submitted_at"]).replace("Z", "+00:00"))


@dataclass
class BookVerdict:
    book: str
    window_start_cycle: str | None
    last_committed_cycle: str | None
    orders_examined: int
    unaccounted: list[dict[str, Any]]
    log_unparseable_lines: int = 0

    @property
    def id_ok(self) -> bool:
        return not self.unaccounted


def primary_test(book: str, orders: list[dict[str, Any]], log: BookLog,
                 repaired: set[str], carried: set[str], now_utc: datetime) -> BookVerdict:
    """The id test for one book over orders already fetched."""
    accounted = log.cycles | repaired
    still_open = sorted(c for c in carried if c not in accounted)
    anchors = [c for c in [log.last_cycle, *still_open] if c]
    start = min(anchors) if anchors else None
    since = cycle_time(start) if start else now_utc - NO_ANCHOR_LOOKBACK
    mine, unaccounted = [], []
    for o in orders:
        bc = cycle_of(o.get("client_order_id", ""))
        if bc is None or bc[0] != book:
            continue
        if cycle_time(bc[1]) < since:
            continue
        mine.append(o)
        if bc[1] not in accounted:
            unaccounted.append({
                "client_order_id": o.get("client_order_id"), "cycle_id": bc[1],
                "symbol": o.get("symbol"), "side": o.get("side"), "status": o.get("status"),
                "filled_qty": o.get("filled_qty"), "submitted_at": o.get("submitted_at")})
    return BookVerdict(book=book, window_start_cycle=start, last_committed_cycle=log.last_cycle,
                       orders_examined=len(mine), unaccounted=unaccounted,
                       log_unparseable_lines=log.unparseable_lines)


def decide(verdicts: list[BookVerdict], quantity_clean: bool | None,
           reachable: bool) -> dict[str, tuple[str, str | None]]:
    """book -> (verdict, would-withhold class). The §2 scope rule."""
    if not reachable:
        return {v.book: (WOULD_WITHHOLD, TICK_WITHHELD_VENUE_UNREACHABLE) for v in verdicts}
    if quantity_clean is False:
        return {v.book: (WOULD_WITHHOLD, TICK_WITHHELD_BOOKS_DIVERGED) for v in verdicts}
    return {v.book: ((PROCEED, None) if v.id_ok else
                     (WOULD_WITHHOLD, BOOK_WITHHELD_UNACCOUNTED_ORDERS)) for v in verdicts}


def _quantity_test(broker: Any, books: list[str], cycle_id: str,
                   load_portfolios: Callable[[list[str]], list[Any]] | None) -> Any:
    """`reconcile`, called unchanged, exactly as the post-cycle hook calls it
    (same params, same probe terms) — but never recorded and never handled."""
    from ..config_loader import load_settings, reconciliation_params
    from ..execution.administrative import administrative_cash_usd, administrative_positions
    from ..execution.reconciliation import reconcile
    settings = load_settings()
    mode = settings.get("mode", "paper")
    if load_portfolios is None:
        from ..portfolio.portfolio import load_portfolio
        portfolios = [load_portfolio(k) for k in books]
    else:
        portfolios = load_portfolios(books)
    from ..execution.account_pin import since as _account_since
    start = _account_since(settings, mode)
    return reconcile(portfolios, broker, cycle_id, **reconciliation_params(settings),
                     probe_cash_usd=administrative_cash_usd(mode, since=start),
                     probe_positions=administrative_positions(mode, since=start))


class VenueQueryError(RuntimeError):
    """A call into the venue client raised: the venue query was not completed."""


class _VenueCalls:
    """The venue client, with every call into it marked. An exception a call
    raises comes out as VenueQueryError, so run_check can tell a venue query
    that could not be completed (TICK_WITHHELD_VENUE_UNREACHABLE) from an error
    on our side (TICK_WITHHELD_VENUE_CHECK_ERROR). The calls themselves, and
    reconcile, are unchanged."""

    def __init__(self, broker: Any) -> None:
        self._broker = broker

    def __getattr__(self, name: str) -> Any:
        attr = getattr(self._broker, name)
        if not callable(attr):
            return attr

        def call(*args: Any, **kwargs: Any) -> Any:
            try:
                return attr(*args, **kwargs)
            except Exception as e:  # noqa: BLE001 — re-raised, marked as the venue's
                raise VenueQueryError(f"{type(e).__name__}: {e}") from e
        return call


def run_check(broker: Any, books: list[str], now_utc: datetime, *, scope: str,
              boundary: tuple[str, str] | None = None,
              trades_dir: Path | None = None, repairs_path: Path | None = None,
              verdict_dir: Path | None = None,
              load_portfolios: Callable[[list[str]], list[Any]] | None = None,
              quantity_test: Callable[[Any, list[str], str], Any] | None = None,
              enforced: bool = False,
              ) -> list[dict[str, Any]]:
    """Evaluate (V) for every venue book and return one row per book. Pure of
    side effects apart from venue GETs; the caller records and alerts.

    `quantity_test(broker, books, cycle_id)` replaces the production quantity
    test for a caller that is not the validation account (the demonstrations
    on the separate test account, whose unallocated cash and probe terms are
    not the committed ones). Production passes nothing.

    Only a venue query that cannot be completed is caught here, as the
    unreachable verdict. Any other error propagates, and run_shadow_check
    records it as a check error."""
    now_utc = now_utc.astimezone(timezone.utc)
    venue = _VenueCalls(broker)
    cycle_id = "pretrade-" + now_utc.strftime(CYCLE_FORMAT)
    months = _months(now_utc)
    logs = {b: read_book_log(b, months, trades_dir) for b in books}
    repaired = {b: read_repairs(b, repairs_path) for b in books}
    carried = {b: prior_unaccounted(b, months, verdict_dir) for b in books}

    # The window for the one account-wide query is the earliest book window.
    starts = []
    for b in books:
        anchors = [c for c in [logs[b].last_cycle, *(carried[b] - logs[b].cycles - repaired[b])] if c]
        starts.append(cycle_time(min(anchors)) if anchors else now_utc - NO_ANCHOR_LOOKBACK)
    since = (min(starts) if starts else now_utc) - WINDOW_SLACK

    reachable, error = True, ""
    orders: list[dict[str, Any]] = []
    open_count: int | None = None
    open_ids: list[str] = []
    quantity: Any = None
    try:
        orders = fetch_orders_since(venue, since)
        opens = venue._request("GET", "/v2/orders", params={"status": "open", "limit": PAGE_LIMIT})
        open_count = len(opens)
        open_ids = [str(o.get("client_order_id")) for o in opens][:50]
        quantity = (quantity_test(venue, books, cycle_id) if quantity_test is not None
                    else _quantity_test(venue, books, cycle_id, load_portfolios))
    except VenueQueryError as e:  # unreachable is a verdict, not a crash
        reachable, error = False, str(e)

    verdicts = [primary_test(b, orders, logs[b], repaired[b], carried[b], now_utc) for b in books]
    q_clean = None if quantity is None else bool(quantity.clean)
    decisions = decide(verdicts, q_clean, reachable)
    id_failed = sorted(v.book for v in verdicts if not v.id_ok)
    q_events = [] if quantity is None else [e.to_dict() for e in quantity.events]

    rows = []
    for v in verdicts:
        verdict, cls = decisions[v.book]
        row: dict[str, Any] = {
            "check": "V", "shadow": not enforced, "enforced": enforced, "scope": scope,
            "timestamp": now_utc.isoformat(), "book": v.book,
            "verdict": verdict, "would_withhold_class": cls,
            "orders_examined": v.orders_examined,
            "window_start_cycle": v.window_start_cycle,
            "last_committed_cycle": v.last_committed_cycle,
            "unaccounted": v.unaccounted,
            "id_test_ok": v.id_ok if reachable else None,
            "quantity_test_clean": q_clean,
            "quantity_events": q_events,
            "venue_reachable": reachable,
            "open_orders_count": open_count,
        }
        if boundary is not None:
            row["boundary_day"], row["boundary_slot"] = boundary
        if cls == TICK_WITHHELD_BOOKS_DIVERGED:
            row["books_to_repair"] = id_failed
        if open_count:
            row["open_order_ids"] = open_ids
        if error:
            row["venue_error"] = error
        if v.log_unparseable_lines:
            row["log_unparseable_lines"] = v.log_unparseable_lines
        rows.append(row)
    return rows


def record_rows(rows: list[dict[str, Any]], *, directory: Path | None = None) -> bool:
    if not rows:
        return True
    target = venue_check_path(datetime.fromisoformat(rows[0]["timestamp"]), directory)
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        with open(target, "a", encoding="utf-8", newline="\n") as f:
            for r in rows:
                f.write(json.dumps(r, sort_keys=True) + "\n")
        return True
    except Exception as e:  # noqa: BLE001 — a lost shadow row is logged, never fatal
        logger.error("(V) shadow: verdict rows not written: %s", e)
        return False


def _alert(rows: list[dict[str, Any]], scope: str, day: str, enforced: bool = False) -> None:
    """Pages for the shadow results. A would-withhold is CRITICAL in shadow too:
    an unaccounted order is a lost decision record whether or not (V) enforces,
    and an unexplained shadow withhold is what blocks the flip. The open-order
    check is CRITICAL by registration."""
    from ..alerts import send_alert
    would = [r for r in rows if r["verdict"] == WOULD_WITHHOLD]
    if would:
        cls = sorted({r["would_withhold_class"] for r in would})
        books = sorted(r["book"] for r in would)
        unacc = [u["client_order_id"] for r in would for u in r.get("unaccounted") or []]
        if enforced:
            effect = ("No model was prompted for them and they placed no order this tick."
                      if scope == SCOPE_INTRADAY else
                      "Their end-of-day stop sweep is suspended; the closing snapshot ran.")
            send_alert("CRITICAL", f"(V) withheld: {', '.join(cls)}",
                       f"The pre-trade venue check (ENFORCING, {scope}) withheld "
                       f"{', '.join(books)}. {effect} They stay withheld until repaired. "
                       f"Unaccounted order ids: {unacc[:20] or 'none'}. "
                       f"Venue error: {would[0].get('venue_error') or 'none'}.",
                       {"scope": scope, "classes": cls, "books": books, "enforced": True},
                       kind="venue_check_enforced",
                       dedup_key=f"venue_check_enforced:{scope}:{'/'.join(cls)}:{day}")
        else:
            send_alert("CRITICAL", f"(V) shadow would withhold: {', '.join(cls)}",
                       f"The pre-trade venue check (shadow, {scope}) would withhold "
                       f"{', '.join(books)}. Nothing was withheld: (V) is logging-only. "
                       f"Unaccounted order ids: {unacc[:20] or 'none'}. "
                       f"Venue error: {would[0].get('venue_error') or 'none'}.",
                       {"scope": scope, "classes": cls, "books": books},
                       kind="venue_check_shadow",
                       dedup_key=f"venue_check_shadow:{scope}:{'/'.join(cls)}:{day}")
    opens = next((r["open_orders_count"] for r in rows if r.get("open_orders_count")), 0)
    if opens:
        send_alert("CRITICAL", f"Open orders at the venue before the tick: {opens}",
                   f"The pre-trade venue check ({scope}) found {opens} open order(s) on the "
                   "account. Every order the pipeline places is resolved to a terminal "
                   "state before its run ends, so an open order is unaccounted state: a "
                   "cancel that failed, or an after-close order left queued. Ids: "
                   f"{rows[0].get('open_order_ids')}. Not withheld (open-order check is "
                   "logging-only until the hub rules).",
                   {"scope": scope, "open_orders": opens},
                   kind="venue_open_orders", dedup_key=f"venue_open_orders:{scope}:{day}")


def run_shadow_check(settings: dict[str, Any], books: list[str], now_utc: datetime, *,
                     scope: str, boundary: tuple[str, str] | None = None,
                     broker: Any = None) -> list[dict[str, Any]]:
    """Pipeline entry point. Builds its own read-only BrokerClient (never the
    Executor's: the order path is not touched), runs the check, records one row
    per venue book, pages, and returns the rows. Never raises.

    `boundary` is the pass's (day, slot) key; its slot identifier decides
    shadow or enforcing (enforcement_state). In shadow (the default) it
    enforces nothing. Enforcing, it
    still only reports: the rows carry `enforced: true`, and the CALLER acts on
    `withheld_books(rows)`, writing the withhold events and leaving those books
    out of the tick (or, at end of day, suspending their stop sweep)."""
    now_utc = now_utc.astimezone(timezone.utc)
    enforced, flag_problem = enforcement_state(settings, slot_identifier(boundary))
    mode_label = "enforcing" if enforced else "shadow"
    if flag_problem:
        # Recorded once: an ERROR in this run's log, and one WARN a day.
        logger.error("(V) flag not applied, staying in SHADOW: %s", flag_problem)
        try:
            from ..alerts import send_alert
            send_alert("WARN", "(V) flag not applied: staying in shadow",
                       f"{flag_problem}. (V) runs in shadow until config/settings.json "
                       "carries venue_check.enforced true with a valid enforced_from slot "
                       "and the pass has a slot identifier.",
                       {"problem": flag_problem}, kind="venue_check_flag",
                       dedup_key=f"venue_check_flag:{now_utc.strftime('%Y-%m-%d')}")
        except Exception as e:  # noqa: BLE001
            logger.exception("(V) flag alert failed: %s", e)
    try:
        if not books:
            return []
        if broker is None:
            from ..execution.broker import BrokerClient
            broker = BrokerClient(settings["mode"])
        rows = run_check(broker, books, now_utc, scope=scope, boundary=boundary,
                         enforced=enforced)
    except Exception as e:  # noqa: BLE001 — never raises; enforcing, withheld_books fails it closed
        # (TICK_WITHHELD_VENUE_CHECK_ERROR): an error on our side, never the venue's.
        logger.exception("(V) %s check failed to run: %s", mode_label, e)
        rows = [{"check": "V", "shadow": not enforced, "enforced": enforced, "scope": scope,
                 "timestamp": now_utc.isoformat(), "book": b, "verdict": None,
                 "would_withhold_class": None, "orders_examined": None,
                 "check_error": f"{type(e).__name__}: {e}"} for b in books]
    record_rows(rows)
    for r in rows:
        logger.info("(V) %s [%s] %s: %s%s (%s orders examined)", mode_label, scope, r["book"],
                    r.get("verdict"), f" {r['would_withhold_class']}" if r.get(
                        "would_withhold_class") else "", r.get("orders_examined"))
    try:
        if not any(r.get("check_error") for r in rows):
            _alert(rows, scope, now_utc.astimezone(EASTERN).strftime("%Y-%m-%d"), enforced)
        elif enforced:
            from ..alerts import send_alert
            send_alert("CRITICAL", "(V) check did not run: venue books withheld",
                       f"{rows[0]['check_error']}. (V) is ENFORCING, so it fails closed: "
                       f"every venue book is withheld this {scope} pass "
                       f"({TICK_WITHHELD_VENUE_CHECK_ERROR}).", {"scope": scope},
                       kind="venue_check_enforced",
                       dedup_key=f"venue_check_error_enforced:{scope}:{now_utc.strftime('%Y-%m-%d')}")
        else:
            from ..alerts import send_alert
            send_alert("WARN", "(V) shadow check did not run",
                       f"{rows[0]['check_error']}. Recorded as check_error rows; no tick "
                       "was affected (shadow).", {"scope": scope},
                       kind="venue_check_shadow",
                       dedup_key=f"venue_check_error:{scope}:{now_utc.strftime('%Y-%m-%d')}")
    except Exception as e:  # noqa: BLE001
        logger.exception("(V) %s alert failed: %s", mode_label, e)
    return rows
