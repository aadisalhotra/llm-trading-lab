"""The monthly builder's epochs, groups, labels, rank groups and SPY anchors.

Reports' spec for the builder (hub H-OPS-100), with Research's
epoch_label_wording_2026-12-10.md section 3 (hub H-OPS-102) and its dated
amendment epoch_label_wording_amendment_2026-12-10.md (hub H-OPS-105):

* per-book epoch segmentation read from the integrity ledger's closure and
  inception entries, never from a constant date in code;
* each epoch's inception capital from starting_capital for the epoch's mode
  (config_loader), never the builder's INCEPTION_CAPITAL;
* a builder-side role mapping, not models.*.cohort;
* rank groups by role, epoch and book size: the confirmatory arms' venue epoch
  from 2026-12-07 and the registered fallbacks' paper epoch from 2026-12-07 are
  ranked; DeepSeek, the snapshots' venue epoch and the pilot paper epoch are not;
* labels verbatim: the amendment's section 2 for open epochs, the original
  file's section 2 for closed ones.

Sources, all read by code:
  ledger operational_events.2026-11[paper_epoch_closure_and_broker_paper_cutover]
      the pilot paper epoch's final session and the venue epoch's first, and
      the books that crossed it (series_closure.books);
  ledger operational_events.2026-12[venue_path_handover_2026_12_06]
      the venue epoch's final session, the fresh books' first session, each
      book's mode after it (verify_after.epochs) and the venue books;
  ledger spy_benchmark_anchor and operational_events.2026-12[spy_epoch_anchors_2026_12_11]
      the SPY anchor of each epoch start;
  config/settings.json experiment_start_date and starting_capital.
Each epoch is cross-checked against the book's archived or current state file
(inception_date, inception_value, inception_epoch); a mismatch raises.

An epoch is CLOSED when the ledger records its final session, and its label
then carries both dates; otherwise it is open and its label reads "from <start>".
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]

# ------------------------------------------------------------- roles (builder-side)
# Who each book is, for the monthly layer (H-OPS-100: not models.*.cohort, which
# is a pipeline field). Verified against the ledger in book_epochs().
CONFIRMATORY_ARMS = ("cb_sonnet", "cb_opus", "cb_astra", "cb_grok", "cb_argon")
SNAPSHOTS = ("claude", "claude_opus", "gpt", "gemini", "grok")
EXPLORATORY_ARMS = ("deepseek",)

GROUP_CONFIRMATORY = "Confirmatory arms"
GROUP_FALLBACK = "Registered fallbacks"
GROUP_PILOT = "Pilot arms"
GROUP_EXPLORATORY = "Exploratory arm"

VENUE_INTERNAL = "internal paper"
VENUE_BROKER = "broker paper"
VENUE_LIVE = "live"
MODE_VENUE = {"paper": VENUE_INTERNAL, "broker_paper": VENUE_BROKER, "live": VENUE_LIVE}

# ------------------------------------------------------------- labels, verbatim
# Closed epochs: epoch_label_wording_2026-12-10.md section 2. Open epochs:
# epoch_label_wording_amendment_2026-12-10.md section 2. tests/test_monthly_epochs.py
# asserts each string occurs in its file byte for byte.
_D = "—"
LABELS: dict[tuple[str, str, str], str] = {
    # (group, period, "open" | "closed")
    (GROUP_CONFIRMATORY, "validation month", "open"):
        f"Confirmatory arms {_D} validation month, broker paper, $2,000 per book, from 2026-12-07 "
        "(not confirmatory data)",
    (GROUP_CONFIRMATORY, "validation month", "closed"):
        f"Confirmatory arms {_D} validation month, broker paper, $2,000 per book, 2026-12-07 to "
        "2026-12-31 (closed; not confirmatory data)",
    (GROUP_CONFIRMATORY, "live", "open"):
        f"Confirmatory arms {_D} live, $2,000 per book, from 2027-01-04 (confirmatory data)",
    (GROUP_FALLBACK, "validation month", "open"):
        f"Registered fallbacks {_D} validation month, internal paper, $2,000 per book, from "
        "2026-12-07 (not confirmatory data)",
    (GROUP_FALLBACK, "validation month", "closed"):
        f"Registered fallbacks {_D} validation month, internal paper, $2,000 per book, 2026-12-07 "
        "to 2026-12-31 (closed; not confirmatory data)",
    (GROUP_PILOT, "venue validation", "closed"):
        f"Pilot arms {_D} venue validation, broker paper, $2,000 per book, 2026-11-06 to "
        "2026-12-04 (closed; pilot data, exploratory)",
    (GROUP_PILOT, "pilot", "closed"):
        f"Pilot arms {_D} pilot, internal paper, $100,000 per book, 2026-04-09 to 2026-11-05 "
        "(closed; pilot data, exploratory)",
    (GROUP_EXPLORATORY, "exploratory", "open"):
        f"Exploratory arm {_D} internal paper, $100,000 book, from 2026-04-09 (exploratory data)",
}
LABEL_SOURCE = {
    "open": "docs/ops/research_rulings/epoch_label_wording_amendment_2026-12-10.md section 2",
    "closed": "docs/ops/research_rulings/epoch_label_wording_2026-12-10.md section 2",
}

RANKED_GROUPS = (GROUP_CONFIRMATORY, GROUP_FALLBACK)


@dataclass(frozen=True)
class Epoch:
    book: str
    group: str
    period: str
    venue: str
    mode: str
    capital: float
    start: str
    end: str | None              # final session, when the ledger records one

    @property
    def closed(self) -> bool:
        return self.end is not None

    @property
    def key(self) -> str:
        """The epoch key the shared readers resolve (src/analytics/epoch_keys.py)."""
        from src.analytics.epoch_keys import make_epoch_key
        return make_epoch_key(self.book, self.start, self.end)

    @property
    def label(self) -> str:
        state = "closed" if self.closed else "open"
        try:
            return LABELS[(self.group, self.period, state)]
        except KeyError:
            raise KeyError(f"no ruled label for {self.group} / {self.period} / {state} "
                           f"({self.book} from {self.start})") from None

    @property
    def rank_group(self) -> str | None:
        """Books ranked together: same role, same epoch, same book size. None:
        never ranked (DeepSeek, the pilot epochs)."""
        if self.group not in RANKED_GROUPS:
            return None
        return f"{self.group} | {self.venue} | {self.start} | ${self.capital:,.0f}"

    def overlaps(self, win_start: str, win_end: str) -> bool:
        return self.start <= win_end and (self.end is None or self.end >= win_start)


# ------------------------------------------------------------- ledger readers
def _event(ledger: dict[str, Any], month: str, event_id: str) -> dict[str, Any]:
    for e in (ledger.get("operational_events") or {}).get(month) or []:
        if e.get("id") == event_id:
            return e
    raise KeyError(f"ledger operational_events.{month}[{event_id}] not found")


_HANDOVER_DATES = re.compile(r"final session is (\d{4}-\d{2}-\d{2}); "
                             r"the fresh books' first session is (\d{4}-\d{2}-\d{2})")


def _state(path: Path) -> dict[str, Any] | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _check_state(ep: Epoch, path: Path) -> None:
    """The book's state file for this epoch must agree with the ledger."""
    st = _state(path)
    if st is None:
        raise ValueError(f"{ep.book}: no readable state file for the epoch from {ep.start}: {path}")
    got = (st.get("inception_date"), float(st.get("inception_value") or 0),
           st.get("inception_epoch") or "paper")
    if got != (ep.start, ep.capital, ep.mode):
        raise ValueError(f"{ep.book}: state {path} says {got}, the ledger says "
                         f"{(ep.start, ep.capital, ep.mode)}")


def book_epochs(ledger: dict[str, Any], settings: dict[str, Any],
                state_dir: Path | None = None) -> dict[str, list[Epoch]]:
    """Every public book's epochs, in time order, from the ledger."""
    from src.config_loader import registered_book_capital, starting_capital

    data = (state_dir or ROOT / "data")
    start = settings["experiment_start_date"]
    if ledger["spy_benchmark_anchor"]["date"] != start:
        raise ValueError("experiment_start_date differs from the ledger's inception anchor date")

    cut = _event(ledger, "2026-11", "paper_epoch_closure_and_broker_paper_cutover")
    paper_end = cut["boundary"]["final_paper_session"]
    venue_start = cut["boundary"]["first_effective_session"]
    pilots = tuple(cut["series_closure"]["books"])

    hand = _event(ledger, "2026-12", "venue_path_handover_2026_12_06")
    m = _HANDOVER_DATES.search(hand["endpoint_and_first_session"])
    if not m:
        raise ValueError("handover entry: final and first session dates not found")
    venue_end, fresh_start = m.groups()
    modes_after = hand["verify_after"]["epochs"]
    venue_books = tuple(hand["verify_after"]["venue_books"])

    if set(pilots) != set(SNAPSHOTS):
        raise ValueError(f"the cutover's books {pilots} are not the builder's snapshots")
    if set(venue_books) != set(CONFIRMATORY_ARMS):
        raise ValueError(f"the handover's venue books {venue_books} are not the confirmatory arms")
    if any(modes_after[b] != "paper" for b in SNAPSHOTS) or \
            any(modes_after[b] != "broker_paper" for b in CONFIRMATORY_ARMS):
        raise ValueError("handover verify_after.epochs disagrees with the roles")

    paper_cap = float(starting_capital(settings, "paper"))
    venue_cap = float(starting_capital(settings, "broker_paper"))
    # The snapshots' fresh internal-paper books incept at the registered book
    # capital (models.<key>.inception_capital "registered_book_capital").
    fallback_cap = float(registered_book_capital(settings))

    out: dict[str, list[Epoch]] = {}
    for b in SNAPSHOTS:
        out[b] = [
            Epoch(b, GROUP_PILOT, "pilot", VENUE_INTERNAL, "paper", paper_cap, start, paper_end),
            Epoch(b, GROUP_PILOT, "venue validation", VENUE_BROKER, "broker_paper", venue_cap,
                  venue_start, venue_end),
            Epoch(b, GROUP_FALLBACK, "validation month", VENUE_INTERNAL, "paper", fallback_cap,
                  fresh_start, None),
        ]
        _check_state(out[b][0], data / "state_archive" / f"paper_epoch_{paper_end}" / f"{b}.json")
        _check_state(out[b][1], data / "state_archive" / f"venue_epoch_{venue_end}" / f"{b}.json")
        _check_state(out[b][2], data / "state" / f"{b}.json")
    for b in CONFIRMATORY_ARMS:
        out[b] = [Epoch(b, GROUP_CONFIRMATORY, "validation month", VENUE_BROKER, "broker_paper",
                        venue_cap, fresh_start, None)]
        _check_state(out[b][0], data / "state" / f"{b}.json")
    for b in EXPLORATORY_ARMS:
        out[b] = [Epoch(b, GROUP_EXPLORATORY, "exploratory", VENUE_INTERNAL, "paper", paper_cap,
                        start, None)]
        _check_state(out[b][0], data / "state" / f"{b}.json")
    return out


def month_epochs(ledger: dict[str, Any], settings: dict[str, Any], books: list[str],
                 win_start: str, win_end: str, state_dir: Path | None = None) -> list[Epoch]:
    """The epochs of `books` that overlap the window, in book then time order.
    A book's epoch is shown only from its public date (the shakedown exclusion
    of H-OPS-44): the caller passes the window's public books."""
    epochs = book_epochs(ledger, settings, state_dir)
    missing = [b for b in books if b not in epochs]
    if missing:
        raise KeyError(f"books with no role in the builder's mapping: {missing}")
    return [e for b in books for e in epochs[b] if e.overlaps(win_start, win_end)]


def spy_anchors(ledger: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """The SPY anchor of each epoch start, from the ledger: the launch anchor
    (spy_benchmark_anchor) and the per-epoch anchors entry."""
    out = {ledger["spy_benchmark_anchor"]["date"]: {
        "benchmark_value": float(ledger["spy_benchmark_anchor"]["benchmark_value"]),
        "source": "ledger:spy_benchmark_anchor"}}
    entry = _event(ledger, "2026-12", "spy_epoch_anchors_2026_12_11")
    for name, v in entry.items():
        m = re.search(r"_(\d{4})_(\d{2})_(\d{2})$", name)
        if m and isinstance(v, dict) and "benchmark_value" in v:
            out[f"{m[1]}-{m[2]}-{m[3]}"] = {
                "benchmark_value": float(v["benchmark_value"]),
                "source": f"ledger:operational_events.2026-12[spy_epoch_anchors_2026_12_11].{name}"}
    return out
