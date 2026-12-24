"""Fill a completed session the daily-bar vendor has not supplied.

Rulings: h_res_142_missing_daily_bar_ruling_2026-12-23.md section 3, as corrected
by h_res_144_daily_fill_build_ruling_2026-12-23.md and
h_res_145_evening_cache_ruling_2026-12-23.md (Research); hub H-OPS-220 to 224. On 2026-12-23 Yahoo's daily history returned the 2026-12-22
row with every field null for all 80 symbols, so every prompt that day fell
back to the session-only frame. The vendor supplied the row again that evening,
so no session was filled.

The only second source is the venue's consolidated (SIP) daily bars from
Alpaca's market-data API, split-adjusted and not dividend-adjusted, which is
the basis of the vendor's own Close (auto_adjust=False).

Rules, all enforced here:
  * One session, one source. A completed session that is missing or unusable
    for ANY symbol is taken from SIP for ALL symbols. Any SIP gap: no fill. A
    row with one missing field is a missing session; fields are never filled.
  * A filled session keeps its SIP bars while it is in the window, whatever the
    vendor later supplies. They are carried from the most recent earlier cache.
    If a symbol's price basis has changed since (a split), or a symbol is new,
    the session is requested from SIP again.
  * At most MAX_FILLED_SESSIONS in one 30-session window, carried ones
    included. Beyond that no fill.
  * The SIP request, retries included, takes at most SIP_LIMIT_S seconds.
  * Completed sessions only; the caller passes sessions before today.
  * Vendor check. For every symbol, SIP's close on the nearest session the
    vendor did supply (never a filled one) must be within VENDOR_CHECK_TOL of the vendor's. One
    failure rejects the whole fill (a split or a symbol mix-up shows here).
  * The filled frame is still judged by prompt_frame.validate_daily_bars,
    unchanged. Nothing here writes a file or decides a frame.

Every failure raises BackfillError, and the caller falls back exactly as it
did before this module existed.

Credentials. The request goes to data.alpaca.markets, never to a trading host,
and uses the PAPER key pair in every mode, live included
(ALPACA_PAPER_KEY/_SECRET, else ALPACA_API_KEY/ALPACA_SECRET_KEY, the pair the
pipeline job already carries). The live key is never used for data, so the
request does not depend on the go-live cutover.
"""
from __future__ import annotations

import logging
import math
import os
import threading
import time
from dataclasses import dataclass
from datetime import date, datetime, time as dtime, timedelta, timezone
from typing import Any, Callable, Iterable
from zoneinfo import ZoneInfo

import pandas as pd

logger = logging.getLogger("llmlab.daily_backfill")

DATA_URL = "https://data.alpaca.markets/v2/stocks/bars"
SOURCE_SIP = "alpaca_sip_1Day_adjustment_split"
FIELDS = ("Open", "High", "Low", "Close", "Volume")
MAX_FILLED_SESSIONS = 3
VENDOR_CHECK_TOL = 0.001          # 0.1% of the vendor's close
TIMEOUT_S = 10
SIP_LIMIT_S = 30                  # the whole request: every page and retry
ATTEMPTS = 3                      # per page, on a dropped connection or a 5xx
MAX_PAGES = 20
# The data plan serves SIP history older than 15 minutes; ask for no newer.
SIP_DELAY = timedelta(minutes=16)
KEY_PAIRS = (("ALPACA_PAPER_KEY", "ALPACA_PAPER_SECRET"),
             ("ALPACA_API_KEY", "ALPACA_SECRET_KEY"))
EASTERN = ZoneInfo("America/New_York")

Bars = dict[str, pd.DataFrame]
SipFetch = Callable[[list[str], list[str]], dict[str, dict[str, list[float]]]]


class BackfillError(Exception):
    """No fill this tick."""


class FillLimitExceeded(BackfillError):
    """More sessions are missing than one window may take from SIP."""


class NewlyMissing(BackfillError):
    """The vendor lacks a session never filled before, and this caller may not
    fill one (the scheduled cache build; H-RES-145 section 1 condition 2).
    `sessions` names every one it lacks, oldest first."""

    def __init__(self, message: str, sessions: Iterable[str] = ()):
        super().__init__(message)
        self.sessions = list(sessions)


# ------------------------------------------------------------ what is missing
def _usable(values: Iterable[Any]) -> bool:
    """The per-row tests of prompt_frame.validate_daily_bars."""
    try:
        o, h, lo, c, v = (float(x) for x in values)
    except (TypeError, ValueError):
        return False
    return (all(math.isfinite(x) and x > 0 for x in (o, h, lo, c))
            and h >= max(o, c) and lo <= min(o, c)
            and math.isfinite(v) and v >= 0)


def _by_session(df: pd.DataFrame | None) -> dict[str, tuple]:
    if df is None or df.empty or any(c not in df.columns for c in FIELDS):
        return {}
    return {pd.Timestamp(row[0]).date().isoformat(): row[1:]
            for row in df[list(FIELDS)].itertuples(name=None)}


def unusable_sessions(bars: Bars, symbols: Iterable[str], sessions: list[str]) -> list[str]:
    """The expected sessions that are missing or unusable for any symbol."""
    rows = {s: _by_session(bars.get(s)) for s in symbols}
    return [d for d in sessions
            if any(d not in r or not _usable(r[d]) for r in rows.values())]


# ------------------------------------------------------------------ the source
def data_credentials() -> tuple[str, str, str]:
    """(key, secret, name of the variable the key came from). Paper, always."""
    for key_var, secret_var in KEY_PAIRS:
        key, secret = os.getenv(key_var), os.getenv(secret_var)
        if key and secret:
            return key, secret, key_var
    raise BackfillError("no paper key pair for the market-data request")


def fetch_sip_daily(symbols: list[str], sessions: list[str]) -> dict[str, dict[str, list[float]]]:
    """{symbol: {session: [O, H, L, C, V]}} from Alpaca SIP daily bars."""
    import requests
    from ..execution.broker import to_venue_symbol   # BRK-B -> BRK.B

    key, secret, _ = data_credentials()
    names = {to_venue_symbol(s): s for s in symbols}
    first, last = date.fromisoformat(min(sessions)), date.fromisoformat(max(sessions))
    end = min(datetime.combine(last, dtime(23, 59, 59), tzinfo=EASTERN),
              datetime.now(timezone.utc) - SIP_DELAY)
    params: dict[str, Any] = {
        "symbols": ",".join(names), "timeframe": "1Day", "feed": "sip",
        "adjustment": "split", "limit": 10000, "start": first.isoformat(),
        "end": end.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    out: dict[str, dict[str, list[float]]] = {s: {} for s in symbols}
    stop_at = time.monotonic() + SIP_LIMIT_S
    for _page in range(MAX_PAGES):
        try:
            for attempt in range(1, ATTEMPTS + 1):
                left = stop_at - time.monotonic()
                if left <= 0:
                    raise BackfillError(f"SIP daily bars: over the {SIP_LIMIT_S} s limit")
                try:
                    r = requests.get(DATA_URL, params=params, timeout=min(TIMEOUT_S, left), headers={
                        "APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": secret})
                except (requests.ConnectionError, requests.Timeout):
                    if attempt == ATTEMPTS:
                        raise
                    continue
                if r.status_code < 500:
                    break
            if r.status_code != 200:
                raise BackfillError(f"SIP daily bars: HTTP {r.status_code}")
            doc = r.json()
            for venue_symbol, rows in (doc.get("bars") or {}).items():
                sym = names.get(venue_symbol)
                if sym is None:
                    continue
                for b in rows:
                    day = pd.Timestamp(b["t"]).tz_convert(EASTERN).date().isoformat()
                    out[sym][day] = [float(b[k]) for k in ("o", "h", "l", "c", "v")]
        except BackfillError:
            raise
        except Exception as e:  # noqa: BLE001 -- the type only: no URL, no header
            raise BackfillError(f"SIP daily bars: {type(e).__name__}") from e
        token = doc.get("next_page_token")
        if not token:
            return out
        params["page_token"] = token
    raise BackfillError(f"SIP daily bars: more than {MAX_PAGES} pages")


def _within_limit(fetch: SipFetch, symbols: list[str], sessions: list[str]) -> dict:
    """Run the request with a hard stop at SIP_LIMIT_S. A socket timeout bounds
    each read, not the whole answer, so the wait is bounded here. A request that
    outlives the limit is abandoned on a daemon thread and its answer ignored."""
    box: dict[str, Any] = {}

    def run() -> None:
        try:
            box["value"] = fetch(symbols, sessions)
        except BaseException as e:  # noqa: BLE001 -- re-raised in the caller
            box["error"] = e
    worker = threading.Thread(target=run, name="sip-daily-bars", daemon=True)
    worker.start()
    worker.join(SIP_LIMIT_S)
    if worker.is_alive():
        raise BackfillError(f"SIP daily bars: over the {SIP_LIMIT_S} s limit")
    if "error" in box:
        raise box["error"]
    return box["value"]


# -------------------------------------------------------------------- the fill
@dataclass
class EarlierFills:
    """What the most recent earlier cache says was filled, and its bars."""
    filled: list[dict[str, str]]           # [{"session", "source"}], in this window
    bars: Bars

    @property
    def sessions(self) -> list[str]:
        return [f["session"] for f in self.filled]


NO_FILLS = EarlierFills([], {})


def _nearest(target: str, candidates: list[str], sessions: list[str]) -> str:
    """The candidate session nearest to `target`, the earlier one on a tie."""
    if not candidates:
        raise BackfillError("the vendor supplied no usable session to check against")
    i = sessions.index(target)
    return min(candidates, key=lambda d: (abs(sessions.index(d) - i), sessions.index(d)))


def _far(a: Any, b: Any) -> bool:
    return a is None or b is None or not abs(float(a) / float(b) - 1) <= VENDOR_CHECK_TOL


def _can_carry(earlier: EarlierFills, bars: Bars, symbols: list[str],
               supplied: list[str], sessions: list[str]) -> bool:
    """True if the earlier cache's filled bars are on today's price basis: for
    every symbol it holds the filled sessions, and its close on the nearest
    session the vendor supplies today still matches the vendor's."""
    old = {s: _by_session(earlier.bars.get(s)) for s in symbols}
    if any(not _usable(old[s].get(d) or ()) for s in symbols for d in earlier.sessions):
        return False
    shared = [d for d in supplied if all(d in old[s] for s in symbols)]
    if not shared:
        return False
    ref = _nearest(earlier.sessions[0], shared, sessions)
    return not any(_far(old[s][ref][3], _by_session(bars[s])[ref][3]) for s in symbols)


def fill_sessions(bars: Bars, symbols: list[str], sessions: list[str],
                  earlier: EarlierFills = NO_FILLS, sip_fetch: SipFetch | None = None,
                  allow_new: bool = True,
                  ) -> tuple[Bars, list[dict[str, str]]]:
    """(bars with every filled session from SIP, what is filled, oldest first).

    Filled = the sessions filled before and still in the window, plus those the
    vendor lacks now. With neither, the input is returned as it is. With
    allow_new=False a session the vendor lacks for the first time is refused.
    """
    kept = earlier.sessions
    missing = unusable_sessions(bars, symbols, [d for d in sessions if d not in kept])
    wanted = sorted([*kept, *missing])
    if not wanted:
        return bars, []
    if missing and not allow_new:
        raise NewlyMissing(f"the vendor lacks {', '.join(missing[:5])}, never filled before; "
                           "this run may not fill it", missing)
    if len(wanted) > MAX_FILLED_SESSIONS:
        raise FillLimitExceeded(
            f"{len(wanted)} completed sessions missing, unusable or already filled "
            f"({wanted[0]}..{wanted[-1]}); at most {MAX_FILLED_SESSIONS} may be filled")
    supplied = [d for d in sessions if d not in wanted]

    source = {f["session"]: f["source"] for f in earlier.filled}
    rows: dict[str, dict[str, list[float]]] = {s: {} for s in symbols}
    ask = list(missing)
    if kept:
        if _can_carry(earlier, bars, symbols, supplied, sessions):
            for s in symbols:
                old = _by_session(earlier.bars[s])
                rows[s].update({d: [float(x) for x in old[d]] for d in kept})
        else:
            logger.warning("Filled session(s) %s asked from SIP again: the price basis or the "
                           "symbols changed", ", ".join(kept))
            ask = wanted
    if ask:
        ref = _nearest(ask[0], supplied, sessions)
        sip = _within_limit(sip_fetch or fetch_sip_daily, list(symbols), sorted([*ask, ref]))
        gaps = [f"{s} {d}" for d in ask for s in symbols
                if not _usable(sip.get(s, {}).get(d) or ())]
        if gaps:
            raise BackfillError(f"SIP lacks {len(gaps)} bar(s): " + ", ".join(gaps[:5]))
        apart = []
        for s in symbols:
            vendor = _by_session(bars[s])[ref][3]
            venue = (sip.get(s, {}).get(ref) or [None] * 5)[3]
            if _far(venue, vendor):
                apart.append(f"{s} {vendor} vs {venue}")
        if apart:
            raise BackfillError(f"vendor check on {ref} failed for {len(apart)} symbol(s): "
                                + ", ".join(apart))
        for s in symbols:
            rows[s].update({d: sip[s][d] for d in ask})
        source.update({d: SOURCE_SIP for d in ask})
        logger.warning("Daily bars: %s taken from SIP for all %d symbols",
                       ", ".join(ask), len(symbols))

    out: Bars = {}
    for s in symbols:
        df = bars[s][list(FIELDS)]
        days = [pd.Timestamp(i).date().isoformat() for i in df.index]
        # A date the calendar does not expect is kept, so the validity check
        # still sees and rejects it.
        keep = df[[d >= sessions[0] and d not in wanted for d in days]]
        new = pd.DataFrame([rows[s][d] for d in wanted], columns=list(FIELDS), dtype=float,
                           index=pd.DatetimeIndex([pd.Timestamp(d) for d in wanted],
                                                  name=df.index.name))
        out[s] = pd.concat([keep, new]).sort_index()
    return out, [{"session": d, "source": source[d]} for d in wanted]
