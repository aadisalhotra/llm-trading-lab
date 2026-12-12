"""Epoch keys: one book's records and closes confined to one epoch.

Registered at the 2026-11-06 cutover (ledger operational_events.2026-11
[paper_epoch_closure_and_broker_paper_cutover], registered.epoch_reanchor): every
equity and cumulative-return series re-anchors at its epoch's inception, and no
surface computes a return across an epoch boundary. A book key names a book
across all its epochs (`claude` traded a $100,000 paper book from 2026-04-09, a
$2,000 broker-paper book from 2026-11-06 and a $2,000 internal-paper book from
2026-12-07), so a reader handed a book key sees every epoch at once. An epoch
key names one of them:

    claude@2026-11-06..2026-12-04      a closed epoch
    claude@2026-12-07..                an epoch open at the reader's cut-off

The two shared readers, src.analytics.performance.load_performance_history (and
so load_eod_history) and src.analytics.research_metrics.load_decision_records,
resolve an epoch key to its book's file and keep only the rows dated inside the
epoch. Everything computed from those readers on an epoch key (daily returns, the
RQ replays, the behavioural features) therefore starts at the epoch's inception.
Production book keys never contain "@", so no production read changes.

Used by the monthly builder (scripts/build_monthly_data_layer.py) from the
November 2026 layer, under Reports' spec in hub H-OPS-100 and
epoch_label_wording_2026-12-10.md section 3.
"""
from __future__ import annotations

from typing import NamedTuple

SEPARATOR = "@"
RANGE = ".."


class EpochKey(NamedTuple):
    book: str
    start: str           # YYYY-MM-DD, first session of the epoch
    end: str | None      # YYYY-MM-DD, last session; None while open


def make_epoch_key(book: str, start: str, end: str | None) -> str:
    if SEPARATOR in book or not start:
        raise ValueError(f"not a book key / start: {book!r} {start!r}")
    return f"{book}{SEPARATOR}{start}{RANGE}{end or ''}"


def parse_epoch_key(key: str) -> EpochKey | None:
    """The epoch a key names, or None for a plain book key. Raises on a
    malformed epoch key: a typo must not read as a whole book."""
    if SEPARATOR not in key:
        return None
    book, _, span = key.partition(SEPARATOR)
    start, sep, end = span.partition(RANGE)
    if not book or not start or not sep or (end and end < start):
        raise ValueError(f"malformed epoch key: {key!r}")
    return EpochKey(book, start, end or None)


def book_of(key: str) -> str:
    """The book a key reads from: the key itself, or an epoch key's book."""
    ek = parse_epoch_key(key)
    return ek.book if ek else key


def in_epoch(date_str: str, key: str) -> bool:
    """True when `date_str` (YYYY-MM-DD) lies inside the epoch `key` names;
    always True for a plain book key."""
    ek = parse_epoch_key(key)
    if ek is None:
        return True
    d = str(date_str)[:10]
    return bool(d) and d >= ek.start and (ek.end is None or d <= ek.end)
