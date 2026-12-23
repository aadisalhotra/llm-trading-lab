"""The prompt frame: real daily history for the text block and the chart.

Hub GO 2026-11-21 (daily_history_restoration). Since cd53b8d11 (2026-04-09)
an intraday tick handed the prompt builder the session's 30-minute bars only
(fetch_intraday_data, period="1d"), so the block's 1D/5D/30D columns, its
30D_HI/30D_LO/AVG_VOL and the chart were computed over today's bars, and the
chart's 20-period SMA never drew. This module builds, for every intraday tick,
a separate frame that only the two prompt builders see:

    30 completed NYSE daily bars (the sessions before today)
  + 1 partial bar for today, from the intraday frame the guard accepted:
        Open  = today's first bar's Open
        High  = max(today's bar Highs, CLOSE)
        Low   = min(today's bar Lows, CLOSE)
        Close = the tick's price for the ticker (the guard's last valid close,
                the very number the executor prices with)
        Volume = sum of today's bar volumes

With src/prompt_builder.py unchanged (frozen; the golden hash proves it), the
31-bar frame gives:
    CLOSE   = latest intraday price
    1D%     = vs the close 1 session back      (iloc[-2])
    5D%     = vs the close 5 sessions back     (iloc[-6])
    30D%    = vs the close 30 sessions back    (iloc[0])
    30D_HI / 30D_LO / AVG_VOL over the 31 bars, today's partial bar included
        (ruling 1: accepted and documented; AVG_VOL reads slightly low because
        today's volume is partial)
    The screening block reads the same frame (ruling 2): its 1D% is vs the
        previous session's close, and VOL_VS_AVG = today's volume so far over
        the 31-bar average, so it reads low early in the session.
    The chart's tail(30) is 29 completed sessions plus today: the 20-period
        SMA draws.

Nothing here touches the execution path. The guard (ingest_market_data) has
already run; its frames and prices are read, never modified, and the executor
keeps receiving them. data_inputs_hash becomes the sha256 of THIS frame
(ruling 3); execution_frame_hash is the sha256 of the guard's intraday frame.

Daily bars come from one batched fetch per session, cached and committed at
data/market/daily/{YYYY-MM-DD}.json (ruling 4). A cache is written only after
it passes the validity check, so a failed or invalid fetch leaves no cache and
the next tick fetches again. If the vendor lacks a completed session it is asked
once more, and then the session is taken for every symbol from the venue's SIP
daily bars (src/data/daily_backfill.py; H-RES-142 section 3, H-RES-144), and keeps
those bars while it is in the window. The cache and every row name each filled
session. Any failure anywhere -- fetch, cache, validity,
assembly -- makes the WHOLE tick fall back to the intraday frame: the prompt
is what it was before this change, rows carry prompt_frame
"intraday_fallback", and one WARN is sent (ruling 5). Never raises.
"""
from __future__ import annotations

import hashlib
import json
import logging
import math
import os
from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Iterable

import pandas as pd

from ..config_loader import DATA_DIR
from . import daily_backfill

logger = logging.getLogger("llmlab.prompt_frame")

DAILY_CACHE_DIR = DATA_DIR / "market" / "daily"
COMPLETED_SESSIONS = 30
FIELDS = ("Open", "High", "Low", "Close", "Volume")

FRAME_DAILY = "daily"
FRAME_FALLBACK = "intraday_fallback"
BAR_INTERVAL = {FRAME_DAILY: "1d", FRAME_FALLBACK: "30m"}

CACHE_HIT = "hit"
CACHE_FETCHED = "fetched"

SOURCE = "yfinance download, interval=1d, auto_adjust=False, batched"


class DailyFrameError(Exception):
    """The daily frame cannot be used this tick; the tick falls back."""


@dataclass
class PromptFrame:
    """What the prompt builders see this tick, and how it was made."""
    frames: dict[str, pd.DataFrame]
    prompt_frame: str                      # FRAME_DAILY or FRAME_FALLBACK
    data_inputs_hash: str                  # sha256 of `frames`
    execution_frame_hash: str              # sha256 of the guard's intraday frames
    fallback_reason: str | None = None
    cache: str | None = None               # CACHE_HIT / CACHE_FETCHED on success
    # [{"session", "source"}] taken from the second source; [] = none were;
    # None on a fallback tick, whose prompts saw no daily bars at all.
    filled_sessions: list[dict[str, str]] | None = None

    def row_fields(self) -> dict[str, Any]:
        """The decision-row fields."""
        return {"prompt_frame": self.prompt_frame,
                "prompt_frame_fallback_reason": self.fallback_reason,
                "prompt_frame_filled_sessions": self.filled_sessions,
                **self.window(),
                "execution_frame_hash": self.execution_frame_hash}


    def window(self) -> dict[str, Any]:
        """The bars the prompts were built from (market_data_window_ruling.md
        section 6 item 4): interval, count, first and last bar date, today's
        partial bar included. A daily frame has one window for every priced
        ticker. On a fallback tickers can differ by a bar; the most common
        window is given. All null when no ticker is priced."""
        seen = Counter((len(df), _bar_date(df.index[0]), _bar_date(df.index[-1]))
                       for df in self.frames.values() if df is not None and not df.empty)
        count, first, last = max(seen, key=lambda w: (seen[w], w)) if seen else (None,) * 3
        return {"prompt_frame_bar_interval": BAR_INTERVAL[self.prompt_frame] if seen else None,
                "prompt_frame_bar_count": count,
                "prompt_frame_first_bar": first,
                "prompt_frame_last_bar": last}


def _bar_date(stamp: Any) -> str:
    """The bar's session date. An intraday stamp in UTC is read in New York time."""
    ts = pd.Timestamp(stamp)
    return (ts.tz_convert("America/New_York") if ts.tzinfo is not None else ts).date().isoformat()


# ------------------------------------------------------------------- hashing
def frame_sha256(frames: dict[str, pd.DataFrame]) -> str:
    """sha256 of a {symbol: frame} dict exactly as a consumer iterates it:
    symbol order, index labels, column names and every value. An empty frame
    hashes as null. Floats serialize by repr, so equal frames hash equal and
    any changed value changes the hash."""
    payload: list[Any] = []
    for sym, df in frames.items():
        if df is None or df.empty:
            payload.append([str(sym), None])
            continue
        payload.append([str(sym),
                        [str(i) for i in df.index],
                        [str(c) for c in df.columns],
                        [[_num(v) for v in row] for row in df.itertuples(index=False, name=None)]])
    text = json.dumps(payload, separators=(",", ":"), allow_nan=True)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _num(v: Any) -> Any:
    try:
        f = float(v)
    except (TypeError, ValueError):
        return str(v)
    return f


# ------------------------------------------------------------------ sessions
def expected_sessions(session_date: date, n: int = COMPLETED_SESSIONS) -> list[str]:
    """The n NYSE sessions strictly before `session_date`, oldest first."""
    import pandas_market_calendars as mcal
    sched = mcal.get_calendar("NYSE").schedule(
        start_date=(session_date - timedelta(days=3 * n + 15)).isoformat(),
        end_date=(session_date - timedelta(days=1)).isoformat())
    days = [ts.date().isoformat() for ts in sched.index]
    if len(days) < n:
        raise DailyFrameError(f"NYSE calendar gave {len(days)} sessions before "
                              f"{session_date}, need {n}")
    return days[-n:]


# --------------------------------------------------------------------- fetch
def fetch_daily_bars(symbols: list[str], session_date: date) -> dict[str, pd.DataFrame]:
    """One batched yfinance download of daily OHLCV, completed sessions only
    (any row dated `session_date` or later -- today's partial daily bar -- is
    dropped). Returns {symbol: frame}; a symbol yfinance returned nothing for
    is an empty frame, which the validity check rejects."""
    import yfinance as yf
    raw = yf.download(list(symbols), period="3mo", interval="1d", group_by="ticker",
                      auto_adjust=False, progress=False, threads=True)
    if raw is None or raw.empty:
        raise DailyFrameError("batched daily download returned nothing")
    out: dict[str, pd.DataFrame] = {}
    for sym in symbols:
        try:
            df = raw[sym] if isinstance(raw.columns, pd.MultiIndex) else raw
        except KeyError:
            out[sym] = pd.DataFrame()
            continue
        df = df.dropna(how="all")
        idx = pd.DatetimeIndex(df.index)
        if idx.tz is not None:
            idx = idx.tz_localize(None)
        df = df.set_axis(idx.normalize(), axis=0)
        df = df[df.index < pd.Timestamp(session_date)]
        out[sym] = df[[c for c in FIELDS if c in df.columns]].astype(float)
    return out


# ------------------------------------------------------------------ validity
def validate_daily_bars(bars: dict[str, pd.DataFrame], symbols: Iterable[str],
                        sessions: list[str]) -> list[str]:
    """Problems with the daily bars; empty means valid. Every requested symbol
    must have exactly the expected sessions, finite positive O/H/L/C with
    High >= max(Open, Close) and Low <= min(Open, Close), and a finite
    non-negative Volume."""
    problems: list[str] = []
    for sym in symbols:
        df = bars.get(sym)
        if df is None or df.empty:
            problems.append(f"{sym}: no daily bars")
            continue
        missing_cols = [c for c in FIELDS if c not in df.columns]
        if missing_cols:
            problems.append(f"{sym}: missing {','.join(missing_cols)}")
            continue
        got = [pd.Timestamp(i).date().isoformat() for i in df.index]
        if got != sessions:
            problems.append(f"{sym}: sessions {got[:1]}..{got[-1:]} ({len(got)}) "
                            f"!= expected {sessions[0]}..{sessions[-1]} ({len(sessions)})")
            continue
        for ts, o, h, lo, c, v in df[list(FIELDS)].itertuples(name=None):
            vals = (o, h, lo, c)
            if not all(isinstance(x, (int, float)) and math.isfinite(x) and x > 0 for x in vals):
                problems.append(f"{sym} {pd.Timestamp(ts).date()}: non-finite or non-positive price")
                break
            if h < max(o, c) or lo > min(o, c) or h < lo:
                problems.append(f"{sym} {pd.Timestamp(ts).date()}: inconsistent OHLC")
                break
            if not (isinstance(v, (int, float)) and math.isfinite(v) and v >= 0):
                problems.append(f"{sym} {pd.Timestamp(ts).date()}: bad volume")
                break
    return problems


# --------------------------------------------------------------------- cache
def cache_path(session_date: date, cache_dir: Path | None = None) -> Path:
    return (cache_dir or DAILY_CACHE_DIR) / f"{session_date.isoformat()}.json"


def write_cache(path: Path, session_date: date, sessions: list[str],
                bars: dict[str, pd.DataFrame], symbols: list[str],
                filled: list[dict[str, str]] | None = None) -> None:
    """One symbol per line, so a day's file diffs readably. Atomic replace.
    `filled_sessions` is written only when a session was filled."""
    head = {"session_date": session_date.isoformat(),
            "fetched_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "source": SOURCE, "sessions": sessions}
    if filled:
        head["filled_sessions"] = filled
    lines = ["{", *(f"  {json.dumps(k)}: {json.dumps(v)}," for k, v in head.items()),
             '  "bars": {']
    body = []
    for sym in symbols:
        cols = {c: [float(x) for x in bars[sym][c].tolist()] for c in FIELDS}
        body.append(f"    {json.dumps(sym)}: {json.dumps(cols, separators=(',', ':'))}")
    lines.append(",\n".join(body))
    lines += ["  }", "}", ""]
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    os.replace(tmp, path)


def read_cache(path: Path, session_date: date) -> tuple[list[str], dict[str, pd.DataFrame]]:
    """The cached sessions and bars. Raises DailyFrameError on anything off."""
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise DailyFrameError(f"cache unreadable: {e}") from e
    if doc.get("session_date") != session_date.isoformat():
        raise DailyFrameError(f"cache is for {doc.get('session_date')}, not {session_date}")
    sessions = list(doc.get("sessions") or [])
    idx = pd.DatetimeIndex([pd.Timestamp(s) for s in sessions], name="Date")
    bars: dict[str, pd.DataFrame] = {}
    try:
        for sym, cols in (doc.get("bars") or {}).items():
            bars[sym] = pd.DataFrame({c: [float(x) for x in cols[c]] for c in FIELDS}, index=idx)
    except (KeyError, TypeError, ValueError) as e:
        raise DailyFrameError(f"cache malformed: {e}") from e
    return sessions, bars


def cached_fills(path: Path) -> list[dict[str, str]]:
    """The filled sessions a day's cache names; [] when it names none."""
    try:
        return list(json.loads(path.read_text(encoding="utf-8")).get("filled_sessions") or [])
    except (OSError, ValueError, AttributeError) as e:
        raise DailyFrameError(f"cache unreadable: {e}") from e


def earlier_fills(session_date: date, sessions: list[str],
                  cache_dir: Path | None = None) -> daily_backfill.EarlierFills:
    """The fills the most recent cache before `session_date` names, those still
    in this window. Each day's cache carries them on, so one file is enough. A
    file that cannot be read raises: a fill must not be lost silently."""
    names = sorted(p.stem for p in (cache_dir or DAILY_CACHE_DIR).glob("????-??-??.json")
                   if p.stem < session_date.isoformat())
    if not names:
        return daily_backfill.NO_FILLS
    day = date.fromisoformat(names[-1])
    path = cache_path(day, cache_dir)
    filled = [f for f in cached_fills(path) if f["session"] in sessions]
    if not filled:
        return daily_backfill.NO_FILLS
    return daily_backfill.EarlierFills(sorted(filled, key=lambda f: f["session"]),
                                       read_cache(path, day)[1])


def daily_bars_for_session(symbols: list[str], session_date: date,
                           cache_dir: Path | None = None,
                           fetch: Callable[[list[str], date], dict[str, pd.DataFrame]] | None = None,
                           sip_fetch: daily_backfill.SipFetch | None = None,
                           allow_new_fills: bool = True,
                           accept: Callable[[dict[str, pd.DataFrame]], None] | None = None,
                           ) -> tuple[dict[str, pd.DataFrame], str]:
    """The session's validated daily bars and whether they came from the cache.

    A cache that is missing, unreadable, for another day or invalid for this
    tick's symbols is a miss: fetch, validate, and write it only if valid.
    When the vendor lacks a completed session it is asked once more, and only
    then is the session filled. A session filled on an earlier day keeps those
    bars (src/data/daily_backfill.py).
    Raises DailyFrameError when no valid bars can be had this tick.

    This is the one entry point for building a day's cache. The tick calls it,
    and scripts/build_daily_cache.py calls it the evening before with the same
    symbols: the first tick then reads the cache. That job passes
    allow_new_fills=False, and `accept`, which sees the valid bars before the
    cache is written and raises to refuse them.
    """
    sessions = expected_sessions(session_date)
    path = cache_path(session_date, cache_dir)
    if path.exists():
        try:
            c_sessions, c_bars = read_cache(path, session_date)
            if c_sessions == sessions and not validate_daily_bars(c_bars, symbols, sessions):
                return {s: c_bars[s] for s in symbols}, CACHE_HIT
            logger.warning("Daily cache %s does not cover this tick; fetching again", path.name)
        except DailyFrameError as e:
            logger.warning("Daily cache %s rejected (%s); fetching again", path.name, e)
    do_fetch = fetch or fetch_daily_bars
    bars = do_fetch(symbols, session_date)
    earlier = earlier_fills(session_date, sessions, cache_dir)
    if daily_backfill.unusable_sessions(bars, symbols,
                                        [d for d in sessions if d not in earlier.sessions]):
        try:
            bars = do_fetch(symbols, session_date)
        except Exception as e:  # noqa: BLE001 -- the first answer still stands
            logger.warning("Daily-bar retry failed (%s); using the first answer", type(e).__name__)
    try:
        bars, filled = daily_backfill.fill_sessions(bars, symbols, sessions, earlier, sip_fetch,
                                                    allow_new_fills)
    except (daily_backfill.FillLimitExceeded, daily_backfill.NewlyMissing):
        raise
    except daily_backfill.BackfillError as e:
        raise DailyFrameError(f"completed session missing and not filled: {e}") from e
    bars = {s: (bars.get(s, pd.DataFrame()).tail(COMPLETED_SESSIONS)
                if bars.get(s) is not None else pd.DataFrame()) for s in symbols}
    problems = validate_daily_bars(bars, symbols, sessions)
    if problems:
        raise DailyFrameError(f"{len(problems)} daily-bar problem(s): " + "; ".join(problems[:5]))
    if accept is not None:
        accept(bars)
    write_cache(path, session_date, sessions, bars, symbols, filled)
    # Return what a later tick will read back, so a hit and a fetch give the
    # same frame bit for bit.
    _, bars = read_cache(path, session_date)
    return {s: bars[s] for s in symbols}, CACHE_FETCHED


# ------------------------------------------------------------------ assembly
def today_bar(intraday: pd.DataFrame, price: float, session_date: date) -> pd.DataFrame:
    """Today's partial daily bar from the guard-accepted intraday frame."""
    opens = pd.to_numeric(intraday["Open"], errors="coerce").dropna()
    highs = pd.to_numeric(intraday["High"], errors="coerce").dropna()
    lows = pd.to_numeric(intraday["Low"], errors="coerce").dropna()
    vols = pd.to_numeric(intraday["Volume"], errors="coerce").dropna()
    if opens.empty or highs.empty or lows.empty:
        raise DailyFrameError("intraday frame has no valid Open/High/Low")
    o = float(opens.iloc[0])
    row = {"Open": o,
           "High": max(float(highs.max()), price),
           "Low": min(float(lows.min()), price),
           "Close": float(price),
           "Volume": float(vols.sum())}
    if not all(math.isfinite(v) for v in row.values()) or o <= 0:
        raise DailyFrameError("today's partial bar is not finite")
    return pd.DataFrame([row], index=pd.DatetimeIndex([pd.Timestamp(session_date)], name="Date"))


def assemble(intraday_frames: dict[str, pd.DataFrame], prices: dict[str, float],
             bars: dict[str, pd.DataFrame], session_date: date) -> dict[str, pd.DataFrame]:
    """The prompt frames, in the intraday dict's order. A ticker the guard left
    unpriced keeps its empty frame (it renders NO DATA, as before)."""
    out: dict[str, pd.DataFrame] = {}
    for sym, df in intraday_frames.items():
        if sym not in prices or df is None or df.empty:
            out[sym] = pd.DataFrame()
            continue
        daily = bars[sym][list(FIELDS)]
        out[sym] = pd.concat([daily, today_bar(df, prices[sym], session_date)])
    return out


def _alert(send_alert: Callable[..., Any] | None, *args: Any, **kwargs: Any) -> None:
    """Send one alert; an alert that fails never costs a tick."""
    if send_alert is None:
        return
    try:
        send_alert(*args, **kwargs)
    except Exception:  # noqa: BLE001
        logger.exception("daily-bar alert failed")


def build_prompt_frame(intraday_frames: dict[str, pd.DataFrame], prices: dict[str, float],
                       run_date: datetime, send_alert: Callable[..., Any] | None = None,
                       cache_dir: Path | None = None,
                       fetch: Callable[[list[str], date], dict[str, pd.DataFrame]] | None = None,
                       sip_fetch: daily_backfill.SipFetch | None = None,
                       ) -> PromptFrame:
    """This tick's prompt frame. Never raises: on any failure the whole tick
    falls back to the intraday frame, flagged, with one WARN."""
    execution_hash = frame_sha256(intraday_frames)
    session_date = run_date.date()
    try:
        symbols = list(intraday_frames.keys())
        bars, cache = daily_bars_for_session(symbols, session_date, cache_dir,
                                             fetch or fetch_daily_bars, sip_fetch)
        filled = cached_fills(cache_path(session_date, cache_dir))
        frames = assemble(intraday_frames, prices, bars, session_date)
        pf = PromptFrame(frames, FRAME_DAILY, frame_sha256(frames), execution_hash, None, cache,
                         filled)
        logger.info("Prompt frame: daily (%s cache, %d sessions + today, %d priced tickers)",
                    cache, COMPLETED_SESSIONS, sum(1 for f in frames.values() if not f.empty))
        before = earlier_fills(session_date, [f["session"] for f in filled], cache_dir).sessions
        filled_now = [f for f in filled if f["session"] not in before]
        if filled_now and cache == CACHE_FETCHED:
            _alert(send_alert, "WARN", "Daily bars: a missing session was filled from SIP",
                   "The daily-bar vendor lacks a completed session, so it was taken from the "
                   "venue's SIP daily bars for every symbol. Prompts are on the daily frame. "
                   "Each fill needs a ledger entry.",
                   {"session": session_date.isoformat(),
                    "filled": ", ".join(f"{f['session']} ({f['source']})" for f in filled_now)},
                   kind="daily_bar_fill",
                   dedup_key=f"daily_bar_fill:{session_date.isoformat()}")
        return pf
    except Exception as e:  # noqa: BLE001 -- the prompt frame must never cost a tick
        reason = f"{type(e).__name__}: {e}"[:500]
        logger.warning("Prompt frame falls back to intraday: %s", reason)
        if send_alert is not None:
            try:
                send_alert("WARN", "Prompt frame fell back to intraday bars",
                           "This tick's prompts were built from today's intraday bars, as "
                           "before daily_history_restoration, because the daily frame "
                           "could not be built. Execution is unaffected.",
                           {"session": session_date.isoformat(),
                            "tick": run_date.isoformat(timespec="minutes"),
                            "reason": reason},
                           kind="prompt_frame_fallback",
                           dedup_key=f"prompt_frame_fallback:{run_date.isoformat(timespec='minutes')}")
            except Exception:  # noqa: BLE001
                logger.exception("prompt-frame fallback alert failed")
        if isinstance(e, daily_backfill.FillLimitExceeded):
            _alert(send_alert, "CRITICAL", "Daily bars: too many missing sessions to fill",
                   "More completed sessions are missing than the ruling allows from the second "
                   "source, so ticks stay on the intraday fallback. An incident for the hub.",
                   {"session": session_date.isoformat(), "reason": reason},
                   kind="daily_bar_fill_limit",
                   dedup_key=f"daily_bar_fill_limit:{session_date.isoformat()}")
        return PromptFrame(intraday_frames, FRAME_FALLBACK, execution_hash, execution_hash,
                           reason, None)
