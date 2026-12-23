"""Filling a completed session the daily-bar vendor lacks (H-RES-142 section 3, H-OPS-220/221)."""
from __future__ import annotations

import json
from datetime import date, datetime
from types import SimpleNamespace
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import pytest

from src.data import daily_backfill as bf
from src.data import prompt_frame as pf
from src.data.daily_backfill import fetch_sip_daily as REAL_FETCH_SIP_DAILY
from src.data.price_validity import ingest_market_data

ET = ZoneInfo("America/New_York")
SESSION = date(2026, 12, 24)
RUN = datetime(2026, 12, 24, 9, 33, tzinfo=ET)
SESSIONS = pf.expected_sessions(SESSION)
OLDER = pf.expected_sessions(SESSION, n=36)
GAP = "2026-12-22"
SYMS = ["AAPL", "BRK-B", "SPY"]
BASE = {"AAPL": 300.0, "BRK-B": 580.0, "SPY": 720.0}
COLS = list(pf.FIELDS)


def _bar(sym: str, day: str) -> list[float]:
    c = BASE[sym] + 0.25 * OLDER.index(day)
    return [c - 0.25, c + 0.75, c - 0.75, c, 1000.0 + OLDER.index(day)]


def _vendor(drop=(), days=None):
    """The vendor's answer; `drop` is {(symbol, day)} left out."""
    out = {}
    for s in SYMS:
        keep = [d for d in (days or OLDER) if (s, d) not in drop]
        out[s] = pd.DataFrame([_bar(s, d) for d in keep], columns=COLS,
                              index=pd.DatetimeIndex([pd.Timestamp(d) for d in keep], name="Date"))
    return out


def _sip(symbols, sessions):
    """SIP: the vendor's prices plus a cent on High, so its rows are recognisable."""
    return {s: {d: [v + (0.01 if i == 1 else 0) for i, v in enumerate(_bar(s, d))]
                for d in sessions} for s in symbols}


class Calls:
    def __init__(self, *answers):
        self.answers, self.n = list(answers), 0

    def __call__(self, symbols, arg):
        a = self.answers[min(self.n, len(self.answers) - 1)]
        self.n += 1
        self.asked = (list(symbols), arg)
        if isinstance(a, Exception):
            raise a
        return a(symbols, arg) if callable(a) else a


def _all(*days):
    return {(s, d) for s in SYMS for d in days}


def _ingested():
    idx = pd.date_range("2026-12-24 09:30", periods=1, freq="30min", tz=ET)
    return ingest_market_data({s: pd.DataFrame(
        {"Open": [BASE[s]], "High": [BASE[s] + 1], "Low": [BASE[s] - 1], "Close": [BASE[s]],
         "Volume": [10]}, index=idx) for s in SYMS})


def _build(tmp_path, fetch, sip, alerts=None):
    ing = _ingested()
    send = (lambda *a, **k: alerts.append((a, k))) if alerts is not None else None
    return ing, pf.build_prompt_frame(ing.market_data, ing.prices, RUN, send_alert=send,
                                      cache_dir=tmp_path, fetch=fetch, sip_fetch=sip)


# ------------------------------------------------------------------ the fill
def test_nothing_missing_never_asks_sip_and_leaves_the_cache_as_it_was(tmp_path):
    fetch, sip = Calls(_vendor()), Calls(_sip)
    _, frame = _build(tmp_path, fetch, sip)
    assert frame.prompt_frame == pf.FRAME_DAILY and frame.filled_sessions == []
    assert (fetch.n, sip.n) == (1, 0)
    assert "filled_sessions" not in json.loads((tmp_path / "2026-12-24.json").read_text())


@pytest.mark.parametrize("drop", [_all(GAP), {("AAPL", GAP)}], ids=["all symbols", "one symbol"])
def test_a_missing_session_comes_from_sip_for_every_symbol(tmp_path, drop):
    fetch, sip, alerts = Calls(_vendor(drop)), Calls(_sip), []
    _, frame = _build(tmp_path, fetch, sip, alerts)
    assert frame.prompt_frame == "daily" and frame.fallback_reason is None
    assert frame.filled_sessions == [{"session": GAP, "source": bf.SOURCE_SIP}]
    assert frame.row_fields()["prompt_frame_filled_sessions"] == frame.filled_sessions
    assert (fetch.n, sip.n) == (2, 1)                               # retried before the fill
    assert sip.asked[0] == SYMS
    for s in SYMS:
        df = frame.frames[s]
        got = [pd.Timestamp(i).date().isoformat() for i in df.index]
        assert got == [*SESSIONS, "2026-12-24"] and len(df) == 31
        for d, row in zip(SESSIONS, df[COLS].itertuples(index=False, name=None)):
            want = _sip([s], [d])[s][d] if d == GAP else _bar(s, d)
            assert list(row) == want, (s, d)
    assert [(a[0], k["kind"]) for a, k in alerts] == [("WARN", "daily_bar_fill")]


def test_a_later_tick_reads_the_fill_from_the_cache_and_still_names_it(tmp_path):
    fetch, sip, alerts = Calls(_vendor(_all(GAP))), Calls(_sip), []
    _, first = _build(tmp_path, fetch, sip, alerts)
    _, later = _build(tmp_path, fetch, sip, alerts)
    assert later.cache == pf.CACHE_HIT and later.filled_sessions == first.filled_sessions
    assert later.data_inputs_hash == first.data_inputs_hash
    assert (fetch.n, sip.n, len(alerts)) == (2, 1, 1)


def test_the_vendor_is_asked_again_first_and_its_bar_wins(tmp_path):
    fetch, sip = Calls(_vendor(_all(GAP)), _vendor()), Calls(_sip)
    _, frame = _build(tmp_path, fetch, sip)
    assert frame.prompt_frame == "daily" and frame.filled_sessions == [] and sip.n == 0


def test_a_failed_retry_keeps_the_first_answer(tmp_path):
    fetch, sip = Calls(_vendor(_all(GAP)), RuntimeError("down")), Calls(_sip)
    _, frame = _build(tmp_path, fetch, sip)
    assert frame.filled_sessions == [{"session": GAP, "source": bf.SOURCE_SIP}]


@pytest.mark.parametrize("col,value", [("Close", np.nan), ("Open", 0.0), ("Volume", -1.0), ("High", 1.0)])
def test_an_unusable_row_counts_as_missing(tmp_path, col, value):
    bars = _vendor()
    bars["AAPL"].loc[pd.Timestamp(GAP), col] = value
    _, frame = _build(tmp_path, Calls(bars), Calls(_sip))
    assert [f["session"] for f in frame.filled_sessions] == [GAP]


def test_three_sessions_fill_and_the_newest_can_be_one_of_them(tmp_path):
    days = SESSIONS[-3:]
    _, frame = _build(tmp_path, Calls(_vendor(_all(*days))), Calls(_sip))
    assert [f["session"] for f in frame.filled_sessions] == days


def test_the_entry_point_works_outside_a_tick(tmp_path):
    """A job before the open builds the cache; the first tick then only reads it."""
    fetch, sip = Calls(_vendor(_all(GAP))), Calls(_sip)
    _, state = pf.daily_bars_for_session(SYMS, SESSION, tmp_path, fetch, sip)
    assert state == pf.CACHE_FETCHED
    never = Calls(AssertionError("fetched"))
    _, frame = _build(tmp_path, never, never)
    assert frame.cache == pf.CACHE_HIT and never.n == 0
    assert [f["session"] for f in frame.filled_sessions] == [GAP]


# ------------------------------------------------- a failed fill falls back
def _sip_with(change):
    def fetch(symbols, sessions):
        got = _sip(symbols, sessions)
        change(got)
        return got
    return fetch


REF = SESSIONS[SESSIONS.index(GAP) - 1]
FAILED_FILLS = {
    "sip down": bf.BackfillError("SIP daily bars: HTTP 503"),
    "unexpected error": ValueError("boom"),
    "one symbol absent": _sip_with(lambda g: g.pop("SPY")),
    "one bar absent": _sip_with(lambda g: g["AAPL"].pop(GAP)),
    "nan bar": _sip_with(lambda g: g["AAPL"].__setitem__(GAP, [1.0, 1.0, 1.0, float("nan"), 1.0])),
    "inconsistent bar": _sip_with(lambda g: g["AAPL"].__setitem__(GAP, [5.0, 4.0, 3.0, 5.0, 1.0])),
    "vendor check: a split": _sip_with(lambda g: g["AAPL"].__setitem__(REF, [v / 2 for v in g["AAPL"][REF]])),
    "vendor check: 0.11% off": _sip_with(lambda g: g["AAPL"][REF].__setitem__(3, _bar("AAPL", REF)[3] * 1.0011)),
    "vendor check: no reference": _sip_with(lambda g: g["AAPL"].pop(REF)),
}


@pytest.mark.parametrize("case", sorted(FAILED_FILLS))
def test_a_failed_fill_still_falls_back(tmp_path, case):
    alerts: list = []
    ing, frame = _build(tmp_path, Calls(_vendor(_all(GAP))), Calls(FAILED_FILLS[case]), alerts)
    assert frame.prompt_frame == pf.FRAME_FALLBACK and frame.fallback_reason
    assert frame.frames is ing.market_data and frame.filled_sessions is None
    assert not (tmp_path / "2026-12-24.json").exists()              # the next tick tries again
    assert [(a[0], k["kind"]) for a, k in alerts] == [("WARN", "prompt_frame_fallback")]


def test_vendor_check_allows_a_small_difference(tmp_path):
    near = _sip_with(lambda g: g["AAPL"][REF].__setitem__(3, _bar("AAPL", REF)[3] * 1.0009))
    _, frame = _build(tmp_path, Calls(_vendor(_all(GAP))), Calls(near))
    assert frame.prompt_frame == pf.FRAME_DAILY


def test_a_fourth_session_is_never_filled(tmp_path):
    alerts: list = []
    sip = Calls(_sip)
    _, frame = _build(tmp_path, Calls(_vendor(_all(*SESSIONS[-4:]))), sip, alerts)
    assert frame.prompt_frame == pf.FRAME_FALLBACK and sip.n == 0
    assert sorted((a[0], k["kind"]) for a, k in alerts) == [
        ("CRITICAL", "daily_bar_fill_limit"), ("WARN", "prompt_frame_fallback")]


def test_a_date_the_calendar_does_not_expect_still_fails_validation(tmp_path):
    bars = _vendor(_all(GAP))
    extra = bars["AAPL"].iloc[[-1]].set_axis(pd.DatetimeIndex([pd.Timestamp("2026-12-20")]), axis=0)
    bars["AAPL"] = pd.concat([bars["AAPL"], extra]).sort_index()
    _, frame = _build(tmp_path, Calls(bars), Calls(_sip))
    assert frame.prompt_frame == pf.FRAME_FALLBACK


# ------------------------------------------------------- the request itself
def _http(monkeypatch, pages, env):
    for pair in bf.KEY_PAIRS:
        for name in pair:
            monkeypatch.delenv(name, raising=False)
    for k, v in env.items():
        monkeypatch.setenv(k, v)
    seen: list = []

    def get(url, params=None, headers=None, timeout=None):
        seen.append(SimpleNamespace(url=url, params=dict(params), headers=headers))
        page = pages[min(len(seen), len(pages)) - 1]
        if isinstance(page, Exception):
            raise page
        return page
    import requests
    monkeypatch.setattr(requests, "get", get)
    return seen


def _page(bars, token=None, status=200):
    return SimpleNamespace(status_code=status, json=lambda: {"bars": bars, "next_page_token": token})


ROW = {"t": "2026-12-22T05:00:00Z", "o": 1, "h": 3, "l": 1, "c": 2, "v": 9}
KEYS = {"ALPACA_API_KEY": "paper-k", "ALPACA_SECRET_KEY": "paper-s"}


def test_request_is_sip_split_adjusted_paged_and_maps_symbols(monkeypatch):
    seen = _http(monkeypatch, [_page({"AAPL": [ROW]}, "next"), _page({"BRK.B": [ROW]})], KEYS)
    got = REAL_FETCH_SIP_DAILY(["AAPL", "BRK-B"], ["2026-12-21", GAP])
    assert got == {"AAPL": {GAP: [1.0, 3.0, 1.0, 2.0, 9.0]}, "BRK-B": {GAP: [1.0, 3.0, 1.0, 2.0, 9.0]}}
    p = seen[0].params
    assert (p["feed"], p["adjustment"], p["timeframe"]) == ("sip", "split", "1Day")
    assert p["symbols"] == "AAPL,BRK.B" and p["start"] == "2026-12-21"
    assert seen[1].params["page_token"] == "next"
    assert all(s.url.startswith("https://data.alpaca.markets/") for s in seen)


def test_the_paper_key_is_used_even_when_a_live_key_is_present(monkeypatch):
    seen = _http(monkeypatch, [_page({})], {**KEYS, "ALPACA_LIVE_KEY": "live-k", "ALPACA_LIVE_SECRET": "live-s"})
    REAL_FETCH_SIP_DAILY(["AAPL"], [GAP])
    assert seen[0].headers == {"APCA-API-KEY-ID": "paper-k", "APCA-API-SECRET-KEY": "paper-s"}


def test_no_paper_key_is_no_fill_even_with_a_live_key(monkeypatch):
    seen = _http(monkeypatch, [_page({})], {"ALPACA_LIVE_KEY": "live-k", "ALPACA_LIVE_SECRET": "live-s"})
    with pytest.raises(bf.BackfillError):
        REAL_FETCH_SIP_DAILY(["AAPL"], [GAP])
    assert not seen


def test_http_errors_and_endless_pages_are_no_fill(monkeypatch):
    _http(monkeypatch, [_page({}, status=403)], KEYS)
    with pytest.raises(bf.BackfillError, match="403"):
        REAL_FETCH_SIP_DAILY(["AAPL"], [GAP])
    _http(monkeypatch, [_page({}, "again")], KEYS)
    with pytest.raises(bf.BackfillError, match="pages"):
        REAL_FETCH_SIP_DAILY(["AAPL"], [GAP])


def test_a_dropped_connection_or_5xx_is_retried_and_a_dead_line_is_no_fill(monkeypatch):
    import requests
    seen = _http(monkeypatch, [requests.ConnectTimeout("x"), _page({}, status=503), _page({"AAPL": [ROW]})], KEYS)
    assert REAL_FETCH_SIP_DAILY(["AAPL"], [GAP])["AAPL"][GAP][3] == 2.0 and len(seen) == 3
    seen = _http(monkeypatch, [requests.ConnectTimeout("url with nothing to leak")], KEYS)
    with pytest.raises(bf.BackfillError, match="ConnectTimeout$"):
        REAL_FETCH_SIP_DAILY(["AAPL"], [GAP])
    assert len(seen) == bf.ATTEMPTS


def test_the_suite_blocks_the_real_sip_fetch(tmp_path):
    ing = _ingested()
    frame = pf.build_prompt_frame(ing.market_data, ing.prices, RUN, cache_dir=tmp_path,
                                  fetch=Calls(_vendor(_all(GAP))))
    assert frame.prompt_frame == pf.FRAME_FALLBACK and "never fetches SIP" in frame.fallback_reason
