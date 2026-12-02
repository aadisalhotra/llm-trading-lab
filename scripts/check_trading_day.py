"""Holiday short-circuit gate for the chain/pages CI jobs.

Prints exactly "true" (today is an NYSE session) or "false" (holiday /
non-trading day) to stdout — the single value the workflow's gate job captures
into $GITHUB_OUTPUT. On a non-trading day the chain job's ~30-minute
sleep-and-dispatch loop and the pages deploy are pure churn (the pipeline
no-ops every tick), so the workflow skips them; the run job itself still fires
from the backup crons and stays the authority on market state.

Decision source: src.nyse_calendar (2026-11-27; was src.data.market_data,
whose yfinance import failed in this job, so the gate failed open every day:
hub H-OPS-41) — the SAME
pandas_market_calendars NYSE calendar the pipeline's own is_market_open_now()
gate uses, evaluated on the America/New_York date.

FAIL-OPEN: any failure (missing dependency, calendar error) prints "true" —
wrongly stopping the chain on a real trading day degrades the primary trigger
to the backup crons, which is the harmful direction; a wasted holiday tick is
benign. Diagnostics go to stderr via logging, never stdout (stdout is the
value contract).

With --close it prints the day's NYSE close instead, as ET wall-clock "HH:MM"
(e.g. "13:00" on the 2026-11-27 early close), read from the same calendar via
src.nyse_calendar.session. The chain job schedules its last intraday
slot and the EOD dispatch from it. FAIL-OPEN to "16:00", a full session, which
was the chain's behaviour before this flag existed; the pipeline's own
is_market_open_now() stays the authority on whether a tick trades.

CALENDAR UNAVAILABLE (hub H-OPS-43, H-OPS-57). Failing open is not silent any
more: on any failure either mode also writes `calendar=unavailable` and a
one-line `calendar_detail` to $GITHUB_OUTPUT. The workflow's
`calendar-alert` job reads that after the tick's own commit and sends the one
CRITICAL "Market calendar unavailable" for the ET day, under the dedup key the
pipeline uses (src.nyse_calendar.calendar_dedup_key). The gate itself sends
nothing, so its fail-open path stays dependency-free.

Run:  python scripts/check_trading_day.py [--date YYYY-MM-DD]
      python scripts/check_trading_day.py --close [--date YYYY-MM-DD]
"""
from __future__ import annotations

import logging
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

logging.basicConfig(stream=sys.stderr, level=logging.INFO,
                    format="%(levelname)s %(message)s")
logger = logging.getLogger("llmlab.trading_day_gate")


def _reference() -> datetime:
    """Now in ET, or the ET date given by --date YYYY-MM-DD (tests, replays)."""
    from zoneinfo import ZoneInfo
    et = ZoneInfo("America/New_York")
    args = sys.argv[1:]
    if "--date" in args:
        d = datetime.strptime(args[args.index("--date") + 1], "%Y-%m-%d")
        return d.replace(hour=12, tzinfo=et)
    return datetime.now(et)


def _report_unavailable(exc: BaseException) -> None:
    """Hand the failure to the workflow (the calendar-alert job). Never raises:
    the value contract on stdout must survive whatever happens here."""
    path = os.environ.get("GITHUB_OUTPUT")
    if not path:
        return
    detail = f"{type(exc).__name__}: {exc}".replace("\n", " ").replace("\r", " ")[:300]
    try:
        with open(path, "a", encoding="utf-8") as fh:
            fh.write("calendar=unavailable\n")
            fh.write(f"calendar_detail={detail}\n")
    except OSError:
        logger.exception("Could not write the calendar-unavailable output")


def close_main() -> int:
    try:
        from src.nyse_calendar import session
        et_now = _reference()
        bounds = session(et_now)
        close = bounds[1].strftime("%H:%M") if bounds else "16:00"
        logger.info("ET date %s -> NYSE close: %s%s", et_now.date(), close,
                    "" if bounds else " (no session; default)")
        print(close)
    except Exception as exc:
        logger.exception("Session-close lookup failed — failing OPEN (16:00)")
        _report_unavailable(exc)
        print("16:00")
    return 0


def main() -> int:
    if "--close" in sys.argv[1:]:
        return close_main()
    try:
        from src.nyse_calendar import is_session_day
        et_now = _reference()
        open_today = bool(is_session_day(et_now))
        logger.info("ET date %s -> NYSE session: %s", et_now.date(), open_today)
        print("true" if open_today else "false")
    except Exception as exc:
        logger.exception("Trading-day gate failed — failing OPEN (true)")
        _report_unavailable(exc)
        print("true")
    return 0


if __name__ == "__main__":
    sys.exit(main())
