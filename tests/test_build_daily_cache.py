"""The evening cache build (H-RES-145 section 1, H-OPS-223/224)."""
from __future__ import annotations

from datetime import date, datetime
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
    (datetime(2026, 12, 28, 20, 45), date(2026, 12, 29)),    # the evening run
    (datetime(2026, 12, 29, 3, 15), date(2026, 12, 29)),     # the backup, after midnight
    (datetime(2026, 12, 29, 7, 15), date(2026, 12, 29)),
    (datetime(2026, 12, 29, 9, 14), date(2026, 12, 29)),
    (datetime(2026, 12, 29, 9, 15), None),                   # the first tick owns it now
    (datetime(2026, 12, 29, 12, 0), None),
    (datetime(2026, 12, 29, 20, 29), None),
    (datetime(2026, 12, 24, 20, 45), date(2026, 12, 28)),    # over Christmas and a weekend
    (datetime(2026, 12, 27, 15, 0), date(2026, 12, 28)),     # Sunday, by hand
    (datetime(2026, 12, 31, 20, 45), date(2027, 1, 4)),
])
def test_the_target_session(now, expected):
    assert job.target_session(now.replace(tzinfo=ET)) == expected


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


def _main(monkeypatch, tmp_path, session, vendor, sip, args=()):
    mails: list = []
    monkeypatch.setattr(job, "load_env", lambda: None)
    monkeypatch.setattr(job, "load_settings", lambda: {"benchmark_ticker": "SPY"})
    monkeypatch.setattr(job, "universe_symbols", lambda: SYMS[:-1])
    monkeypatch.setattr(job, "target_session", lambda now: session)
    monkeypatch.setattr(job, "email", lambda *a: mails.append(a) or True)
    monkeypatch.setattr(pf, "DAILY_CACHE_DIR", tmp_path)
    monkeypatch.setattr(pf, "fetch_daily_bars", vendor)
    monkeypatch.setattr(bf, "fetch_sip_daily", sip)
    return job.main(list(args)), mails


def test_exit_codes_and_one_alert(monkeypatch, tmp_path):
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    code, mails = _main(monkeypatch, tmp_path, SESSION, Calls(_vendor(_all(GAP))), Calls(_sip))
    assert code == 1 and len(mails) == 1 and "NewlyMissing" in mails[0][2]
    code, mails = _main(monkeypatch, tmp_path, SESSION, Calls(_vendor()), Calls(_sip))
    assert (code, mails) == (0, [])
    code, mails = _main(monkeypatch, tmp_path, None, Calls(AssertionError()), Calls(AssertionError()))
    assert (code, mails) == (0, [])


def test_a_new_fill_is_refused_in_github(monkeypatch, tmp_path):
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    with pytest.raises(SystemExit):
        _main(monkeypatch, tmp_path, SESSION, Calls(_vendor()), Calls(_sip), ["--allow-new-fill"])


def test_the_workflow_commits_only_new_cache_files_and_has_both_triggers():
    wf = (ROOT / ".github/workflows/daily_cache.yml").read_text(encoding="utf-8")
    adds = [line.strip() for line in wf.splitlines() if line.strip().startswith("git add")]
    assert adds == ["git add data/market/daily/"]
    assert "types: [cache-kick]" in wf and 'cron: "45 1 * * 2-6"' in wf
    assert "group: daily-cache" in wf and "--diff-filter=a" in wf
    assert "ref: main" in wf and "--allow-new-fill" not in wf and "ALPACA_LIVE" not in wf
