"""Build the next NYSE session's daily-bar cache before that session opens.

Rulings: h_res_145_evening_cache_ruling_2026-12-23.md section 1, its timing replaced by
h_res_149_morning_cache_timing_2026-12-24.md; hub H-OPS-223/224, 236, 238.
Workflow: .github/workflows/daily_cache.yml. The first tick of a session builds
data/market/daily/<session>.json when none is there. This builds it that morning
from 06:15 ET, with the same function (src.data.prompt_frame.daily_bars_for_session),
so a failure shows hours before the open. Not the evening before: on the night of
2026-12-23 Yahoo's newest closes were not all there until 01:52 ET.

TOO EARLY. Before 06:00 ET on the session's own day, a run that finds only the
newest session incomplete writes no cache and logs it: no email, exit 0. A later
run tries again. From 06:00 ET that is a failure like any other. Every other
failure alerts at any hour.

WHAT IT MAY FILL. A session filled on an earlier day keeps its SIP bars. A session
missing for the first time is NOT filled: the run writes no cache, alerts, and
exits 1 (or see TOO EARLY). If the 08:04 ET run leaves no valid cache on main, a
person retries, on main before 09:00 ET:
    python scripts/build_daily_cache.py --allow-new-fill
which fills it if the vendor still lacks it. That flag is refused in GitHub. Required
on 2026-12-28 to 12-31; optional from 2027-01-04, when the first tick does the same.

THE SIP CHECK. Every run that has a full set of bars, one that finds the cache
already there included, reads SIP's closes for the cache's last session with the
paper key and compares all symbols. Over 0.1% on any: no cache, an alert, exit 1.
This is also the daily proof that the key the fill depends on can read SIP.

A SECOND RUN IS HARMLESS. A valid cache for the session is never rewritten.

THE WINDOW. Nothing is written from 09:00 ET on a session day, by schedule or by
hand: a cache committed after the first tick could change the day's frame between
ticks. A run that starts later exits 0 and touches nothing. The time is read again just
before the file is written, and the workflow reads it again (--may-write) before the
commit and before every push. On a day with no session the target is the next one.
All times are Eastern, all year.

Exit 0: the cache is there and checked, nothing to do, or too early. Exit 1: no cache, or
the check failed. Any non-zero exit of a build sends one CRITICAL email.

Usage: python scripts/build_daily_cache.py [--allow-new-fill] [--no-email]
       python scripts/build_daily_cache.py --may-write     exit 0 before the limit, else 1
"""
from __future__ import annotations

import argparse
import hashlib
import logging
import os
import sys
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Callable
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.daily_cache_alert import email  # noqa: E402
from src import nyse_calendar  # noqa: E402
from src.config_loader import (  # noqa: E402
    force_utf8_console, load_env, load_settings, universe_symbols)
from src.data import daily_backfill, prompt_frame  # noqa: E402

logger = logging.getLogger("llmlab.build_daily_cache")
EASTERN = ZoneInfo("America/New_York")
# H-RES-149 section 2 condition 1: nothing is written from here on a session day.
WRITE_UNTIL = time(9, 0)
# Until then on the session's day, the vendor may still be completing its newest bar.
ALERT_FROM = time(6, 0)


class CheckFailed(Exception):
    """The cache's last session disagrees with SIP, or SIP could not be read."""


class TooLate(Exception):
    """WRITE_UNTIL passed while the run was under way: nothing is written."""


def may_write(now: datetime) -> bool:
    """False from WRITE_UNTIL ET to midnight on a session day."""
    et = now.astimezone(EASTERN)
    return et.time() < WRITE_UNTIL or nyse_calendar.checked_session(et.date()) is None


def target_session(now: datetime) -> date | None:
    """The session to build for, or None when nothing may be written."""
    if not may_write(now):
        return None
    day = now.astimezone(EASTERN).date()
    if nyse_calendar.checked_session(day) is not None:
        return day
    for _ in range(10):
        day += timedelta(days=1)
        if nyse_calendar.is_session_day(day):
            return day
    raise RuntimeError("no NYSE session found in the next ten days")


def too_early(error: Exception, session: date, now: datetime) -> bool:
    """Only the newest session is incomplete, and it is not yet ALERT_FROM on the
    session's own day: not a failure, a later run tries again."""
    return (isinstance(error, daily_backfill.NewlyMissing)
            and error.sessions == prompt_frame.expected_sessions(session)[-1:]
            and now < datetime.combine(session, ALERT_FROM, tzinfo=EASTERN))


def check_against_sip(bars: dict, symbols: list[str], day: str, sip_fetch=None) -> None:
    """Every symbol's close for `day` within the vendor-check tolerance of SIP's."""
    try:
        sip = (sip_fetch or daily_backfill.fetch_sip_daily)(symbols, [day])
    except daily_backfill.BackfillError as e:
        raise CheckFailed(f"SIP could not be read: {e}") from e
    absent, apart, worst = [], [], 0.0
    for s in symbols:
        bar = sip.get(s, {}).get(day)
        if not bar:
            absent.append(s)
            continue
        ours = float(bars[s]["Close"].iloc[-1])
        gap = abs(bar[3] / ours - 1)
        worst = max(worst, gap)
        if not gap <= daily_backfill.VENDOR_CHECK_TOL:
            apart.append(f"{s} {ours:.4f} vs {bar[3]:.4f}")
    logger.info("SIP check %s: read %d of %d closes with %s; largest difference %.4f%%", day,
                len(symbols) - len(absent), len(symbols), daily_backfill.data_credentials()[2],
                100 * worst)
    if absent:
        raise CheckFailed(f"SIP lacks {day} for {len(absent)} symbol(s): " + ", ".join(absent[:10]))
    if apart:
        raise CheckFailed(f"{day} closes differ from SIP by more than 0.1%: " + ", ".join(apart))


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def build(session: date, symbols: list[str], allow_new_fill: bool, cache_dir: Path | None = None,
          fetch=None, sip_fetch=None, clock: Callable[[], datetime] | None = None) -> str:
    """Build or confirm the cache. Returns CACHE_FETCHED or CACHE_HIT; raises when
    there is no cache or the SIP check fails."""
    last = prompt_frame.expected_sessions(session)[-1]
    checked = []

    def accept(bars: dict) -> None:                   # called just before the file is written
        check_against_sip(bars, symbols, last, sip_fetch)
        if clock is not None and not may_write(clock()):
            raise TooLate(f"{WRITE_UNTIL:%H:%M} ET passed during the run; nothing was written")
        checked.append(True)
    bars, state = prompt_frame.daily_bars_for_session(
        symbols, session, cache_dir, fetch, sip_fetch, allow_new_fills=allow_new_fill, accept=accept)
    if not checked:                                   # the cache was already there
        check_against_sip(bars, symbols, last, sip_fetch)
    return state


def main(argv: list[str] | None = None, clock: Callable[[], datetime] = _utc_now) -> int:
    logging.basicConfig(stream=sys.stdout, level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s")
    force_utf8_console()
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--allow-new-fill", action="store_true",
                    help="by hand only: also fill a session missing for the first time")
    ap.add_argument("--no-email", action="store_true", help="log the alert instead of sending it")
    ap.add_argument("--may-write", action="store_true",
                    help="only say whether a cache may still be written: exit 0 or 1")
    args = ap.parse_args(argv)
    now = clock()
    if args.may_write:
        ok = may_write(now)
        logger.info("%s ET: a cache may %s be written", f"{now.astimezone(EASTERN):%Y-%m-%d %H:%M:%S}",
                    "still" if ok else "no longer")
        return 0 if ok else 1
    if args.allow_new_fill and os.getenv("GITHUB_ACTIONS"):
        ap.error("--allow-new-fill is for a person, not a scheduled run (H-RES-145 section 1)")

    load_env()
    settings = load_settings()
    session = target_session(now)
    if session is None:
        logger.info("It is 09:00 ET or later on a session day: nothing is written")
        return 0
    symbols = [*universe_symbols(), settings["benchmark_ticker"]]     # as the tick asks
    try:
        state = build(session, symbols, args.allow_new_fill, clock=clock)
    except Exception as e:  # noqa: BLE001 -- every failure is one alert and exit 1
        reason = f"{type(e).__name__}: {e}"[:500]
        there = prompt_frame.cache_path(session).exists()
        if too_early(e, session, now):
            logger.warning("Daily cache for %s: %s (file on disk: %s). Before %s ET on the session's "
                           "day, so no cache and no alert; a later run tries again", session, reason,
                           there, ALERT_FROM.strftime("%H:%M"))
            return 0
        logger.error("Daily cache for %s: %s (file on disk: %s)", session, reason, there)
        if not args.no_email and not email(settings, session, reason):
            logger.error("the alert email was not delivered")
        return 1
    path = prompt_frame.cache_path(session)
    fills = prompt_frame.cached_fills(path)
    logger.info("Daily cache for %s: %s, %d symbols, filled sessions %s, sha256 %s", session,
                "built" if state == prompt_frame.CACHE_FETCHED else "already there, unchanged",
                len(symbols), [f["session"] for f in fills] or "none",
                hashlib.sha256(path.read_bytes()).hexdigest())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
