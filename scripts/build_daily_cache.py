"""Build the next NYSE session's daily-bar cache before that session opens.

Ruling: h_res_145_evening_cache_ruling_2026-12-23.md section 1; hub H-OPS-223/224,
moved from the evening to the morning by H-OPS-236.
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
exits 1 (or see TOO EARLY). If no valid cache is on main at the 08:04 ET check, a
person builds it, on main by 09:00 ET:
    python scripts/build_daily_cache.py --allow-new-fill
which fills it if the vendor still lacks it. That flag is refused in GitHub.

THE SIP CHECK. Every run that has a full set of bars, one that finds the cache
already there included, reads SIP's closes for the cache's last session with the
paper key and compares all symbols. Over 0.1% on any: no cache, an alert, exit 1.
This is also the daily proof that the key the fill depends on can read SIP.

A SECOND RUN IS HARMLESS. A valid cache for the session is never rewritten.

THE WINDOW. The target is the next session whose open is ahead. From 15 minutes
before an open until 20:30 ET that day there is nothing to do: the day's first
tick owns its cache, and the next session needs the day's final bar. A late
scheduled run landing there exits 0 and touches nothing.

Exit 0: the cache is there and checked, nothing to do, or too early. Exit 1: no cache, or
the check failed. Any non-zero exit sends one CRITICAL email.

Usage: python scripts/build_daily_cache.py [--allow-new-fill] [--no-email]
"""
from __future__ import annotations

import argparse
import hashlib
import logging
import os
import re
import sys
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src import nyse_calendar  # noqa: E402
from src.config_loader import (  # noqa: E402
    force_utf8_console, load_env, load_settings, universe_symbols)
from src.data import daily_backfill, prompt_frame  # noqa: E402

logger = logging.getLogger("llmlab.build_daily_cache")
EASTERN = ZoneInfo("America/New_York")
# The day's bar is final and SIP's 15-minute delay has passed the 20:00 end of
# extended trading.
DAY_DONE = time(20, 30)
BEFORE_OPEN = timedelta(minutes=15)
# Until then on the session's day, the vendor may still be completing its newest bar.
ALERT_FROM = time(6, 0)


class CheckFailed(Exception):
    """The cache's last session disagrees with SIP, or SIP could not be read."""


def target_session(now: datetime) -> date | None:
    """The session to build for, or None while the current day is under way."""
    et = now.astimezone(EASTERN)
    day = et.date()
    bounds = nyse_calendar.checked_session(day)
    if bounds is not None:
        opens = datetime.combine(day, bounds[0], tzinfo=EASTERN)
        if et < opens - BEFORE_OPEN:
            return day
        if et.time() < DAY_DONE:
            return None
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


def email(settings: dict, session: date, reason: str) -> bool:
    from src.alerts.email_alerts import send_email
    from src.alerts.events import render_event_html
    title = f"Daily cache for {session.isoformat()} needs a person"
    body = (f"{reason}<br>The other morning runs (06:15, 07:00 and GitHub's 12:15 UTC) may still "
            "build it. If no valid cache is on main at the 08:04 ET check, build it by hand, on "
            "main by 09:00 ET: python scripts/build_daily_cache.py --allow-new-fill (it fills a "
            "session from SIP only if the vendor still lacks it)")
    now_et = datetime.now(EASTERN).strftime("%Y-%m-%d %H:%M ET")
    return send_email(f"[ALERT] {title}",
                      render_event_html("daily_cache", "CRITICAL", title, body, None, now_et),
                      text_body=re.sub(r"<[^>]+>", "\n", body), alert_type="event",
                      trigger="daily_cache", settings=settings)


def build(session: date, symbols: list[str], allow_new_fill: bool, cache_dir: Path | None = None,
          fetch=None, sip_fetch=None) -> str:
    """Build or confirm the cache. Returns CACHE_FETCHED or CACHE_HIT; raises when
    there is no cache or the SIP check fails."""
    last = prompt_frame.expected_sessions(session)[-1]
    checked = []

    def accept(bars: dict) -> None:
        check_against_sip(bars, symbols, last, sip_fetch)
        checked.append(True)
    bars, state = prompt_frame.daily_bars_for_session(
        symbols, session, cache_dir, fetch, sip_fetch, allow_new_fills=allow_new_fill, accept=accept)
    if not checked:                                   # the cache was already there
        accept(bars)
    return state


def main(argv: list[str] | None = None, now: datetime | None = None) -> int:
    logging.basicConfig(stream=sys.stdout, level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s")
    force_utf8_console()
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--allow-new-fill", action="store_true",
                    help="by hand only: also fill a session missing for the first time")
    ap.add_argument("--no-email", action="store_true", help="log the alert instead of sending it")
    args = ap.parse_args(argv)
    if args.allow_new_fill and os.getenv("GITHUB_ACTIONS"):
        ap.error("--allow-new-fill is for a person, not a scheduled run (H-RES-145 section 1)")

    load_env()
    settings = load_settings()
    now = now or datetime.now(timezone.utc)
    session = target_session(now)
    if session is None:
        logger.info("A session is under way or its last bar is not final: nothing to build")
        return 0
    symbols = [*universe_symbols(), settings["benchmark_ticker"]]     # as the tick asks
    try:
        state = build(session, symbols, args.allow_new_fill)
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
