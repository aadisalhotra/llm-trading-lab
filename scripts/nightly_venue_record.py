"""The nightly venue record: B5, and the fee and fill capture. Read-only at the venue.

Two instruments, one run after every NYSE session (.github/workflows/nightly_venue.yml):

1. SET DIFFERENCE (sweep B5; tick_admission_guards_ruling.md rev. 5 section 3
   condition 2; H-RES-133 section 2). scripts/order_id_set_difference.py, with
   its result appended to set_difference_<YYYY-MM>.jsonl, one row per run, a
   failed run included.

2. CAPTURE (h_res_126_go_live_rulings_2026-12-20.md section 1, condition 1).
   Every account activity of every type (fees, fills, dividends, interest,
   journals), as the venue returned it, appended to activities_<YYYY-MM>.jsonl.
   A fill also carries its order's client_order_id and book tag. The month is
   that of the activity's own ET date.

Files are under data/venue_nightly/<mode>/ and are append-only. Each run lists
the account's activities from its first and appends the ones not yet recorded,
by activity id. So a night that did not run, and a fee the venue posts late, are
both picked up by the next run. `captured_at` says when each row was read. A
recorded activity whose content later differs at the venue is appended again as
a new row marked `revision`, and reported.

TIMING. The venue posts a day's CAT and REG fees at 20:06-20:16 ET (every one of
the 44 posted from 2026-11-04 to 2026-12-04), so the run is after that. A session
counts as finished from 20:30 ET.

A LATE RUN (H-OPS-243; GitHub starts scheduled runs hours late). The set difference
counts orders up to the end of the session's ET date. A run that starts on a session
day between 09:00 ET and that day's end-of-day commit on main compares nothing and
records why (outcome `not_run`): orders are being placed, and their records are
committed after them. From 20:30 ET that day is the session compared, so the run
always compares, whether or not the end-of-day commit landed. The capture runs at
any hour. An activity goes to the session of its own ET date, and `account_cash` is
null once the account has activity after the session, when it is no longer that
session's cash.

captures_<YYYY-MM>.jsonl has one row per run: counts, the account's cash after
the postings, and for the session the inputs of the by-hand reconciliation
(docs/ops/nightly_reconciliation_template.md): fees by type, and by book the bases of
h_res_135_fee_allocation_conflict_ruling_2026-12-22.md: sell proceeds (REG),
executed fills (CAT), shares sold or sell fills (TAF). An executed fill is one FILL
activity, partial fills counted singly, which is what the venue bills: its CAT
"trades" equal that count on all 33 days posted from 2026-11-04 to 2026-12-21.
It allocates nothing.

The repo is public. The account number and id are removed from every row (the
venue writes the number into fee descriptions), and nothing is written if one,
or a credential value, is still present.

Never places, cancels or changes an order: GET requests only.

Exit 0 when both are clean. Exit 1 on a finding. Exit 2 when either could not
read the venue, after retries. One failing does not stop the other. Any non-zero exit also
sends one CRITICAL email.

Usage: python scripts/nightly_venue_record.py [--no-email] [--out DIR]
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import re
import subprocess
import sys
import time as _time
from collections import defaultdict
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts import order_id_set_difference as b5  # noqa: E402
from scripts.export_venue_history import (  # noqa: E402
    assert_no_secret, fetch_activities, fetch_orders, flatten_orders, scrub)
from src import nyse_calendar  # noqa: E402
from src.config_loader import force_utf8_console, load_env, load_settings, set_run_instant  # noqa: E402
from src.execution import account_pin  # noqa: E402
from src.execution.broker import BrokerAPIError, BrokerClient, book_from_order_id  # noqa: E402

logger = logging.getLogger("llmlab.nightly_venue_record")
EASTERN = ZoneInfo("America/New_York")
OUT = ROOT / "data" / "venue_nightly"
FINISHED_AT = time(20, 30)
TRADING_FROM = time(9, 0)
EOD_COMMIT = "end-of-day tick "      # the commit subject intraday.yml writes
ACCOUNT_START = datetime(2026, 8, 1, tzinfo=timezone.utc)   # before any account's first order


RETRY_WAITS_S = (10, 30, 60)


class Reader:
    """The broker client, GET only, with a transient failure retried. Repeating a
    read is safe. A refusal by the venue (any other 4xx) is raised at once."""

    def __init__(self, client: BrokerClient):
        self._client = client

    def _request(self, method: str, path: str, *, params: dict | None = None,
                 timeout: float = 60) -> Any:
        if method != "GET":
            raise ValueError("read-only instrument")
        for wait in (*RETRY_WAITS_S, None):
            try:
                return self._client._request(method, path, params=params, timeout=timeout)
            except BrokerAPIError as e:
                if wait is None or not (e.status in (0, 429) or e.status >= 500):
                    raise
                logger.warning("GET %s failed (status %s); retrying in %d s", path, e.status, wait)
                _time.sleep(wait)

    def get_account(self) -> dict[str, Any]:
        return self._request("GET", "/v2/account")


def last_finished_session(now: datetime) -> date:
    """The latest NYSE session whose fees have had time to post."""
    et = now.astimezone(EASTERN)
    day = et.date() if et.time() >= FINISHED_AT else et.date() - timedelta(days=1)
    for _ in range(10):
        if nyse_calendar.is_session_day(day):
            return day
        day -= timedelta(days=1)
    raise RuntimeError("no NYSE session found in the last ten days")


def eod_committed(day: date) -> bool:
    """Whether origin/main holds the end-of-day tick of `day` (ET). The subject's own stamp is read."""
    r = subprocess.run(["git", "-C", str(ROOT), "log", "origin/main", "--format=%s",
                        f"--since={day.isoformat()}T00:00:00Z"], capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        raise RuntimeError("origin/main cannot be read")
    return any(datetime.fromisoformat(s[len(EOD_COMMIT):].strip().replace("Z", "+00:00"))
               .astimezone(EASTERN).date() == day
               for s in r.stdout.splitlines() if re.fullmatch(EOD_COMMIT + r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", s))


def trading_now(now: datetime) -> str | None:
    """Why nothing can be compared at `now`, or None."""
    et = now.astimezone(EASTERN)
    if not (nyse_calendar.is_session_day(et.date()) and TRADING_FROM <= et.time() < FINISHED_AT):
        return None
    if eod_committed(et.date()):
        return None
    return (f"started {et:%Y-%m-%d %H:%M} ET, in that session and before its end-of-day commit: "
            "orders and their records are still arriving")


def activity_date(a: dict) -> str:
    """The activity's own ET date: `date` for a posting, the trade's ET day for a fill."""
    if a.get("date"):
        return str(a["date"])[:10]
    return datetime.fromisoformat(
        a["transaction_time"].replace("Z", "+00:00")).astimezone(EASTERN).date().isoformat()


def read_rows(folder: Path, stem: str) -> list[dict]:
    return [json.loads(line) for f in sorted(folder.glob(f"{stem}_*.jsonl"))
            for line in f.read_text(encoding="utf-8").splitlines() if line.strip()]


def append_rows(folder: Path, stem: str, month_rows: dict[str, list[dict]]) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for month, rows in sorted(month_rows.items()):
        with open(folder / f"{stem}_{month}.jsonl", "a", encoding="utf-8", newline="\n") as f:
            f.writelines(json.dumps(r, sort_keys=True) + "\n" for r in rows)


def new_activity_rows(activities: list[dict], orders: list[dict], recorded: list[dict],
                      captured_at: str) -> list[dict]:
    """The rows this run adds: activities not recorded, or recorded differently."""
    latest = {r["activity"]["id"]: r["activity"] for r in recorded}
    coid = {o["id"]: o.get("client_order_id") or "" for o in orders}
    rows = []
    for a in sorted(activities, key=lambda a: (activity_date(a), a["id"])):
        if latest.get(a["id"]) == a:
            continue
        row = {"captured_at": captured_at, "activity_date": activity_date(a), "activity": a}
        if a["id"] in latest:
            row["revision"] = True
        if a["activity_type"] == "FILL":
            row["client_order_id"] = coid.get(a.get("order_id"))
            row["book"] = book_from_order_id(row["client_order_id"] or "") or None
        rows.append(row)
    return rows


def session_inputs(rows: list[dict], day: str) -> dict[str, Any]:
    """What the by-hand reconciliation needs for one session. Facts, no allocation."""
    latest = {r["activity"]["id"]: r for r in rows}
    postings: dict[str, Decimal] = defaultdict(Decimal)
    by_book: dict[str, dict[str, Any]] = {}
    untagged = []
    for r in latest.values():
        a = r["activity"]
        if r["activity_date"] != day:
            continue
        if a["activity_type"] != "FILL":
            key = "/".join(x for x in (a["activity_type"], a.get("activity_sub_type")) if x)
            postings[key] += Decimal(str(a.get("net_amount") or 0))
            continue
        if not r.get("book"):
            untagged.append(a["id"])
            continue
        b = by_book.setdefault(r["book"], {"sell_proceeds": Decimal(0), "shares_sold": Decimal(0),
                                           "executed_shares": Decimal(0), "executed_fills": 0,
                                           "sell_fills": 0})
        qty = Decimal(str(a["qty"]))
        b["executed_fills"] += 1
        b["executed_shares"] += qty
        if str(a["side"]).startswith("sell"):
            b["sell_fills"] += 1
            b["shares_sold"] += qty
            b["sell_proceeds"] += qty * Decimal(str(a["price"]))
    return {"postings": {k: str(v) for k, v in sorted(postings.items())},
            "fills_by_book": {k: {n: str(x) if isinstance(x, Decimal) else x for n, x in v.items()}
                              for k, v in sorted(by_book.items())},
            "fills_without_a_book_tag": sorted(untagged),
            # A day that traded and has no fee is late posting, or a venue change.
            "fee_posting_absent": bool(by_book) and not any(k.startswith("FEE") for k in postings)}


def capture(client: BrokerClient, settings: dict, session: date, out: Path,
            captured_at: str) -> dict[str, Any]:
    """Read every activity, append the new ones, append the run's row."""
    mode = settings["mode"]
    if account_pin.since(settings, mode) is None:
        raise RuntimeError(f"venue_account.{mode}.since is not set: the account cannot be checked")
    account_pin.check_venue_account(client, settings, mode)

    def get(method: str, path: str, params: dict | None = None):
        assert method == "GET", "read-only capture"
        return client._request(method, path, params=params, timeout=60)

    account = get("GET", "/v2/account")
    ids = tuple(v for v in (str(account.get("account_number") or ""), str(account.get("id") or ""))
                if len(v) >= 4)
    # Activities first: a fill read here has its order in the later listing.
    activities = [scrub(a, ids) for a in fetch_activities(get)]
    orders = flatten_orders(fetch_orders(get, ACCOUNT_START))

    recorded = read_rows(out, "activities")
    new = new_activity_rows(activities, orders, recorded, captured_at)
    gone = sorted({r["activity"]["id"] for r in recorded} - {a["id"] for a in activities})
    # After the session's own date the balance includes later trading.
    later = sum(activity_date(a) > session.isoformat() for a in activities)
    row = {"captured_at": captured_at, "session": session.isoformat(), "mode": mode,
           "account_cash": None if later else str(account.get("cash")),
           "activities_after_session": later, "activities_at_venue": len(activities),
           "new_rows": len(new), "revised": [r["activity"]["id"] for r in new if r.get("revision")],
           "recorded_but_gone_at_venue": gone,
           **session_inputs(recorded + new, session.isoformat())}
    row["clean"] = not (row["revised"] or gone or row["fills_without_a_book_tag"])

    by_month: dict[str, list[dict]] = defaultdict(list)
    for r in new:
        by_month[r["activity_date"][:7]].append(r)
    secrets = list(ids) + [v for k, v in os.environ.items()
                           if k.startswith(("ALPACA_", "APCA_", "VENUE_ACCOUNT_")) and v and "://" not in v]
    assert_no_secret({"activities": json.dumps(new).encode(), "capture": json.dumps(row).encode()}, secrets)
    append_rows(out, "activities", by_month)
    append_rows(out, "captures", {session.isoformat()[:7]: [row]})
    return row


def set_difference(client: BrokerClient, settings: dict, session: date, out: Path,
                   ran_at: str) -> dict[str, Any]:
    """B5 for the session. A run that could not read the venue is recorded too,
    and so is one that had to compare nothing."""
    try:
        why = trading_now(datetime.fromisoformat(ran_at))
        if why:
            row = {"ran_at": ran_at, "session": session.isoformat(), "mode": settings["mode"],
                   "outcome": "not_run", "clean": None, "reason": why}
            append_rows(out, "set_difference", {session.isoformat()[:7]: [row]})
            return row
        row = {"ran_at": ran_at, "outcome": None} | b5.run(client, settings, session)
        row["outcome"] = "clean" if row["clean"] else "finding"
    except Exception as e:  # noqa: BLE001 - recorded and reported
        logger.exception("set difference failed")
        # The class only: a venue message could carry an identifier.
        row = {"ran_at": ran_at, "session": session.isoformat(), "mode": settings["mode"],
               "outcome": "unreadable", "clean": False, "error": type(e).__name__}
    append_rows(out, "set_difference", {session.isoformat()[:7]: [row]})
    return row


def email(settings: dict, session: date, lines: list[str]) -> bool:
    from src.alerts.email_alerts import send_email
    from src.alerts.events import render_event_html
    title = f"Nightly venue record: {session.isoformat()} not clean"
    body = "<br>".join(lines)
    now_et = datetime.now(EASTERN).strftime("%Y-%m-%d %H:%M ET")
    return send_email(f"[ALERT] {title}",
                      render_event_html("nightly_venue", "CRITICAL", title, body, None, now_et),
                      text_body=re.sub(r"<[^>]+>", "\n", body), alert_type="event",
                      trigger="nightly_venue", settings=settings)


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(stream=sys.stdout, level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s")
    force_utf8_console()
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--no-email", action="store_true", help="log the alert instead of sending it")
    ap.add_argument("--out", type=Path, default=OUT, help="output root (default data/venue_nightly)")
    args = ap.parse_args(argv)

    load_env()
    # The session's own mode, not the clock's: a late run for 2026-12-31 that
    # starts after the go-live slot still reads the paper account.
    now = datetime.now(timezone.utc)
    session = last_finished_session(now)
    set_run_instant(datetime.combine(session, time(15, 30), EASTERN))
    settings = load_settings()
    mode = settings["mode"]
    if mode not in b5.VENUE_MODES:
        logger.error("mode is %r; there is no venue account to read", mode)
        return 2
    out, stamp = args.out / mode, now.isoformat()
    code, lines = 0, []
    try:
        client = Reader(BrokerClient(mode))
    except Exception as e:  # noqa: BLE001 - set_difference and capture both record or report it
        logger.error("no venue client: %s", type(e).__name__)
        client = None

    diff = set_difference(client, settings, session, out, stamp)
    logger.info("set difference %s: %s", session, json.dumps(diff))
    if diff["outcome"] == "not_run":
        logger.warning("The set difference compared nothing: %s", diff["reason"])
    elif diff["outcome"] == "unreadable":
        code, lines = 2, [f"Set difference (B5): could not run ({diff['error']})."]
    elif not diff["clean"]:
        code = 1
        lines = ["Set difference (B5): " + "; ".join(f"{k}: {len(diff[k])}" for k in b5.FINDINGS if diff[k])]
    try:
        cap = capture(client, settings, session, out, stamp)
        logger.info("capture %s: %s", session, json.dumps(cap))
        if not cap["clean"]:
            code = max(code, 1)
            lines.append(f"Capture: {len(cap['revised'])} revised, "
                         f"{len(cap['recorded_but_gone_at_venue'])} gone at the venue, "
                         f"{len(cap['fills_without_a_book_tag'])} fills without a book tag.")
        if cap["fee_posting_absent"]:
            logger.warning("%s traded and has no fee posting yet; the next run picks it up", session)
    except Exception as e:  # noqa: BLE001 - reported, exit 2
        logger.exception("capture failed; no activity written")
        code = 2
        lines.append(f"Capture: could not run ({type(e).__name__}); nothing captured.")

    if code:
        lines.append("Rows: data/venue_nightly/. A venue order with no record: "
                     "docs/ops/withhold_repair_runbook.md.")
        logger.error("NOT CLEAN: %s", " | ".join(lines))
        if not args.no_email and not email(settings, session, lines):
            logger.error("the alert email was not delivered")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
