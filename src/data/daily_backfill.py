"""Fill a completed session the daily-bar vendor has not supplied.

Ruling: h_res_142_missing_daily_bar_ruling_2026-12-23.md section 3 (Research),
hub H-OPS-220/221. On 2026-12-23 Yahoo's daily history returned the 2026-12-22
row with every field null for all 80 symbols, so every prompt that day fell
back to the session-only frame, and would have until 2027-02-05.

The only second source is the venue's consolidated (SIP) daily bars from
Alpaca's market-data API, split-adjusted and not dividend-adjusted, which is
the basis of the vendor's own Close (auto_adjust=False).

Rules, all enforced here:
  * One session, one source. A completed session that is missing or unusable
    for ANY symbol is taken from SIP for ALL symbols. Any SIP gap: no fill.
  * At most MAX_FILLED_SESSIONS in one 30-session window. Beyond that no fill.
  * Completed sessions only; the caller passes sessions before today.
  * Vendor check. For every symbol, SIP's close on the nearest session the
    vendor did supply must be within VENDOR_CHECK_TOL of the vendor's. One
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
    for _page in range(MAX_PAGES):
        try:
            for attempt in range(1, ATTEMPTS + 1):
                try:
                    r = requests.get(DATA_URL, params=params, timeout=TIMEOUT_S, headers={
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


# -------------------------------------------------------------------- the fill
def reference_session(missing: list[str], sessions: list[str]) -> str:
    """The supplied session nearest to the first missing one, earlier preferred."""
    good = [d for d in sessions if d not in missing]
    if not good:
        raise BackfillError("the vendor supplied no usable session to check against")
    i = sessions.index(missing[0])
    return min(good, key=lambda d: (abs(sessions.index(d) - i), sessions.index(d)))


def fill_missing_sessions(bars: Bars, symbols: list[str], sessions: list[str],
                          sip_fetch: SipFetch | None = None,
                          ) -> tuple[Bars, list[dict[str, str]]]:
    """(bars with every unusable session taken from SIP, what was filled).

    With nothing missing the input is returned as it is and SIP is not asked.
    `filled` is [{"session": ..., "source": ...}], oldest first.
    """
    missing = unusable_sessions(bars, symbols, sessions)
    if not missing:
        return bars, []
    if len(missing) > MAX_FILLED_SESSIONS:
        raise FillLimitExceeded(
            f"{len(missing)} completed sessions missing or unusable "
            f"({missing[0]}..{missing[-1]}); at most {MAX_FILLED_SESSIONS} may be filled")
    ref = reference_session(missing, sessions)
    sip = (sip_fetch or fetch_sip_daily)(list(symbols), sorted([*missing, ref]))

    gaps = [f"{s} {d}" for d in missing for s in symbols
            if not _usable(sip.get(s, {}).get(d) or ())]
    if gaps:
        raise BackfillError(f"SIP lacks {len(gaps)} bar(s): " + ", ".join(gaps[:5]))
    apart = []
    for s in symbols:
        vendor = float(_by_session(bars[s])[ref][3])
        venue = (sip.get(s, {}).get(ref) or [None] * 5)[3]
        if venue is None or abs(venue / vendor - 1) > VENDOR_CHECK_TOL:
            apart.append(f"{s} {vendor} vs {venue}")
    if apart:
        raise BackfillError(f"vendor check on {ref} failed for {len(apart)} symbol(s): "
                            + ", ".join(apart[:5]))

    out: Bars = {}
    for s in symbols:
        df = bars[s][list(FIELDS)]
        days = [pd.Timestamp(i).date().isoformat() for i in df.index]
        # A date the calendar does not expect is kept, so the validity check
        # still sees and rejects it.
        kept = df[[d >= sessions[0] and d not in missing for d in days]]
        new = pd.DataFrame([sip[s][d] for d in missing], columns=list(FIELDS), dtype=float,
                           index=pd.DatetimeIndex([pd.Timestamp(d) for d in missing],
                                                  name=df.index.name))
        out[s] = pd.concat([kept, new]).sort_index()
    logger.warning("Daily bars: %s taken from SIP for all %d symbols",
                   ", ".join(missing), len(symbols))
    return out, [{"session": d, "source": SOURCE_SIP} for d in missing]
