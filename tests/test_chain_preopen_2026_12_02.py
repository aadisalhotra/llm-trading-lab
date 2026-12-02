"""The chain never dispatches a slot before the open, never chains after
close + 65 min, and the watcher never pages a pre-open slot (hub H-OPS-63).

2026-12-02: GitHub ran the 2026-12-01 08:00 ET watchdog cron at 06:37 ET, ~22 h
late. decide() never looked at the open, so the chain dispatched 07:00, 07:30
and 08:00; the pipeline did nothing and the slot watcher paged each. The
watchdog's on-time 08:00 ET run did the same for 08:30 and 09:00 every day.
"""
from __future__ import annotations

import contextlib
import io
from datetime import datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from scripts import chain_schedule as cs
from scripts import check_slot_cycle as watcher

ET = ZoneInfo("America/New_York")
ROOT = Path(__file__).resolve().parents[1]

FULL_DAY = "2026-12-02"    # Wednesday, EST, 16:00 close
EARLY_DAY = "2026-12-24"   # Thursday, Christmas Eve, 13:00 close


def utc(day: str, hhmm: str, ss: int = 0) -> datetime:
    h, m = (int(x) for x in hhmm.split(":"))
    return datetime.strptime(day, "%Y-%m-%d").replace(hour=h, minute=m, second=ss,
                                                       tzinfo=ET).astimezone(timezone.utc)


def secs(h: int, m: int, s: int = 0) -> int:
    return h * 3600 + m * 60 + s


# --------------------------------------------- the five runs the hub named
@pytest.mark.parametrize("day, close, expected", [
    (FULL_DAY, "16:00", {
        "06:37": ("intraday", secs(2, 53, 30)),   # waits for 09:30:30
        "08:00": ("intraday", secs(1, 30, 30)),   # the on-time watchdog: 09:30, not 08:30
        "09:31": ("intraday", secs(0, 29, 30)),   # -> 10:00:30, unchanged
        "15:31": ("eod", secs(1, 34)),            # -> EOD at 17:05, unchanged
        "20:00": ("stop", 0),                     # late: after 17:05, nothing
    }),
    (EARLY_DAY, "13:00", {
        "06:37": ("intraday", secs(2, 53, 30)),
        "08:00": ("intraday", secs(1, 30, 30)),
        "09:31": ("intraday", secs(0, 29, 30)),
        "15:31": ("stop", 0),                     # after 14:05 = close + 65 min
        "20:00": ("stop", 0),
    }),
])
def test_named_runs(day, close, expected):
    for hhmm, want in expected.items():
        assert cs.decide(utc(day, hhmm), cs.parse_close(close)) == want, (day, hhmm)


@pytest.mark.parametrize("day, close", [(FULL_DAY, "16:00"), (EARLY_DAY, "13:00")])
@pytest.mark.parametrize("hhmm", ["06:37", "08:00"])
def test_a_pre_open_run_dispatches_the_0930_slot_and_nothing_earlier(day, close, hhmm):
    action, wait = cs.decide(utc(day, hhmm), cs.parse_close(close))
    assert action == "intraday"
    landed = utc(day, hhmm) + timedelta(seconds=wait)
    assert landed.astimezone(ET).strftime("%H:%M:%S") == "09:30:30"
    assert cs.still_open(landed, cs.parse_close(close)) is True
    assert cs.current_slot(landed) == utc(day, "09:30").strftime("%Y-%m-%dT%H:%M:00Z")


def test_no_slot_before_the_open_survives_the_post_sleep_check():
    for hhmm in ("07:00", "07:30", "08:00", "08:30", "09:00"):
        assert cs.still_open(utc(FULL_DAY, hhmm, 30), time(16, 0)) is False, hhmm
    assert cs.still_open(utc(FULL_DAY, "09:30", 30), time(16, 0)) is True


@pytest.mark.parametrize("day, close, n, last", [(FULL_DAY, "16:00", 13, "15:30"),
                                                 (EARLY_DAY, "13:00", 7, "12:30")])
def test_a_chain_started_at_0637_runs_exactly_the_session_slots(day, close, n, last):
    t, ran = utc(day, "06:37"), []
    while True:
        done = t + timedelta(minutes=5)
        action, wait = cs.decide(done, cs.parse_close(close))
        if action != "intraday":
            break
        t = done + timedelta(seconds=wait)
        assert cs.still_open(t, cs.parse_close(close))
        ran.append(t.astimezone(ET).strftime("%H:%M"))
    assert ran[0] == "09:30" and ran[-1] == last and len(ran) == n, ran
    assert action == "eod"


def test_late_boundary_is_close_plus_65_minutes():
    c = time(16, 0)
    assert cs.decide(utc(FULL_DAY, "17:04"), c) == ("eod", 60)
    assert cs.decide(utc(FULL_DAY, "17:05"), c) == ("stop", 0)
    assert cs.decide(utc(EARLY_DAY, "14:04"), time(13, 0)) == ("eod", 60)
    assert cs.decide(utc(EARLY_DAY, "14:05"), time(13, 0)) == ("stop", 0)


def test_a_pre_open_wait_past_the_job_limit_stops_instead():
    c = time(16, 0)
    assert cs.decide(utc(FULL_DAY, "04:31"), c) == ("intraday", secs(4, 59, 30))
    assert cs.decide(utc(FULL_DAY, "04:30"), c) == ("stop", 0)    # 5 h 0 min 30 s away
    assert cs.decide(utc(FULL_DAY, "01:00"), c) == ("stop", 0)
    assert cs.PREOPEN_MAX_WAIT < timedelta(hours=6)              # GitHub's job limit


def test_the_weekend_still_stops():
    assert cs.decide(utc("2026-12-05", "08:00"), time(16, 0)) == ("stop", 0)


def test_edt_pre_open_is_in_et_not_utc():
    # 13:00 UTC is 09:00 EDT: still before the open, waits for 09:30.
    assert cs.decide(utc("2026-10-23", "09:00"), time(16, 0)) == ("intraday", secs(0, 30, 30))


def test_cli_prints_one_line_on_stdout():
    buf, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
        cs.main(["--close-et", "16:00", "--now", utc(FULL_DAY, "06:37").isoformat()])
    assert buf.getvalue().split() == ["intraday", str(secs(2, 53, 30))]
    assert "pre-open" in err.getvalue()
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
        cs.main(["--close-et", "16:00", "--now", utc(FULL_DAY, "20:00").isoformat()])
    assert buf.getvalue().split() == ["stop", "0"]


# --------------------------------------------------------- the watcher
def test_watcher_on_a_0730_slot_exits_0_without_reading_or_paging(monkeypatch, tmp_path):
    summary_file = tmp_path / "summary.md"
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(summary_file))

    def boom(*a, **k):
        raise AssertionError("a pre-open slot must not load settings, read origin or send")
    monkeypatch.setattr(watcher, "load_env", boom)
    monkeypatch.setattr(watcher, "load_settings", boom)
    monkeypatch.setattr(watcher, "git_reader", boom)
    monkeypatch.setattr(watcher, "email_sender", boom)
    slot = utc(FULL_DAY, "07:30").strftime("%Y-%m-%dT%H:%M:00Z")       # 12:30Z
    assert watcher.main(["--slot", slot, "--close-et", "16:00"]) == 0
    assert watcher.main(["--slot", slot]) == 0                        # no close given
    text = summary_file.read_text(encoding="utf-8")
    assert "OUTSIDE SESSION, no page" in text and "07:30" in text


def test_watcher_pre_open_rule_is_only_before_0930():
    assert watcher.before_open(utc(FULL_DAY, "09:00"))
    assert watcher.before_open(utc("2026-10-23", "09:00"))            # EDT, 13:00Z
    assert not watcher.before_open(utc(FULL_DAY, "09:30"))
    assert not watcher.before_open(utc(FULL_DAY, "15:30"))


# --------------------------------------------------------- the workflow
def test_workflow_never_dispatches_eod_blindly_after_the_sleep():
    yml = (ROOT / ".github" / "workflows" / "intraday.yml").read_text(encoding="utf-8")
    post = yml.split("Re-check after the sleep", 1)[1].split("dispatch_intraday\n", 1)[0]
    assert 'case "$ACTION2" in' in post
    assert "eod)\n                dispatch_eod_after \"$WAIT2\"" in post.replace("\r\n", "\n")
    assert "EOD_WAIT" not in yml
    assert "Chain stops here: nothing dispatched" in yml
