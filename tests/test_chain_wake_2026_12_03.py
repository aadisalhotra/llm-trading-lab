"""The chain's post-sleep check tolerates an early or late wake (hub H-OPS-68).

2026-12-03: the pre-open chain (decide at 09:03:09.6 ET -> "intraday 1640")
slept int(wait) seconds and woke at 09:30:29.9 ET. still_open() read the slot as
now - 30 s = 09:29:59.9, before the open, so it said False; the re-decision was
("intraday", 1800) and the post-sleep branch dispatched nothing, silently. The
09:30 and 10:00 slots never ran.

Now the slot is the nearest half-hour, floor((now + 60 s) / 30 min), in
still_open() and current_slot() alike; waits round up; and the post-sleep branch
fails red on any answer but "eod".
"""
from __future__ import annotations

from datetime import datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from scripts import chain_schedule as cs

ET = ZoneInfo("America/New_York")
ROOT = Path(__file__).resolve().parents[1]
FULL_DAY, EARLY_DAY = "2026-12-03", "2026-12-24"     # Thursday 16:00; Christmas Eve 13:00
WAKES = [-1.0, -0.1, 0.5, 20.0]                       # seconds around slot + 30 s


def at(day: str, hh: int, mm: int, ss: float = 0.0) -> datetime:
    base = datetime.strptime(day, "%Y-%m-%d").replace(hour=hh, minute=mm, tzinfo=ET)
    return (base + timedelta(seconds=ss)).astimezone(timezone.utc)


def slots(close: time) -> list[tuple[int, int]]:
    out, m = [], 9 * 60 + 30
    while m < close.hour * 60 + close.minute:
        out.append((m // 60, m % 60))
        m += 30
    return out


def post_sleep(now: datetime, close: time) -> tuple[str, str | None]:
    """The chain step after its sleep, as intraday.yml runs it:
    still-open -> dispatch the intraday slot (named by --current-slot);
    else re-decide: eod -> dispatch EOD; anything else -> exit 1 (red)."""
    if cs.still_open(now, close):
        return "dispatch", cs.current_slot(now)
    action, _wait = cs.decide(now, close)
    if action == "eod":
        return "eod", None
    return "error", f"{action}"


def slot_id(day: str, hh: int, mm: int) -> str:
    return at(day, hh, mm).strftime("%Y-%m-%dT%H:%M:00Z")


# ------------------------------------------------ the 2026-12-03 case itself
def test_the_2026_12_03_wake_now_dispatches_0930():
    c = time(16, 0)
    assert cs.decide(at(FULL_DAY, 9, 3, 9.6), c) == ("intraday", 1641)   # rounded up
    wake = at(FULL_DAY, 9, 30, 29.9)
    assert cs.still_open(wake, c) is True
    assert post_sleep(wake, c) == ("dispatch", slot_id(FULL_DAY, 9, 30))


# ------------------------------------------- every slot, every wake offset
@pytest.mark.parametrize("day, close", [(FULL_DAY, time(16, 0)), (EARLY_DAY, time(13, 0))])
@pytest.mark.parametrize("offset", WAKES)
def test_every_slot_dispatches_the_intended_slot_for_each_wake(day, close, offset):
    for hh, mm in slots(close):
        wake = at(day, hh, mm, 30 + offset)
        assert post_sleep(wake, close) == ("dispatch", slot_id(day, hh, mm)), (day, hh, mm, offset)


@pytest.mark.parametrize("day, close, last", [(FULL_DAY, time(16, 0), (15, 30)),
                                              (EARLY_DAY, time(13, 0), (12, 30))])
@pytest.mark.parametrize("offset", WAKES)
def test_the_last_slot_dispatches_and_the_close_is_never_dispatched(day, close, last, offset):
    assert post_sleep(at(day, *last, 30 + offset), close) == ("dispatch", slot_id(day, *last))
    # A wake at the close slot itself never dispatches an intraday tick.
    kind, _ = post_sleep(at(day, close.hour, close.minute, 30 + offset), close)
    assert kind == "eod"


@pytest.mark.parametrize("day, close", [(FULL_DAY, time(16, 0)), (EARLY_DAY, time(13, 0))])
def test_a_chain_from_0903_with_sleeps_ending_early_runs_every_slot(day, close):
    """Walk the chain with every sleep ending 1 s early (worse than 2026-12-03)."""
    t, ran = at(day, 9, 3, 9.6), []
    while True:
        action, wait = cs.decide(t, close)
        if action != "intraday":
            assert action == "eod"
            break
        wake = t + timedelta(seconds=wait - 1)
        kind, slot = post_sleep(wake, close)
        assert kind == "dispatch", (wake, kind, slot)
        ran.append(slot)
        t = wake + timedelta(minutes=5)          # the next run finishes 5 min later
    assert ran == [slot_id(day, hh, mm) for hh, mm in slots(close)]


# ------------------------------------ never a silent exit 0 inside the session
@pytest.mark.parametrize("day, close", [(FULL_DAY, time(16, 0)), (EARLY_DAY, time(13, 0))])
def test_a_wake_inside_the_session_never_ends_without_a_dispatch(day, close):
    """Every second-resolution wake from the 09:30 slot up to the close: the
    post-sleep step dispatches (intraday or EOD) or fails red. It never exits
    quietly having dispatched nothing."""
    start, end = at(day, 9, 29, 0), at(day, close.hour, close.minute, 0)
    t, seen = start, set()
    while t < end:
        kind, _ = post_sleep(t, close)
        assert kind in ("dispatch", "eod", "error")
        seen.add(kind)
        t += timedelta(seconds=7)
    # From 09:29:00 on, the nearest slot is never before the open.
    assert "error" not in seen and "dispatch" in seen


def test_the_workflow_fails_red_on_any_answer_but_eod():
    yml = (ROOT / ".github" / "workflows" / "intraday.yml").read_text(encoding="utf-8")
    yml = yml.replace("\r\n", "\n")
    post = yml.split("Re-check after the sleep", 1)[1].split("dispatch_intraday\n", 1)[0]
    assert 'case "$ACTION2" in' in post
    eod, other = post.split("eod)", 1)[1].split("*)", 1)
    assert 'dispatch_eod_after "$WAIT2"' in eod and "exit 0" in eod
    assert "::error::" in other and "${ACTION2} ${WAIT2}" in other and "exit 1" in other
    assert "exit 0" not in other


def test_fail_stop_still_needs_only_run():
    yml = (ROOT / ".github" / "workflows" / "intraday.yml").read_text(encoding="utf-8")
    block = yml.replace("\r\n", "\n").split("\n  fail-stop:\n", 1)[1].split("\n  ", 1)[0]
    assert block.strip() == "needs: [run]"


def test_current_slot_and_still_open_name_the_same_slot():
    c = time(16, 0)
    for hh, mm in slots(c):
        for off in WAKES + [36.0, 120.0]:      # also after the run-created verify
            now = at(FULL_DAY, hh, mm, 30 + off)
            assert cs.current_slot(now) == slot_id(FULL_DAY, hh, mm)
            assert cs.still_open(now, c)


def test_waits_round_up():
    c = time(16, 0)
    action, wait = cs.decide(at(FULL_DAY, 10, 5, 0.4), c)
    assert (action, wait) == ("intraday", 25 * 60 + 30)        # 1529.6 s -> 1530
    action, wait = cs.decide(at(FULL_DAY, 15, 35, 0.4), c)
    assert (action, wait) == ("eod", 90 * 60)                  # 5399.6 s -> 5400
