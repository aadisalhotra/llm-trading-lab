"""The scheduled cache build (H-RES-145 section 1, H-RES-149; H-OPS-223/224, 236, 238)."""
from __future__ import annotations

from datetime import date, datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd
import pytest

from scripts import build_daily_cache as job
from src.data import daily_backfill as bf
from src.data import prompt_frame as pf
from tests.test_daily_backfill import (
    GAP, NEXT, NEXT_SESSIONS, SESSION, SYMS, Calls, _all, _bar, _next_vendor, _sip, _vendor,
    _wrong)

ET = ZoneInfo("America/New_York")
ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(autouse=True)
def paper_key(monkeypatch):
    monkeypatch.setenv("ALPACA_API_KEY", "k")
    monkeypatch.setenv("ALPACA_SECRET_KEY", "s")


@pytest.mark.parametrize("now,expected", [
    (datetime(2026, 12, 29, 3, 15), date(2026, 12, 29)),     # GitHub's backup
    (datetime(2026, 12, 29, 6, 15), date(2026, 12, 29)),     # the main starts
    (datetime(2026, 12, 29, 7, 0), date(2026, 12, 29)),
    (datetime(2026, 12, 29, 7, 15), date(2026, 12, 29)),
    (datetime(2026, 12, 29, 8, 4), date(2026, 12, 29)),      # the check
    (datetime(2026, 12, 29, 8, 59, 59), date(2026, 12, 29)),
    (datetime(2026, 12, 29, 9, 0), None),                    # nothing is written from here
    (datetime(2026, 12, 29, 12, 0), None),
    (datetime(2026, 12, 29, 20, 45), None),
    (datetime(2026, 12, 29, 23, 59, 59), None),
    (datetime(2026, 12, 25, 6, 15), date(2026, 12, 28)),     # Christmas: no session that day
    (datetime(2026, 12, 27, 15, 0), date(2026, 12, 28)),     # Sunday, by hand
    (datetime(2027, 1, 1, 12, 0), date(2027, 1, 4)),
])
def test_the_target_session(now, expected):
    assert job.target_session(now.replace(tzinfo=ET)) == expected


# The clocks change on 2027-03-14 and 2027-11-07. UTC hour of 09:00 ET: 14 in winter, 13 in summer.
@pytest.mark.parametrize("day,nine_utc", [
    (date(2027, 3, 12), 14), (date(2027, 3, 15), 13), (date(2027, 7, 6), 13),
    (date(2027, 11, 5), 13), (date(2027, 11, 8), 14)])
def test_the_limits_are_eastern_all_year(monkeypatch, tmp_path, day, nine_utc):
    def utc(h, m=0, s=0):
        return datetime(day.year, day.month, day.day, h, m, s, tzinfo=timezone.utc)
    assert job.may_write(utc(nine_utc - 1, 59, 59)) and not job.may_write(utc(nine_utc))
    assert job.target_session(utc(nine_utc - 1, 59, 59)) == day and job.target_session(utc(nine_utc)) is None
    assert job.target_session(utc(8, 15)) == job.target_session(utc(12, 15)) == day      # GitHub's backups
    assert not job.may_write(utc(12, 15).replace(hour=nine_utc + 7))                     # the afternoon
    # The 06:00 line for alerts moves with it.
    lacks = bf.NewlyMissing("x", pf.expected_sessions(day)[-1:])
    assert job.too_early(lacks, day, utc(nine_utc - 4, 59, 59)) and not job.too_early(lacks, day, utc(nine_utc - 3))


def test_it_builds_what_the_first_tick_then_reads(tmp_path):
    assert job.build(SESSION, SYMS, False, tmp_path, Calls(_vendor()), Calls(_sip)) == pf.CACHE_FETCHED
    never = Calls(AssertionError("fetched"))
    assert pf.daily_bars_for_session(SYMS, SESSION, tmp_path, never, never)[1] == pf.CACHE_HIT


def test_a_newly_missing_session_is_not_filled(tmp_path):
    sip = Calls(_sip)
    with pytest.raises(bf.NewlyMissing, match=GAP):
        job.build(SESSION, SYMS, False, tmp_path, Calls(_vendor(_all(GAP))), sip)
    assert sip.n == 0 and not list(tmp_path.iterdir())


def test_by_hand_it_may_be_filled(tmp_path):
    job.build(SESSION, SYMS, True, tmp_path, Calls(_vendor(_all(GAP))), Calls(_sip))
    assert [f["session"] for f in pf.cached_fills(tmp_path / "2026-12-24.json")] == [GAP]


def test_a_session_filled_before_is_carried(tmp_path):
    job.build(SESSION, SYMS, True, tmp_path, Calls(_vendor(_all(GAP))), Calls(_sip))
    job.build(NEXT, SYMS, False, tmp_path, Calls(_next_vendor(gap_row=_wrong)), Calls(_sip))
    bars = pf.read_cache(tmp_path / "2026-12-28.json", NEXT)[1]
    assert bars["AAPL"].loc[pd.Timestamp(GAP)].tolist() == _sip(["AAPL"], [GAP])["AAPL"][GAP]


def test_a_carried_session_does_not_open_the_door_to_a_new_one(tmp_path):
    job.build(SESSION, SYMS, True, tmp_path, Calls(_vendor(_all(GAP))), Calls(_sip))
    with pytest.raises(bf.NewlyMissing, match="2026-12-23"):
        job.build(NEXT, SYMS, False, tmp_path, Calls(_next_vendor(drop=("2026-12-23",))), Calls(_sip))
    assert not (tmp_path / "2026-12-28.json").exists()


def test_after_a_cache_with_no_fill_no_session_is_special(tmp_path):
    """Main on 2026-12-24: the vendor had recovered, so that day's cache names no
    fill and 2026-12-22 is an ordinary vendor session from then on."""
    job.build(SESSION, SYMS, False, tmp_path, Calls(_vendor()), Calls(_sip))
    assert pf.earlier_fills(NEXT, NEXT_SESSIONS, tmp_path) == bf.NO_FILLS
    sip = Calls(_sip)
    job.build(NEXT, SYMS, False, tmp_path, Calls(_next_vendor(gap_row=lambda s: _bar(s, GAP))), sip)
    path = tmp_path / "2026-12-28.json"
    assert pf.cached_fills(path) == [] and sip.n == 1                # the last-close check only
    bars = pf.read_cache(path, NEXT)[1]
    for s in SYMS:
        assert bars[s].loc[pd.Timestamp(GAP)].tolist() == _bar(s, GAP) != _sip([s], [GAP])[s][GAP]


def test_a_session_the_vendor_loses_again_is_a_new_gap(tmp_path):
    job.build(SESSION, SYMS, False, tmp_path, Calls(_vendor()), Calls(_sip))
    with pytest.raises(bf.NewlyMissing, match=GAP):
        job.build(NEXT, SYMS, False, tmp_path, Calls(_next_vendor()), Calls(_sip))
    assert not (tmp_path / "2026-12-28.json").exists()


def _off(symbols, sessions):
    got = _sip(symbols, sessions)
    got["SPY"][sessions[-1]][3] *= 1.0011
    return got


@pytest.mark.parametrize("sip", [_off, bf.BackfillError("HTTP 403"), lambda s, d: {}],
                         ids=["0.11% off", "key refused", "no bars"])
def test_no_cache_when_the_sip_check_fails(tmp_path, sip):
    with pytest.raises(job.CheckFailed):
        job.build(SESSION, SYMS, False, tmp_path, Calls(_vendor()), Calls(sip))
    assert not list(tmp_path.iterdir())


def test_a_duplicate_run_changes_nothing_and_still_proves_the_key(tmp_path):
    fetch, sip = Calls(_vendor()), Calls(_sip)
    job.build(SESSION, SYMS, False, tmp_path, fetch, sip)
    before = (tmp_path / "2026-12-24.json").read_bytes()
    assert job.build(SESSION, SYMS, False, tmp_path, fetch, sip) == pf.CACHE_HIT
    assert (tmp_path / "2026-12-24.json").read_bytes() == before
    assert (fetch.n, sip.n) == (1, 2) and len(list(tmp_path.iterdir())) == 1
    with pytest.raises(job.CheckFailed):                            # reported, never rewritten
        job.build(SESSION, SYMS, False, tmp_path, fetch, Calls(_off))
    assert (tmp_path / "2026-12-24.json").read_bytes() == before


def _main(monkeypatch, tmp_path, session, vendor, sip, args=(),
          now=datetime(2026, 12, 24, 7, 0)):
    mails: list = []
    monkeypatch.setattr(job, "load_env", lambda: None)
    monkeypatch.setattr(job, "load_settings", lambda: {"benchmark_ticker": "SPY"})
    monkeypatch.setattr(job, "universe_symbols", lambda: SYMS[:-1])
    monkeypatch.setattr(job, "target_session", lambda now: session)
    monkeypatch.setattr(job, "email", lambda *a: mails.append(a) or True)
    monkeypatch.setattr(pf, "DAILY_CACHE_DIR", tmp_path)
    monkeypatch.setattr(pf, "fetch_daily_bars", vendor)
    monkeypatch.setattr(bf, "fetch_sip_daily", sip)
    return job.main(list(args), lambda: now.replace(tzinfo=ET)), mails


def test_exit_codes_and_one_alert(monkeypatch, tmp_path):
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    code, mails = _main(monkeypatch, tmp_path, SESSION, Calls(_vendor(_all(GAP))), Calls(_sip))
    assert code == 1 and len(mails) == 1 and "NewlyMissing" in mails[0][2]
    code, mails = _main(monkeypatch, tmp_path, SESSION, Calls(_vendor()), Calls(_sip))
    assert (code, mails) == (0, [])
    code, mails = _main(monkeypatch, tmp_path, None, Calls(AssertionError()), Calls(AssertionError()))
    assert (code, mails) == (0, [])


NEWEST = "2026-12-23"                                               # SESSION's last completed one


@pytest.mark.parametrize("drop", [_all(NEWEST), {("AAPL", NEWEST)}], ids=["all symbols", "one symbol"])
@pytest.mark.parametrize("session,now,code,alerts", [
    (SESSION, datetime(2026, 12, 24, 3, 15), 0, 0),
    (SESSION, datetime(2026, 12, 24, 5, 59, 59), 0, 0),
    (SESSION, datetime(2026, 12, 24, 6, 0), 1, 1),
    (SESSION, datetime(2026, 12, 24, 6, 15), 1, 1),
    (SESSION, datetime(2026, 12, 24, 8, 4), 1, 1),               # the check, tried once more
])
def test_an_incomplete_newest_session_alerts_from_six(monkeypatch, tmp_path, caplog, drop,
                                                      session, now, code, alerts):
    caplog.set_level("INFO")
    sip = Calls(_sip)
    got, mails = _main(monkeypatch, tmp_path, session, Calls(_vendor(drop)), sip, now=now)
    assert (got, len(mails), sip.n) == (code, alerts, 0)
    assert not list(tmp_path.iterdir()) and f"lacks {NEWEST}" in caplog.text     # never a cache, always logged
    assert ("no alert" in caplog.text) == (not alerts)


def test_the_six_oclock_line_is_the_sessions_own_day(monkeypatch, tmp_path):
    """Saturday 07:00 looks for Monday's cache: the vendor has until Monday 06:00."""
    vendor = _next_vendor(gap_row=lambda s: _bar(s, GAP), drop=("2026-12-24",))
    for now, want in ((datetime(2026, 12, 26, 7, 0), (0, 0)), (datetime(2026, 12, 28, 6, 15), (1, 1))):
        code, mails = _main(monkeypatch, tmp_path, NEXT, Calls(vendor), Calls(_sip), now=now)
        assert (code, len(mails)) == want


@pytest.mark.parametrize("vendor,sip", [
    (_vendor(_all(GAP)), _sip), (_vendor(_all(GAP, NEWEST)), _sip), (_vendor(), _off),
    (_vendor(), bf.BackfillError("HTTP 403")), (RuntimeError("down"), _sip)],
    ids=["an older session", "an older one too", "SIP disagrees", "key refused", "vendor down"])
def test_every_other_failure_alerts_before_six_too(monkeypatch, tmp_path, vendor, sip):
    code, mails = _main(monkeypatch, tmp_path, SESSION, Calls(vendor), Calls(sip),
                        now=datetime(2026, 12, 24, 3, 15))
    assert (code, len(mails)) == (1, 1) and not list(tmp_path.iterdir())


def test_the_check_at_0804_confirms_a_cache_that_is_there(monkeypatch, tmp_path):
    job.build(SESSION, SYMS, False, tmp_path, Calls(_vendor()), Calls(_sip))
    before = (tmp_path / "2026-12-24.json").read_bytes()
    code, mails = _main(monkeypatch, tmp_path, SESSION, Calls(AssertionError("fetched")), Calls(_sip),
                        now=datetime(2026, 12, 24, 8, 4))
    assert (code, mails, (tmp_path / "2026-12-24.json").read_bytes()) == (0, [], before)


@pytest.mark.parametrize("args", [(), ("--allow-new-fill",)], ids=["scheduled", "by hand"])
def test_nothing_is_written_from_nine(monkeypatch, tmp_path, args):
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    real = job.target_session
    vendor, sip = Calls(_vendor()), Calls(_sip)
    late = datetime(2026, 12, 24, 9, 0, tzinfo=ET)
    code, mails = _main(monkeypatch, tmp_path, real(late), vendor, sip, args, now=late)
    assert (code, mails, vendor.n, sip.n) == (0, [], 0, 0) and not list(tmp_path.iterdir())


def test_nine_passes_during_the_run(monkeypatch, tmp_path):
    mails: list = []
    _main(monkeypatch, tmp_path, None, Calls(AssertionError()), Calls(AssertionError()))   # the patches
    monkeypatch.setattr(job, "target_session", lambda now: SESSION)
    monkeypatch.setattr(job, "email", lambda *a: mails.append(a) or True)
    monkeypatch.setattr(pf, "fetch_daily_bars", Calls(_vendor()))
    monkeypatch.setattr(bf, "fetch_sip_daily", Calls(_sip))
    ticks = iter([datetime(2026, 12, 24, 8, 59, 50, tzinfo=ET), datetime(2026, 12, 24, 9, 0, tzinfo=ET)])
    assert job.main([], lambda: next(ticks)) == 1
    assert len(mails) == 1 and "TooLate" in mails[0][2] and not list(tmp_path.iterdir())


@pytest.mark.parametrize("now,code", [
    (datetime(2026, 12, 24, 8, 59, 59), 0), (datetime(2026, 12, 24, 9, 0), 1),
    (datetime(2026, 12, 24, 21, 0), 1), (datetime(2026, 12, 27, 15, 0), 0)])
def test_may_write_answers_the_workflow(now, code):
    assert job.main(["--may-write"], lambda: now.replace(tzinfo=ET)) == code


def test_the_alert_tells_the_workflow_it_went_out(monkeypatch, tmp_path):
    from src.alerts import email_alerts
    out = tmp_path / "out"
    out.write_text("")
    monkeypatch.setenv("GITHUB_OUTPUT", str(out))
    for sent, want in ((False, ""), (True, "alerted=true\n")):
        monkeypatch.setattr(email_alerts, "send_email", lambda *a, _s=sent, **k: _s)
        assert job.email({}, SESSION, "x") is sent and out.read_text() == want


def test_the_alert_names_the_manual_deadline(monkeypatch):
    from src.alerts import email_alerts
    sent = []
    monkeypatch.setattr(email_alerts, "send_email", lambda *a, **k: sent.append((a, k)) or True)
    assert job.email({}, SESSION, "NewlyMissing: x")
    text = sent[0][1]["text_body"]
    assert all(t in text for t in ("06:15, 07:00 and 08:04 ET", "before 09:00 ET", "--allow-new-fill",
                                    "Required on 2026-12-28 to 12-31"))


def test_a_new_fill_is_refused_in_github(monkeypatch, tmp_path):
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    with pytest.raises(SystemExit):
        _main(monkeypatch, tmp_path, SESSION, Calls(_vendor()), Calls(_sip), ["--allow-new-fill"])


def test_the_workflow_commits_only_new_cache_files_and_has_both_triggers():
    wf = (ROOT / ".github/workflows/daily_cache.yml").read_text(encoding="utf-8")
    adds = [line.strip() for line in wf.splitlines() if line.strip().startswith("git add")]
    assert adds == ["git add data/market/daily/"]
    assert "types: [cache-kick]" in wf
    crons = [line.strip() for line in wf.splitlines() if line.strip().startswith("- cron:")]
    assert crons == ['- cron: "15 8 * * 2-6"', '- cron: "15 12 * * 1-5"']
    # The clock is read again before the commit and before each push, and any failure alerts.
    may, commit = "build_daily_cache.py --may-write", wf.index("git commit -m")
    assert wf.index(may) < commit < wf.rindex(may) < wf.index("&& git push; then") and wf.count(may) == 2
    assert "if: failure() && steps.build.outputs.alerted != 'true'" in wf
    assert "group: daily-cache" in wf and "--diff-filter=a" in wf
    assert "ref: main" in wf and "--allow-new-fill" not in wf and "ALPACA_LIVE" not in wf
