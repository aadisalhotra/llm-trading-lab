"""Chain scheduling decision for intraday.yml's self-chain job — in ET, from the day's close.

After each intraday run the chain job asks this script what to do next:

    python scripts/chain_schedule.py --close-et 16:00
    -> prints "intraday <wait_s>" | "eod <wait_s>" | "stop 0"

and, after sleeping, re-checks that the slot it slept to still starts before
the close:

    python scripts/chain_schedule.py --close-et 16:00 --still-open
    -> prints "true" | "false"

Why this exists (2026-10-24). The chain decided in UTC: "hour >= 20 means the
market has closed". That is only true in EDT. In EST (from 2026-11-02, the
validation month's first day) 20:00 UTC is 15:00 ET, so the chain dispatched
EOD after the 14:30 ET slot, leaving 15:00 to a delayed backup cron and never
running 15:30. And the close itself was a 16:00 constant, wrong on early-close
days (13:00 ET on 2026-11-27). Both are a hardcoded value standing in for
something that varies.

The rule, in slots: the chain dispatches the next 30-minute slot only if that
slot STARTS before the day's close. After the last such slot it dispatches the
EOD run at close + 65 minutes (17:05 ET on a full day, the same 21:05 UTC as
before in EDT; 14:05 ET on an early close).

The open and late runs (hub H-OPS-63, 2026-12-02). GitHub ran the 2026-12-01
08:00 ET watchdog cron at 06:37 ET on 2026-12-02, ~22 h late, and decide() never
looked at the open: the chain dispatched 07:00, 07:30 and 08:00, the pipeline
rightly did nothing, and the slot watcher paged each. The watchdog's normal
08:00 ET (13:00 UTC, EST) run did the same for 08:30 and 09:00. Now:

  * a run before 09:30 ET waits for the 09:30 slot and dispatches that; no slot
    before the open is ever dispatched. If that wait would exceed
    PREOPEN_MAX_WAIT (a cron delayed into the small hours), it answers stop: a
    chain job sleeping past GitHub's 6-hour job limit would be killed and page
    CRITICAL, and the day's on-time watchdog starts the chain anyway;
  * a run at or after close + 65 min (the EOD run is due or done) answers stop
    and dispatches nothing, so a cron delayed into the evening cannot start a
    second EOD run.

The wake (hub H-OPS-67/68, 2026-12-03). The chain sleeps `int(wait)` seconds,
with the clock read just before the sleep starts, so it can wake up to about a
second early. still_open() took the slot as "now - 30 s"; on 2026-12-03 the
pre-open chain woke at 09:30:29 ET, that read as 09:29:59, before the open, and
the post-sleep branch dispatched nothing: the 09:30 and 10:00 slots never ran.
Now the slot being dispatched is the NEAREST half-hour, floor((now + 60 s) /
30 min), in still_open() and current_slot() alike, so the dispatch and the
watcher name the same slot; every wait is rounded up; and the post-sleep branch
fails red on any answer but "eod", so a chain that dispatches nothing in a
session pages.

Stdlib only (zoneinfo), like the rest of the chain job: no pip install runs
there. The close comes from the gate job (scripts/check_trading_day.py
--close), which has the NYSE calendar; an empty or malformed value falls back
to 16:00, a full session. The pipeline's own is_market_open_now() remains the
authority on whether a dispatched tick actually trades.

The barrier probe rides the same chain (2026-11-03):

    python scripts/chain_schedule.py --probe-slot
    -> prints "probe <wait_s>" | "none 0"

asked by intraday.yml's `probe-dispatch` job right after the `run` job of a
slot finishes. On a nominated slot (PROBE_SLOTS_ET, in ET so it holds in both
DST regimes) it answers "probe" with the seconds to wait until minute
PROBE_DISPATCH_FLOOR_MIN of the slot; the job then dispatches barrier_probe.yml.
The probe first ran on bare cron and GitHub delayed both of its 2026-11-03
firings by over five hours (16:23 and 17:17 ET for 10:38 and 12:08): the
backup-cron failure this chain exists to avoid. This answers only "is this a
probe slot, and how long to wait"; scripts/barrier_probe.py stays the authority
on the clock, its own window, production idleness and once-per-day.
"""
from __future__ import annotations

import argparse
import math
import sys
from datetime import datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
FULL_SESSION_CLOSE = time(16, 0)
MARKET_OPEN = time(9, 30)           # NYSE opens 09:30 ET on every session, early closes included
PREOPEN_MAX_WAIT = timedelta(hours=5)   # under GitHub's 6 h job limit, with margin
EOD_DELAY = timedelta(minutes=65)   # close + 65 min: 17:05 ET on a full day
SLOT = timedelta(minutes=30)
DISPATCH_BUFFER = timedelta(seconds=30)  # land after the wall-clock minute rolls
# A wake is matched to the nearest slot: floor((now + WAKE_TOLERANCE) / SLOT).
# The chain lands DISPATCH_BUFFER (30 s) into a slot, so a wake up to 60 s early
# or up to ~29 min late still names the intended slot (H-OPS-68).
WAKE_TOLERANCE = timedelta(seconds=60)

# Barrier-probe slots, ET slot starts. 10:30 and 12:00 are the slots the
# probe's original crons targeted in EST; both leave >= 54 min to a 13:00
# early close, so the probe's 30-min-to-close guard never decides alone.
PROBE_SLOTS_ET = (time(10, 30), time(12, 0))
# Dispatch no earlier than this minute of the slot. A probe run's setup
# (runner + pip install) took 1:54 and 9:07 on 2026-11-03; dispatching at
# minute 5 lands the probe's own start at minute ~7 or later, and the probe
# skips (and records it) if setup pushes it past its own window.
PROBE_DISPATCH_FLOOR_MIN = 5


def parse_close(value: str | None) -> time:
    """'HH:MM' -> time; anything empty or malformed -> 16:00 (fail-open, full session)."""
    try:
        hh, mm = (value or "").strip().split(":")
        return time(int(hh), int(mm))
    except (ValueError, TypeError):
        return FULL_SESSION_CLOSE


def _ceil_s(delta: timedelta) -> int:
    """Whole seconds, rounded UP: a sleep must never end before its target."""
    return math.ceil(delta.total_seconds())


def dispatch_slot(now: datetime) -> datetime:
    """The slot a dispatch at `now` is for: the nearest half-hour,
    floor((now + 60 s) / 30 min), in now's own timezone. ET and UTC differ by
    whole hours, so the boundary is the same instant in both."""
    t = now + WAKE_TOLERANCE
    return t.replace(minute=(t.minute // 30) * 30, second=0, microsecond=0)


def next_slot(now_et: datetime) -> datetime:
    """The next :00 / :30 boundary strictly after now, as the old bash computed it:
    a slot less than 60 s away is skipped (it is the one just run)."""
    base = now_et.replace(minute=(now_et.minute // 30) * 30, second=0, microsecond=0)
    slot = base + SLOT
    if slot + DISPATCH_BUFFER - now_et < timedelta(seconds=60):
        slot += SLOT
    return slot


def decide(now_utc: datetime, close: time) -> tuple[str, int]:
    """('intraday' | 'eod' | 'stop', seconds to wait before dispatching)."""
    action, wait, _why = decide_why(now_utc, close)
    return action, wait


def decide_why(now_utc: datetime, close: time) -> tuple[str, int, str]:
    """decide() with the reason, for the chain's log line."""
    now_et = now_utc.astimezone(ET)
    if now_et.weekday() >= 5:
        return "stop", 0, "weekend"
    close_dt = now_et.replace(hour=close.hour, minute=close.minute, second=0, microsecond=0)
    if now_et >= close_dt + EOD_DELAY:
        return "stop", 0, (f"late run: {now_et:%H:%M} ET is at or after close + 65 min "
                           f"({(close_dt + EOD_DELAY):%H:%M} ET); the EOD run is due or done")
    open_dt = now_et.replace(hour=MARKET_OPEN.hour, minute=MARKET_OPEN.minute, second=0,
                             microsecond=0)
    if now_et < open_dt:
        wait = open_dt + DISPATCH_BUFFER - now_et
        if wait > PREOPEN_MAX_WAIT:
            return "stop", 0, (f"pre-open run at {now_et:%H:%M} ET: the 09:30 slot is more "
                               f"than {PREOPEN_MAX_WAIT} away")
        return "intraday", _ceil_s(wait), "pre-open: waiting for the 09:30 slot"
    slot = next_slot(now_et)
    if slot < close_dt:
        return "intraday", _ceil_s(slot + DISPATCH_BUFFER - now_et), "next slot"
    wait = _ceil_s(close_dt + EOD_DELAY - now_et)
    return "eod", max(wait, 30), "no slot left before the close"


def still_open(now_utc: datetime, close: time) -> bool:
    """After the sleep: does the slot we are about to dispatch start inside the
    session, at or after the 09:30 open and before the close? The slot is the
    nearest half-hour (dispatch_slot), so a wake a second early or some seconds
    late still names the intended slot (H-OPS-68)."""
    slot_start = dispatch_slot(now_utc.astimezone(ET))
    return MARKET_OPEN <= slot_start.time() < close and slot_start.weekday() < 5


def probe_dispatch(now_utc: datetime) -> tuple[str, int]:
    """('probe', seconds to wait) on a nominated probe slot, else ('none', 0).

    The slot is the one now falls in -- the slot whose `run` job just finished.
    A late run still in a nominated slot dispatches anyway: the probe records a
    window SKIP, which is the honest outcome, rather than this script silently
    deciding the probe's window for it."""
    now_et = now_utc.astimezone(ET)
    if now_et.weekday() >= 5:
        return "none", 0
    slot = now_et.replace(minute=(now_et.minute // 30) * 30, second=0, microsecond=0)
    if slot.time() not in PROBE_SLOTS_ET:
        return "none", 0
    floor = slot + timedelta(minutes=PROBE_DISPATCH_FLOOR_MIN)
    return "probe", max(int((floor - now_et).total_seconds()), 0)


def current_slot(now_utc: datetime) -> str:
    """The slot just dispatched, as 'YYYY-MM-DDTHH:MM:00Z' (UTC), by the same
    rule as still_open() (dispatch_slot), so the watcher and the dispatch name
    the same slot (H-OPS-68).

    Asked by the chain right after it dispatches a slot, to tell the missed-cycle
    watcher (slot_watch.yml) which slot to verify. The dispatch lands 30 s into
    the slot (DISPATCH_BUFFER) and its run-created verify takes at most ~36 s
    more, so "the slot now is in" is the slot just dispatched. ET and UTC differ
    by whole hours, so the half-hour floor is the same instant in both."""
    return dispatch_slot(now_utc.astimezone(timezone.utc)).strftime("%Y-%m-%dT%H:%M:00Z")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--close-et", default="", help="the day's NYSE close, ET 'HH:MM' (default 16:00)")
    ap.add_argument("--still-open", action="store_true", help="post-sleep re-check")
    ap.add_argument("--probe-slot", action="store_true",
                    help="is the current slot a barrier-probe slot? 'probe <wait_s>' | 'none 0'")
    ap.add_argument("--current-slot", action="store_true",
                    help="the slot now falls in, UTC ISO (for the missed-cycle watcher)")
    ap.add_argument("--now", help="ISO timestamp override (tests only)")
    args = ap.parse_args(argv)
    now = datetime.fromisoformat(args.now) if args.now else datetime.now(timezone.utc)
    close = parse_close(args.close_et)
    if args.current_slot:
        print(current_slot(now))
    elif args.probe_slot:
        action, wait = probe_dispatch(now)
        print(f"{action} {wait}")
    elif args.still_open:
        print("true" if still_open(now, close) else "false")
    else:
        action, wait, why = decide_why(now, close)
        print(f"{action} {wait}")
        print(f"chain decision: {action} {wait}s ({why})", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
