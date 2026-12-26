"""Centralized config + path resolution.

Everything that needs to read config or write to data/ goes through here so
paths stay consistent regardless of where the entry point lives.
"""
from __future__ import annotations

import json
import logging
import os
import re
import sys
from datetime import date, datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

try:
    from dotenv import load_dotenv
except ImportError:  # dotenv is optional — env vars may already be set in CI
    def load_dotenv(*_a, **_kw):  # type: ignore
        return False

# Project root = parent of /src
PROJECT_ROOT = Path(__file__).resolve().parent.parent

CONFIG_DIR = PROJECT_ROOT / "config"
DATA_DIR = PROJECT_ROOT / "data"
PROMPTS_DIR = PROJECT_ROOT / "prompts"
LOGS_DIR = PROJECT_ROOT / "logs"
REPORTS_DIR = PROJECT_ROOT / "reports"
MONTHLY_REPORTS_DIR = REPORTS_DIR / "monthly"

# Subdirs under data/
TRADES_DIR = DATA_DIR / "trades"
PERFORMANCE_DIR = DATA_DIR / "performance"
INTRADAY_DIR = DATA_DIR / "intraday"
LEADERBOARD_DIR = DATA_DIR / "leaderboard"
MODEL_VERSIONS_DIR = DATA_DIR / "model_versions"
STATE_DIR = DATA_DIR / "state"
NEWS_CACHE_DIR = DATA_DIR / "news_cache"
# Email-alert state + send log. Committed with the rest of data/ so the
# "fire once per threshold ever" milestone ledger survives across the
# ephemeral GitHub Actions runners.
ALERTS_DIR = DATA_DIR / "alerts"
# Level-2 (broker-authoritative) reconciliation records, one line per
# broker-mode cycle. Empty/absent for every paper-mode cycle -- Gate 4 (and
# therefore this directory) is registered as live-phase-scoped. See
# src/execution/reconciliation.py.
RECONCILIATION_DIR = DATA_DIR / "reconciliation"

_LOG_CONFIGURED = False


def ensure_dirs() -> None:
    """Create all expected directories. Safe to call repeatedly."""
    for d in (
        DATA_DIR,
        TRADES_DIR,
        PERFORMANCE_DIR,
        INTRADAY_DIR,
        LEADERBOARD_DIR,
        MODEL_VERSIONS_DIR,
        STATE_DIR,
        NEWS_CACHE_DIR,
        ALERTS_DIR,
        LOGS_DIR,
        REPORTS_DIR,
        MONTHLY_REPORTS_DIR,
    ):
        d.mkdir(parents=True, exist_ok=True)


def load_env() -> None:
    """Load .env if present. No-op if missing — env vars may already be set in CI."""
    env_path = PROJECT_ROOT / ".env"
    if env_path.exists():
        load_dotenv(env_path)


# ------------------------------------------------------------------ go-live
# The switch from broker_paper to live money (hub H-OPS-206/207/210).
#
# Two conditions, both required: the run's slot is at or after
# settings.go_live.from_slot, and a valid Go record is committed at
# data/state/go_live.json. Everything reads the settings through
# load_settings(), so the whole process switches at one place.
#
# DEFAULT IS PAPER. Before the slot nothing here changes a byte of the settings.
# From the slot on, no record means a No-Go and the lab stays on paper; a block
# or record that is present and invalid also stays on paper, and is named in
# settings["_go_live"]["problem"], which the pipeline sends as a CRITICAL.
# After a Go, a record that disappears cannot put the live books on the
# simulator: their state files are of the `live` epoch, and the epoch guard
# (portfolio._assert_epoch) refuses them in any other mode.
#
# The slot is the run's, not the clock's: it is read from the instant the run
# started (set_run_instant, or the process's first load_settings call), so a run
# cannot change mode partway.
GO_LIVE_RECORD = STATE_DIR / "go_live.json"
_SLOT_RE = re.compile(r"\d{4}-\d{2}-\d{2}T(09:30|1[0-5]:[03]0)")
_GO_LIVE_BLOCK_KEYS = {"from_slot", "phase", "cohort", "fallbacks"}
EXCLUDED = "excluded"
_GO_RECORD_KEYS = {"decision", "from_slot", "decided_on", "authority", "idle_cash_usd", "cohort", "gates"}
# The gates decide each arm's book; nobody chooses (H-RES-152, on
# docs/registrations/cohort_refresh_ruling.md sections 3 and 4).
GO_MIN_ARMS = 3
GO_MIN_SESSIONS = 15
_SNAPSHOT_GATES = {"slots_decided": int, "slots_scheduled": int, "book_uncorrupted": bool, "identity_stable": bool}
_TARGET_GATES = _SNAPSHOT_GATES | {"validated_sessions": int, "execution_integrity": bool}

_run_instant: datetime | None = None


def set_run_instant(at: datetime) -> None:
    """Fix the instant this process's run started. The pipeline calls it first."""
    global _run_instant
    if at.tzinfo is None:
        raise ValueError("the run instant must be timezone-aware")
    _run_instant = at


def run_instant() -> datetime:
    """The run's start; fixed at the first call if nothing set it."""
    global _run_instant
    if _run_instant is None:
        _run_instant = datetime.now(EASTERN)
    return _run_instant


def slot_label(at: datetime) -> str:
    """The 30-minute ET slot `at` falls in, "YYYY-MM-DDTHH:MM". On the session
    grid this is the slot identifier the boundary ledger, the spacing guard and
    (V) use; labels compare as text in time order."""
    et = at.replace(tzinfo=EASTERN) if at.tzinfo is None else at.astimezone(EASTERN)
    return f"{et:%Y-%m-%dT%H}:{0 if et.minute < 30 else 30:02d}"


def arm_books(block: dict[str, Any]) -> list[tuple[str, ...]]:
    """For each arm, in the registered order, the books it may enter on: its
    default, then its registered fallback if it has one (hub H-OPS-248). The
    Google arm's default already is its fallback, so it has one book."""
    five, fallbacks = list(block["cohort"]), dict(block["fallbacks"])
    books = [(k, fallbacks[k]) if k in fallbacks else (k,) for k in five]
    if not five or set(fallbacks) - set(five) or len({b for arm in books for b in arm}) != len(five) + len(fallbacks):
        raise ValueError("settings.go_live names a book twice, or a fallback for no arm")
    return books


def _gates_pass(book: str, row: Any, target: bool) -> bool:
    """Whether `book` passed its gates. A target: 15 validated sessions,
    completeness of at least 0.80, an uncorrupted book, stable identity and
    execution integrity. A snapshot: the middle three. A result that is missing
    or of another type is an error, never a failed gate."""
    kinds = _TARGET_GATES if target else _SNAPSHOT_GATES
    if not isinstance(row, dict) or set(row) != set(kinds) or any(type(row[k]) is not t for k, t in kinds.items()):
        raise ValueError(f"gates.{book} does not state exactly {sorted(kinds)}")
    decided, scheduled = row["slots_decided"], row["slots_scheduled"]
    if not 0 <= decided <= scheduled or scheduled == 0 or row.get("validated_sessions", 0) < 0:
        raise ValueError(f"gates.{book} holds an impossible count")
    return (100 * decided >= 80 * scheduled and row["book_uncorrupted"] and row["identity_stable"]
            and (not target or (row["validated_sessions"] >= GO_MIN_SESSIONS and row["execution_integrity"])))


def go_gates_lineup(gates: Any, block: dict[str, Any]) -> list[str]:
    """The lineup the gate results give: each arm's target if it passed, else its
    fallback if that passed, else nothing. All nine books' results are required,
    whether or not a fallback is needed (H-RES-152 section 2). The Google arm's
    target, cb_argon, has already failed identity: its one book is a snapshot."""
    arms = arm_books(block)
    if not isinstance(gates, dict) or set(gates) != {b for arm in arms for b in arm}:
        raise ValueError(f"gates does not state every book's results: {[b for arm in arms for b in arm]}")
    passed = {b: _gates_pass(b, gates[b], b in block["fallbacks"]) for arm in arms for b in arm}
    return [next(b for b in arm if passed[b]) for arm in arms if any(passed[b] for b in arm)]


def _enough_arms(named: list[str]) -> None:
    if len(named) < GO_MIN_ARMS:
        raise ValueError(f"{len(named)} arms: a Go with fewer than {GO_MIN_ARMS} needs a Research ruling "
                         f"and an amendment row first (H-RES-152 section 1.3)")


def go_agreed(named: Any, gates: Any, block: dict[str, Any]) -> None:
    """Raise unless `named` is the lineup the gates give, and long enough."""
    derived = go_gates_lineup(gates, block)
    if named != derived:
        raise ValueError(f"cohort {named} is not what the gate results give: {derived}")
    _enough_arms(derived)


def _go_cohort(block: dict[str, Any], record: dict[str, Any],
               settings: dict[str, Any]) -> list[str]:
    """The live lineup: the one the Go record names, which must be the one its own
    gate results give (H-RES-152 section 1.1)."""
    named = record["cohort"]
    go_agreed(named, record["gates"], block)
    for k in named:
        cfg = (settings.get("models") or {}).get(k) or {}
        # A fallback ends at this slot unless the Go chooses it. No other end is allowed.
        end = block["from_slot"] if k in block["fallbacks"].values() else None
        if not cfg.get("enabled") or cfg.get("ends_at_slot") != end:
            raise ValueError(f"cohort names {k}, which is not enabled or has another end")
    return named


def go_lineup(choices: str, settings: dict[str, Any]) -> list[str]:
    """The lineup from one choice for each arm, in order, comma-separated: a book
    of that arm or "excluded". For the scripts; the run reads the Go record."""
    arms = arm_books(settings["go_live"])
    picked = [c.strip() for c in choices.split(",")]
    if len(picked) != len(arms) or any(c != EXCLUDED and c not in arm for c, arm in zip(picked, arms)):
        raise ValueError(f"lineup {choices!r} is not one choice for each arm, in order: "
                         + ", ".join("|".join((*arm, EXCLUDED)) for arm in arms))
    named = [c for c in picked if c != EXCLUDED]
    _enough_arms(named)
    return named


def barrier_seats(settings: dict[str, Any]) -> dict[str, str]:
    """{fallback: its target} for the fallbacks that are live: each takes its
    target's place in the barrier's rotation (H-RES-152 section 1.4 item 3).
    Empty on paper, and with every target in."""
    if settings.get("mode") != "live":
        return {}
    live = live_cohort_keys(settings)
    return {f: t for t, f in ((settings.get("go_live") or {}).get("fallbacks") or {}).items() if f in live}


def go_idle_cash(stated: Any, books: int, settings: dict[str, Any]) -> float:
    """The idle cash a Go record states, in dollars (H-RES-151 section 2).

    Idle cash is the capital of a book the Go left out, still in the account. No
    book owns it or can trade it; it is not reserve, and it is in no return
    denominator. The record states it: for each arm left out, its registered
    capital, or nothing if the account was never funded for it. So "0.00" with
    five books, and "0.00", "2000.00" or "4000.00" with three. Anything else is
    refused."""
    left_out = len(settings["go_live"]["cohort"]) - books
    accepted = [f"{n * starting_capital(settings, 'live'):.2f}" for n in range(left_out + 1)]
    if not isinstance(stated, str) or stated not in accepted:
        raise ValueError(f"idle_cash_usd {stated!r} with {books} books is none of {accepted}")
    return float(stated)


def idle_cash(settings: dict[str, Any]) -> float:
    """What the Go record stated, in live mode; 0 otherwise."""
    return float((settings.get("capital_structure") or {}).get("idle_cash_usd", 0.0))


def _apply_go_live(settings: dict[str, Any], at: datetime) -> dict[str, Any]:
    """`settings` as they stand for a run that started at `at`."""
    block = settings.get("go_live")
    if block is None:
        return settings
    status: dict[str, Any] = {"live": False, "problem": None, "slot": slot_label(at)}
    try:
        block = {k: v for k, v in block.items() if not k.startswith("_")}
        if set(block) != _GO_LIVE_BLOCK_KEYS or not _SLOT_RE.fullmatch(str(block["from_slot"])):
            raise ValueError("settings.go_live is malformed")
        if status["slot"] < block["from_slot"]:
            return settings
        if not GO_LIVE_RECORD.exists():
            settings["_go_live"] = status
            return settings
        record = json.loads(GO_LIVE_RECORD.read_text(encoding="utf-8"))
        if not isinstance(record, dict) or not _GO_RECORD_KEYS <= set(record) <= _GO_RECORD_KEYS | {"cohort"}:
            raise ValueError("the Go record does not hold exactly the registered fields")
        if record["decision"] != "GO" or record["from_slot"] != block["from_slot"]:
            raise ValueError("the Go record is not a GO for this slot")
        if not (str(record["authority"]).strip() and date.fromisoformat(record["decided_on"])):
            raise ValueError("the Go record names no authority")
        if not ((settings.get("venue_account") or {}).get("live") or {}).get("since"):
            raise ValueError("venue_account.live.since is not set: the live account would go unchecked")
        cohort = _go_cohort(block, record, settings)
        idle = go_idle_cash(record["idle_cash_usd"], len(cohort), settings)
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as e:
        status["problem"] = f"{type(e).__name__}: {e}"
        settings["_go_live"] = status
        return settings
    settings["mode"] = "live"
    settings["phase"] = block["phase"]
    settings["capital_structure"]["live_cohort_keys"] = cohort
    settings["capital_structure"]["live_cohort_book_count"] = len(cohort)
    settings["capital_structure"]["idle_cash_usd"] = idle
    for k in cohort:
        settings["models"][k]["cohort"] = "refreshed"      # one peer group: the live arms
        # A chosen fallback goes on, as a fresh live book: its December series was
        # closed and archived by the transition, and the epoch guard refuses the old one.
        settings["models"][k].pop("ends_at_slot", None)
    for k in block["cohort"]:
        if k not in cohort:
            # Ended, not disabled: its record stays in every past window.
            settings["models"][k]["ends_at_slot"] = block["from_slot"]
    settings["_go_live"] = status | {"live": True, "record": record, "cohort": cohort}
    return settings


def load_settings() -> dict[str, Any]:
    """config/settings.json as it stands for this process's run (see go-live above)."""
    with open(CONFIG_DIR / "settings.json", "r", encoding="utf-8") as f:
        settings = json.load(f)
    return _apply_go_live(settings, run_instant())


class PendingCapitalError(RuntimeError):
    """A book's starting capital has not been confirmed for this mode.

    Deliberately fatal. The alternative — a silent fallback to some default —
    is the failure class that produced the builder's hard-coded regime labels:
    a stale default that reads as a real value and is only caught by someone
    noticing the number is wrong. The validation books (November 2026; October before the
    2026-09-30 boundary move) must size at the scale Phase B actually runs, so an unconfirmed figure has to stop the run
    rather than quietly seed six books at the wrong capital.
    """


def starting_capital(settings: dict[str, Any] | None = None,
                     mode: str | None = None) -> float:
    """Per-book starting capital for `mode`, or raise if it is unconfirmed.

    Every consumer of `starting_capital` routes through here so the
    pending-confirmation guard cannot be bypassed by one call site that still
    does its own `.get(mode, 100_000.0)`.
    """
    settings = settings if settings is not None else load_settings()
    mode = mode or settings.get("mode", "paper")
    caps = settings.get("starting_capital", {}) or {}
    pending = set(caps.get("_pending_confirmation") or [])
    value = caps.get(mode)
    if mode in pending or value is None:
        raise PendingCapitalError(
            f"starting_capital for mode {mode!r} is PENDING CAPITAL CONFIRMATION. "
            f"The registered per-book figure has not been confirmed by the PI, "
            f"and books must not incept at an unconfirmed scale. Set "
            f"config/settings.json -> starting_capital.{mode} and remove {mode!r} "
            f"from _pending_confirmation once the hub confirms the number.")
    return float(value)


# Plumbing (f), hub H-OPS-37 Batch 4 (c). The registered Phase B book capital
# (BOOK_CAPITAL_PHASE_B, $2,000, landed c693b91d) is the broker_paper figure of
# starting_capital; it is read from there, through the guard, so there is one
# number. A book whose settings carry
#   "inception_capital": "registered_book_capital"
# incepts at it even on internal paper: the five snapshot books' fresh
# internal-paper books at the 2026-12-05/06 handover, and the refreshed arms'
# shakedown books from 2026-12-01 (cohort_refresh_ruling.md section 3 item 8
# and section 4 item 4: "at the registered Phase B book capital"). Without the
# key, a book incepts at starting_capital(its mode), as before: DeepSeek's
# paper book stays $100,000.
REGISTERED_BOOK_CAPITAL_MODE = "broker_paper"
INCEPTION_CAPITAL_BASES = ("registered_book_capital",)


def registered_book_capital(settings: dict[str, Any] | None = None) -> float:
    """The registered Phase B per-book capital, through the pending guard."""
    return starting_capital(settings, REGISTERED_BOOK_CAPITAL_MODE)


def book_inception_capital(model_key: str, settings: dict[str, Any] | None = None,
                           mode: str | None = None) -> float:
    """The capital `model_key`'s book incepts at.

    `models.<key>.inception_capital` absent: starting_capital(mode), the
    behaviour every book had before. "registered_book_capital": the registered
    Phase B book capital whatever the mode. Any other value raises: a typo must
    not fall back to a $100,000 paper book."""
    settings = settings if settings is not None else load_settings()
    mode = mode or effective_mode(model_key, settings)
    basis = ((settings.get("models") or {}).get(model_key) or {}).get("inception_capital")
    if basis is None:
        return starting_capital(settings, mode)
    if basis == "registered_book_capital":
        return registered_book_capital(settings)
    raise ValueError(f"models.{model_key}.inception_capital is {basis!r}; "
                     f"expected one of {INCEPTION_CAPITAL_BASES} or absent")


class PendingCohortError(RuntimeError):
    """The live cohort's composition has not been confirmed.

    Sibling of `PendingCapitalError`, and fatal for the same reason.

    History, because it is the argument for keeping this guard rather than
    retiring it now that a cohort is named. The 2026-09-11 ruling fixed the
    live cohort at FIVE books without naming them, and five was not derivable
    from tracked content: `config/settings.json` enables six models and the
    registered account structure in `docs/prereg/tier2_novel_sections.md` is a
    six-book structure throughout. The obvious derivation — "the five
    core-cohort books" — would have been WRONG: the 2026-09-14 ruling excludes
    `deepseek` and funds `claude_opus`, which is the expansion book. An
    invented default would have read as a confirmed registration decision and
    been wrong on the merits, which is exactly the failure shape this raises
    to prevent.
    """


def reserve_master(settings: dict[str, Any] | None = None) -> float:
    """Master-level USD reserve, held for fees and settlement rounding.

    **This is ADDITIONAL to the registered capital base and must never enter a
    return denominator.** Five books x $2,000 is the registered base of
    $10,000; the $500 reserve brings committed exposure to $10,500, and a
    return computed on $10,500 would be wrong. `registered_capital_base()`
    deliberately does not call this function — that omission is the invariant,
    not an oversight.
    """
    settings = settings if settings is not None else load_settings()
    structure = settings.get("capital_structure", {}) or {}
    return float(structure.get("reserve_master_usd", 0.0))


def live_cohort_book_count(settings: dict[str, Any] | None = None) -> int:
    """Number of books funded in the live cohort (hub ruling 2026-09-11: five).

    The count is confirmed; the composition is not — see `live_cohort_keys`.
    """
    settings = settings if settings is not None else load_settings()
    structure = settings.get("capital_structure", {}) or {}
    count = structure.get("live_cohort_book_count")
    if count is None:
        raise PendingCohortError(
            "capital_structure.live_cohort_book_count is not set; the registered "
            "capital base cannot be computed without it.")
    return int(count)


def live_cohort_keys(settings: dict[str, Any] | None = None) -> list[str]:
    """The model keys funded in the live cohort, or raise if unconfirmed.

    Raises `PendingCohortError` while `capital_structure.live_cohort_keys` is
    null, and also if a named list disagrees with the registered count — a
    composition that does not match the number the capital base was computed
    from is a reconciliation failure, not a rounding detail.
    """
    settings = settings if settings is not None else load_settings()
    structure = settings.get("capital_structure", {}) or {}
    keys = structure.get("live_cohort_keys")
    if not keys:
        raise PendingCohortError(
            "capital_structure.live_cohort_keys is PENDING COHORT CONFIRMATION. "
            f"The registered book count is {live_cohort_book_count(settings)}, but the "
            "books are not named, and the composition is not derivable from the "
            "`cohort` tags in settings.json -- the ruled Phase B cohort is not the "
            "core cohort. Name them in config/settings.json -> "
            "capital_structure.live_cohort_keys.")
    keys = list(keys)
    expected = live_cohort_book_count(settings)
    if len(keys) != expected:
        raise PendingCohortError(
            f"capital_structure.live_cohort_keys names {len(keys)} books but "
            f"live_cohort_book_count is {expected}; the registered capital base is "
            "computed from the count, so the two must agree.")
    unknown = [k for k in keys if k not in (settings.get("models") or {})]
    if unknown:
        raise PendingCohortError(
            f"capital_structure.live_cohort_keys names unknown model keys: {unknown}")
    return keys


# Execution modes in which a real venue is contacted. Mirrors
# src/execution/broker.BROKER_MODES; duplicated as a literal because broker.py
# imports this module.
_VENUE_MODES = frozenset({"broker_paper", "live"})

# Book keys of the five refreshed confirmatory arms (cohort_refresh_ruling.md
# rev. 2), fixed by the hub on 2026-11-21. A book key names the state file, the
# decision log and every per-book glob, so no key may be a prefix of another:
# the proposed claude_opus_5_5 / grok_4_7 began with existing keys, the shape
# of the April 2026 state-file commingling. Not wired to any book here; the
# December plumbing adds them to the configuration.
REFRESHED_BOOK_KEYS: dict[str, str] = {
    "cb_sonnet": "claude-sonnet-5-5",
    "cb_opus": "claude-opus-5-5",
    "cb_astra": "gpt-6-astra",
    "cb_grok": "grok-4.7",
    "cb_argon": "gemini-4-argon",
}


def effective_mode(model_key: str, settings: dict[str, Any] | None = None) -> str:
    """The execution mode `model_key`'s book actually runs under.

    The lab-wide `mode` unless it is a venue mode AND the book is outside the
    live cohort, in which case the book runs on the simulator: "paper".
    Hub ruling 2026-09-11 (restated 2026-10-05): DeepSeek is exploratory-only
    and paper-only, so it must never submit a venue order, join the cross-book
    barrier's expected set, or count toward the reconciliation sum. Every
    consumer that asks "which mode is this book in" routes through here so the
    executor, the inception-epoch guard, the logged execution_mode and the
    reconciliation set cannot disagree.

    In `paper` mode this is the identity, so Phase A behavior is unchanged.
    `live_cohort_keys` raises PendingCohortError on a misconfigured cohort;
    that is deliberate (fail loud, never fall back to routing everyone).
    """
    settings = settings if settings is not None else load_settings()
    mode = settings.get("mode", "paper")
    if mode not in _VENUE_MODES:
        return mode
    return mode if model_key in live_cohort_keys(settings) else "paper"


def tick_deadline_seconds(settings: dict[str, Any] | None = None) -> float | None:
    """The decision deadline D in seconds from the pipeline's start, or None
    when no deadline is configured. A configured value must be a positive
    multiple of 30 (the formula rounds down to 30 s)."""
    settings = settings if settings is not None else load_settings()
    block = settings.get("tick_deadline")
    if not block:
        return None
    seconds = float(block["seconds"])
    if seconds <= 0 or seconds % 30:
        raise ValueError(f"tick_deadline.seconds must be a positive multiple of 30, got {seconds}")
    return seconds


# ---------------------------------------------------------------- December
# plumbing (a)/(c), cohort_refresh_ruling.md rev. 2 sections 3 and 4.
#
# Four settings govern a book, each read here and nowhere else:
#   models.<key>.active_from  ET date of the book's first session. Before it the
#       book is not run, valued, reconciled, reported or watched: it does not
#       exist yet. The refreshed arms' shakedown starts 2026-12-01 (section 3
#       item 8). Absent: active whenever enabled (every pre-December book).
#   models.<key>.public_from  ISO instant from which the book may appear on a
#       public surface (dashboard, leaderboard, daily report). Hub H-OPS-07
#       ruling 1: no cb_* book is public before the open of 2026-12-07; the
#       shakedown books never are. Absent: public whenever active.
#   models.<key>.ends_at_slot  the first slot the book is absent from (hub
#       H-OPS-210/237: the four fallbacks and cb_argon, 2027-01-04T09:30). In
#       live mode a fallback the Go record chose has no end, and a target it did
#       not choose ends at that slot (hub H-OPS-248).
#   handover.date             ET date from which the snapshots and DeepSeek
#       come under the tick deadline D and the finish-reason rule (H-OPS-14),
#       as the refreshed arms are from their first session. The venue cohort
#       itself moves by the transition script (capital_structure.
#       live_cohort_keys), which archives the state files the epoch guard
#       would otherwise refuse; this date only switches the call rules.
EASTERN = ZoneInfo("America/New_York")


def _et_date(on: datetime | date | None) -> date:
    if isinstance(on, date) and not isinstance(on, datetime):
        return on
    now = on or datetime.now(EASTERN)
    now = now.replace(tzinfo=EASTERN) if now.tzinfo is None else now.astimezone(EASTERN)
    return now.date()


def _model_cfg(model_key: str, settings: dict[str, Any]) -> dict[str, Any]:
    return (settings.get("models") or {}).get(model_key) or {}


def book_active_from(model_key: str, settings: dict[str, Any] | None = None) -> date | None:
    """The book's first session date (models.<key>.active_from), or None."""
    settings = settings if settings is not None else load_settings()
    raw = _model_cfg(model_key, settings).get("active_from")
    return date.fromisoformat(raw) if raw else None


def book_ended(model_key: str, settings: dict[str, Any] | None = None,
               on: datetime | date | None = None) -> bool:
    """True once `on` (default: now) is at or after the book's end,
    models.<key>.ends_at_slot. The end is a slot, never a clock time: the book
    runs through every slot and end-of-day pass before it and is absent from it.
    A date without a time is read as that day's first slot."""
    settings = settings if settings is not None else load_settings()
    end = _model_cfg(model_key, settings).get("ends_at_slot")
    if end is None:
        return False
    if not _SLOT_RE.fullmatch(str(end)):
        raise ValueError(f"models.{model_key}.ends_at_slot is {end!r}, not a slot (YYYY-MM-DDTHH:MM)")
    if isinstance(on, date) and not isinstance(on, datetime):
        return f"{on.isoformat()}T09:30" >= end
    return slot_label(on or datetime.now(EASTERN)) >= end


def book_active(model_key: str, settings: dict[str, Any] | None = None,
                on: datetime | date | None = None) -> bool:
    """True if `model_key` is enabled, its first session (active_from) is on or
    before the ET date of `on` (default: now), and it has not ended."""
    settings = settings if settings is not None else load_settings()
    cfg = _model_cfg(model_key, settings)
    if not cfg.get("enabled", True) or book_ended(model_key, settings, on):
        return False
    start = book_active_from(model_key, settings)
    return start is None or _et_date(on) >= start


def active_model_keys(settings: dict[str, Any] | None = None,
                      on: datetime | date | None = None) -> list[str]:
    """Every active book on the ET date of `on`, in settings order. The one
    answer to "which books run today": the pipeline, the EOD sweep, the slot
    watch and the reports all read it, so a book cannot be run but unwatched."""
    settings = settings if settings is not None else load_settings()
    return [k for k in (settings.get("models") or {}) if book_active(k, settings, on)]


def book_public(model_key: str, settings: dict[str, Any] | None = None,
                at: datetime | None = None) -> bool:
    """True if `model_key` may appear on a public surface at `at` (default
    now): active, and at or after models.<key>.public_from when set."""
    settings = settings if settings is not None else load_settings()
    at = at or datetime.now(EASTERN)
    at = at.replace(tzinfo=EASTERN) if at.tzinfo is None else at
    if not book_active(model_key, settings, at):
        return False
    raw = _model_cfg(model_key, settings).get("public_from")
    if not raw:
        return True
    start = datetime.fromisoformat(raw)
    if start.tzinfo is None:
        raise ValueError(f"models.{model_key}.public_from must carry a UTC offset, got {raw!r}")
    return at >= start


def public_model_keys(settings: dict[str, Any] | None = None,
                      at: datetime | None = None) -> list[str]:
    """Every book a public surface may show at `at`, in settings order."""
    settings = settings if settings is not None else load_settings()
    return [k for k in (settings.get("models") or {}) if book_public(k, settings, at)]


def book_public_from(model_key: str, settings: dict[str, Any] | None = None) -> datetime | None:
    """models.<key>.public_from as an aware instant, or None when the book has
    no shakedown (public from its first session)."""
    settings = settings if settings is not None else load_settings()
    raw = _model_cfg(model_key, settings).get("public_from")
    if not raw:
        return None
    start = datetime.fromisoformat(raw)
    if start.tzinfo is None:
        raise ValueError(f"models.{model_key}.public_from must carry a UTC offset, got {raw!r}")
    return start


def window_public_keys(settings: dict[str, Any], window_end: date) -> list[str]:
    """The books a period publication (the monthly layer and report) may show:
    those public at the window's last close (16:00 ET of `window_end`).
    Deterministic in the window, never the build's wall clock, so the November
    report built on 12-01 does not list the books that start that day (hub
    H-OPS-44: the shakedown exclusion binds builder payloads too)."""
    close = datetime(window_end.year, window_end.month, window_end.day, 16, 0, tzinfo=EASTERN)
    return public_model_keys(settings, close)


def public_date_floor(model_key: str, settings: dict[str, Any] | None = None) -> str | None:
    """The first ET date (YYYY-MM-DD) whose rows a public surface may show for
    `model_key`, or None when unrestricted. Records, trades and EOD rows dated
    before it are the shakedown and are filtered out (H-OPS-07 ruling 1,
    H-OPS-44)."""
    start = book_public_from(model_key, settings)
    return start.astimezone(EASTERN).date().isoformat() if start else None


def handover_date(settings: dict[str, Any] | None = None) -> date | None:
    settings = settings if settings is not None else load_settings()
    raw = (settings.get("handover") or {}).get("date")
    return date.fromisoformat(raw) if raw else None


def handover_rules_apply(settings: dict[str, Any] | None = None,
                         on: datetime | date | None = None) -> bool:
    """True from handover.date (ET): the snapshots and DeepSeek then run under
    the tick deadline and the finish-reason rule (hub H-OPS-14)."""
    settings = settings if settings is not None else load_settings()
    start = handover_date(settings)
    return start is not None and _et_date(on) >= start


def venue_book_keys(enabled_keys: list[str],
                    settings: dict[str, Any] | None = None) -> list[str]:
    """The enabled books that trade on the venue (order preserved). Empty
    outside a venue mode. This is the set the cross-book barrier waits for and
    the set level-2 reconciliation sums over."""
    settings = settings if settings is not None else load_settings()
    return [k for k in enabled_keys
            if effective_mode(k, settings) in _VENUE_MODES]


def account_book_keys(settings: dict[str, Any] | None = None,
                      on: datetime | date | None = None) -> list[str]:
    """Every book whose cash and positions are in the venue account at `on`: the
    set that must be summed to compare the books with the account.

    Wider than venue_book_keys(active books), which says who trades: a venue book
    that has ended still owns what it holds there, and so does one (V) left out
    of the tick. Leaving either out of the sum makes its cash and positions look
    unexplained, and halts every venue book."""
    settings = settings if settings is not None else load_settings()
    if settings.get("mode", "paper") not in _VENUE_MODES:
        return []
    return [k for k in live_cohort_keys(settings)
            if book_active(k, settings, on) or book_ended(k, settings, on)]


def registered_capital_base(settings: dict[str, Any] | None = None,
                            mode: str | None = None) -> float:
    """Total registered capital for `mode` — the ONLY valid return denominator.

    `live_cohort_book_count` x `starting_capital(mode)`. For Phase B live that
    is 5 x $2,000 = $10,000. `reserve_master()` is excluded by construction.
    """
    settings = settings if settings is not None else load_settings()
    return live_cohort_book_count(settings) * starting_capital(settings, mode)


class PendingReconciliationBaselineError(RuntimeError):
    """The venue account's unallocated-cash baseline is not confirmed.

    Fatal for the same reason as `PendingCapitalError`: level-2 reconciliation
    compares the sum of book cash against the venue's cash, and the two differ
    by whatever the account holds that no book owns. Comparing against an
    invented baseline would either raise a G-BOOK event on every cycle or,
    worse, be tuned until it stopped -- a check that reports success over a
    condition it does not measure.
    """


def reconciliation_params(settings: dict[str, Any] | None = None,
                          mode: str | None = None) -> dict[str, float]:
    """Level-2 reconciliation parameters for `mode`.

    Returns `cash_tolerance_usd`, `position_tolerance_usd` and
    `unallocated_cash_usd`. For `live` the
    unallocated cash is `reserve_master()` by construction, and a four-book Go
    adds `idle_cash_usd` as a term of its own; for `broker_paper`
    it must be set explicitly in `reconciliation.unallocated_cash_usd`, else
    `PendingReconciliationBaselineError`.
    """
    settings = settings if settings is not None else load_settings()
    mode = mode or settings.get("mode", "paper")
    rec = settings.get("reconciliation", {}) or {}
    if "cash_tolerance_usd" not in rec:
        raise PendingReconciliationBaselineError(
            "reconciliation.cash_tolerance_usd is not set in config/settings.json")
    if "position_tolerance_usd" not in rec:
        raise PendingReconciliationBaselineError(
            "reconciliation.position_tolerance_usd is not set in config/settings.json")
    idle = 0.0
    if mode == "live":
        unallocated = reserve_master(settings)
        idle = idle_cash(settings)
    else:
        configured = (rec.get("unallocated_cash_usd") or {}).get(mode)
        if configured is None:
            raise PendingReconciliationBaselineError(
                f"reconciliation.unallocated_cash_usd.{mode} is not set. Read the "
                f"venue account's funded cash balance off the broker dashboard, "
                f"subtract the sum of enabled books' starting_capital, and record "
                f"the difference in config/settings.json.")
        unallocated = float(configured)
    return {"cash_tolerance_usd": float(rec["cash_tolerance_usd"]),
            "position_tolerance_usd": float(rec["position_tolerance_usd"]),
            "unallocated_cash_usd": float(unallocated)} | ({"idle_cash_usd": idle} if idle else {})


def book_aggregate_bound_usd(settings: dict[str, Any] | None = None) -> float:
    """The per-book level-1 aggregate alert bound, in dollars.

    `reconciliation.book_aggregate_bound_pct` of the registered per-book capital.
    Every book uses this one figure, DeepSeek included, because the bound is tied
    to the registered capital and not to each book's own size.
    """
    settings = settings if settings is not None else load_settings()
    rec = settings.get("reconciliation", {}) or {}
    if "book_aggregate_bound_pct" not in rec:
        raise PendingReconciliationBaselineError(
            "reconciliation.book_aggregate_bound_pct is not set in config/settings.json")
    return float(rec["book_aggregate_bound_pct"]) * starting_capital(settings)


def load_universe() -> dict[str, Any]:
    with open(CONFIG_DIR / "universe.json", "r", encoding="utf-8") as f:
        return json.load(f)


def universe_symbols() -> list[str]:
    return [t["symbol"] for t in load_universe()["tickers"]]


def get_env(name: str, default: str | None = None, required: bool = False) -> str | None:
    val = os.getenv(name, default)
    if required and not val:
        raise RuntimeError(f"Required env var {name} is not set")
    return val


def force_utf8_console() -> None:
    """Force stdout/stderr to UTF-8 so console logs render Unicode glyphs.

    On Windows, when stdout/stderr aren't an interactive console — piped,
    captured by CI, or redirected to a file — Python falls back to the locale
    code page (typically cp1252), which can't encode the em-dashes, arrows, and
    middots we log; they get mangled to '?' or '\\uXXXX'. We reconfigure the
    existing stream objects in place, so any logging handler already holding a
    reference to sys.stderr keeps working with the new encoding. Idempotent, and
    a no-op on streams that don't support reconfigure (None under pythonw, a
    captured StringIO in tests, an already-detached stream).
    """
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is None:
            continue
        try:
            reconfigure(encoding="utf-8")
        except (ValueError, OSError):
            # Stream closed or otherwise unreconfigurable — leave it as-is.
            pass


def configure_logging(level: int = logging.INFO) -> logging.Logger:
    """Configure root logger once. Returns the project logger."""
    global _LOG_CONFIGURED
    if not _LOG_CONFIGURED:
        force_utf8_console()  # before the StreamHandler grabs sys.stderr
        ensure_dirs()
        log_file = LOGS_DIR / "pipeline.log"
        handlers = [
            logging.StreamHandler(),
            logging.FileHandler(log_file, encoding="utf-8"),
        ]
        logging.basicConfig(
            level=level,
            format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
            handlers=handlers,
        )
        _LOG_CONFIGURED = True
    return logging.getLogger("llmlab")
