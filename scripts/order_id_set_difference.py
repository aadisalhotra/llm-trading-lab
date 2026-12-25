"""Offline order-id set difference — the nightly instrument.

tick_admission_guards_ruling.md rev. 5 §3 condition 2 (the offline replay of
(V)'s primary test) and §3 "Gate B": if (V) is not enforcing, this runs after
every session's close and is the only instrument that sees the fourth route's
post-save half, as a DECISION_RECORD_LOST finding the next morning.

Every venue order since the 2026-11-06 cutover is classified by its
client_order_id segment:

  * a BOOK order is accounted when its cycle_id appears in THAT book's
    committed decision log on origin/main (administrative rows included), or in
    a ledgered repair (data/admission/repairs.jsonl with a ledger_entry);
  * a PROBE order (FORCED_PROBE_*) is accounted when its cycle has a committed
    record in data/barrier_probe/ — the 2026-11-18 10:38 run (cycle
    20261118T153801Z) is the case: probe orders with no committed record;
  * anything else is an unknown segment and is listed.

Expected: zero unaccounted book orders, zero unrecorded probe cycles beyond
those already ledgered, zero unknown segments, zero book orders at/after the
session's own close (13:00 ET on an early close).

A clean result must mean something was compared (2026-12-22, H-OPS-205). So:
  * the account read is the pinned one (src/execution/account_pin.py): keys that
    reach another account would list no book order and look clean;
  * the difference is taken both ways: a venue order a committed decision record
    names that the venue does not list is a finding (RECORDED BUT NOT AT VENUE);
  * for the nightly run, every venue book must have a committed record for the
    session, or the session was not covered and the result is not clean.

A session's comparison covers every order submitted up to the end of its ET date,
on both sides (H-OPS-243). On 2026-12-24 a run seven hours late, at 10:42 ET,
compared 2026-12-23 and called that morning's probe unrecorded, because its record
was committed after the run's checkout. Later orders are not skipped: the
comparison starts at the account's first order, so their own night has them.

The mode is the committed one, so the same instrument reads the paper account
now and the live account from the go-live. Orders are read from the pinned
account's start.

READ-ONLY: GET /v2/account and GET /v2/orders on the endpoint the committed mode
binds. Writes nothing; the report goes to stdout. Exit 0 when clean, 1 when
anything is unaccounted, 2 when the venue cannot be read. The nightly schedule
is scripts/nightly_venue_record.py (.github/workflows/nightly_venue.yml).

Usage: python scripts/order_id_set_difference.py [REPO_ROOT]
"""
from __future__ import annotations

import json
import subprocess
import sys
from collections import Counter
from datetime import date, datetime, time, timedelta, timezone
from functools import lru_cache
from pathlib import Path
from zoneinfo import ZoneInfo

# The repo-root argument is read only when this file is the program: the nightly
# script imports it with arguments of its own.
ROOT = (Path(sys.argv[1]).resolve() if __name__ == "__main__" and len(sys.argv) > 1
        else Path(__file__).resolve().parents[1])
sys.path.insert(0, str(ROOT))

from scripts.export_venue_history import fetch_orders as fetch_all_orders  # noqa: E402
from scripts.export_venue_history import flatten_orders  # noqa: E402
from src import nyse_calendar  # noqa: E402
from src.config_loader import live_cohort_keys, load_env, load_settings  # noqa: E402
from src.execution import account_pin  # noqa: E402
from src.execution.administrative import PROBE_BOOK_PREFIX  # noqa: E402
from src.execution.broker import BrokerClient  # noqa: E402

VENUE_MODES = ("broker_paper", "live")
EASTERN = ZoneInfo("America/New_York")
# Probe cycles whose missing record is already ledgered. Listed, not failed.
LEDGERED_LOST_PROBE_RECORDS = {
    "20261118T153801Z": "barrier_probe_record_lost_2026_11_18 (run 44337543855)",
}

# Any of these non-empty makes the result not clean.
FINDINGS = ("unaccounted", "recorded_not_at_venue", "outside_session", "unknown_segment",
            "probe_cycles_unrecorded", "books_without_a_session_record")


def git_show(path: str) -> str | None:
    r = subprocess.run(["git", "-C", str(ROOT), "show", f"origin/main:{path}"],
                       capture_output=True)
    return r.stdout.decode("utf-8") if r.returncode == 0 else None


def months_since(start: datetime, end: datetime) -> list[str]:
    out, y, m = [], start.year, start.month
    while (y, m) <= (end.year, end.month):
        out.append(f"{y:04d}-{m:02d}")
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def committed_cycles(book: str, months: list[str]) -> set[str]:
    cycles: set[str] = set()
    for m in months:
        raw = git_show(f"data/trades/{book}_{m}.jsonl")
        for line in (raw or "").splitlines():
            if line.strip():
                c = json.loads(line).get("cycle_id")
                if c:
                    cycles.add(c)
    raw = git_show("data/admission/repairs.jsonl")
    for line in (raw or "").splitlines():
        if line.strip():
            r = json.loads(line)
            if r.get("book") == book and r.get("ledger_entry") and r.get("cycle_id"):
                cycles.add(r["cycle_id"])
    return cycles


def probe_record_cycles(months: list[str]) -> set[str]:
    cycles: set[str] = set()
    for m in months:
        for line in (git_show(f"data/barrier_probe/{m}.jsonl") or "").splitlines():
            if line.strip():
                cycles.add(json.loads(line).get("cycle_id"))
    return cycles


def session_end(session: date) -> datetime:
    """Midnight ET at the end of the session's date."""
    return datetime.combine(session + timedelta(days=1), time(0), EASTERN)


def committed_order_ids(book: str, months: list[str], mode: str, since: datetime,
                        until: datetime | None = None) -> set[str]:
    """Every venue order id the book's committed decision records name, for
    orders submitted at or after `since` and, if given, before `until`."""
    ids: set[str] = set()
    for m in months:
        for line in (git_show(f"data/trades/{book}_{m}.jsonl") or "").splitlines():
            if not line.strip():
                continue
            rec = json.loads(line)
            if rec.get("execution_mode") != mode:
                continue
            for e in rec.get("executions") or []:
                bo = e.get("broker_order") or {}
                at = bo.get("submitted_at")
                if bo.get("client_order_id") and at and _utc(at) >= since \
                        and (until is None or _utc(at) < until):
                    ids.add(bo["client_order_id"])
    return ids


def books_without_a_record(session: date, books: list[str], mode: str) -> list[str]:
    """The venue books with no committed decision record in `mode` for `session`."""
    day, out = session.isoformat(), []
    for b in books:
        raw = git_show(f"data/trades/{b}_{day[:7]}.jsonl") or ""
        recs = (json.loads(x) for x in raw.splitlines() if x.strip())
        if not any(r.get("date") == day and r.get("execution_mode") == mode for r in recs):
            out.append(b)
    return out


def _utc(stamp: str) -> datetime:
    return datetime.fromisoformat(stamp.replace("Z", "+00:00"))


@lru_cache(maxsize=None)
def session_hours(day: date) -> tuple[time, time] | None:
    return nyse_calendar.session(day)


def after_close(submitted_at: str) -> bool:
    """Outside the session of its own ET date, by the NYSE calendar: early
    closes count, and any time on a day with no session does too."""
    t = _utc(submitted_at).astimezone(EASTERN)
    hours = session_hours(t.date())
    return hours is None or not (hours[0] <= t.time() < hours[1])


def compare(orders: list[dict], *, cycles: dict[str, set[str]], recorded_ids: dict[str, set[str]],
            probe_records: set[str], uncovered: list[str]) -> dict:
    """The set difference itself. Pure: no venue, no git."""
    book_orders, probe, unknown, unaccounted = [], [], [], []
    for o in orders:
        parts = (o.get("client_order_id") or "").split("-")
        seg, cyc = (parts[0], parts[1]) if len(parts) == 4 else ("", "")
        if seg.startswith(PROBE_BOOK_PREFIX):
            probe.append((cyc, o))
        elif seg in cycles:
            book_orders.append(o)
            if cyc not in cycles[seg]:
                unaccounted.append(o)
        else:
            unknown.append(o)
    unrecorded = sorted({c for c, _ in probe} - probe_records)
    at_venue = {o.get("client_order_id") for o in orders}
    out = {
        "orders": len(orders),
        "last_submitted_at": max((o["submitted_at"] for o in orders), default=None),
        "book_orders": len(book_orders),
        "book_orders_by_book": dict(sorted(Counter(
            o["client_order_id"].split("-")[0] for o in book_orders).items())),
        "book_orders_by_status": dict(sorted(Counter(o["status"] for o in book_orders).items())),
        "probe_orders": len(probe),
        "unaccounted": [_brief(o) for o in unaccounted],
        "recorded_not_at_venue": sorted(set().union(*recorded_ids.values()) - at_venue)
        if recorded_ids else [],
        "outside_session": [_brief(o) for o in book_orders if after_close(o["submitted_at"])],
        "unknown_segment": [_brief(o) for o in unknown],
        "probe_cycles_unrecorded": [c for c in unrecorded if c not in LEDGERED_LOST_PROBE_RECORDS],
        "probe_cycles_unrecorded_ledgered": [c for c in unrecorded if c in LEDGERED_LOST_PROBE_RECORDS],
        "books_without_a_session_record": uncovered,
    }
    out["clean"] = not any(out[k] for k in FINDINGS)
    return out


def _brief(o: dict) -> dict:
    return {k: o.get(k) for k in ("client_order_id", "symbol", "side", "status", "submitted_at")}


def run(client: BrokerClient, settings: dict, session: date | None = None) -> dict:
    """One set difference against the venue. Raises when the account is not
    pinned, is not the pinned one, or cannot be read. With a session, orders
    submitted after its ET date are counted and left to their own night."""
    mode = settings["mode"]
    since = account_pin.since(settings, mode)
    if since is None:
        raise RuntimeError(f"venue_account.{mode}.since is not set: the account cannot be checked")
    pin = account_pin.check_venue_account(client, settings, mode)

    def get(method: str, path: str, params: dict | None = None):
        assert method == "GET", "read-only instrument"
        return client._request(method, path, params=params, timeout=60)

    until = session_end(session) if session else None
    listed = flatten_orders(fetch_all_orders(get, since))
    orders = [o for o in listed if until is None or _utc(o["submitted_at"]) < until]
    months = months_since(since, datetime.now(timezone.utc))
    books = list(settings["models"])
    head = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "origin/main"],
                          capture_output=True, text=True).stdout.strip()
    if not head:
        raise RuntimeError("origin/main cannot be read")
    out = compare(
        orders,
        cycles={b: committed_cycles(b, months) for b in books},
        recorded_ids={b: committed_order_ids(b, months, mode, since, until) for b in books},
        probe_records=probe_record_cycles(months),
        uncovered=books_without_a_record(session, live_cohort_keys(settings), mode) if session else [])
    return {"mode": mode, "account": pin["account"], "since": since.isoformat(),
            "origin_main": head, "session": session.isoformat() if session else None,
            "orders_after_session": len(listed) - len(orders)} | out


def main() -> int:
    load_env()
    settings = load_settings()
    if settings["mode"] not in VENUE_MODES:
        print(f"mode is {settings['mode']!r}; there is no venue account to read")
        return 2
    try:
        out = run(BrokerClient(settings["mode"]), settings)
    except Exception as e:  # noqa: BLE001 — reported, exit 2
        print(f"VENUE UNREADABLE: {type(e).__name__}: {e}")
        return 2
    print(json.dumps(out, indent=2))
    print("CLEAN" if out["clean"] else "NOT CLEAN: " + ", ".join(k for k in FINDINGS if out[k]))
    return 0 if out["clean"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
