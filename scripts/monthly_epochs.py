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
  operational_events.2026-12[spy_epoch_anchors_2026_12_11]
      the SPY anchor of the 2026-11-06 and 2026-12-07 epochs;
  the committed record (git history) for the 2026-04-09 epochs: each book's
      anchor is the benchmark_value at its first qualifying tick, proved from
      git by h_res_59_60_64_rulings_2026-12-12.md section 2.1's three proofs
      (replacing h_res_57_rulings_2026-12-11.md section 1 item 1;
      h_res_61_monthly_builder_rulings_2026-12-12.md sections 1 and 6). The
      ledger's spy_benchmark_anchor (680.40, withdrawn) is never used here;
  config/settings.json experiment_start_date and starting_capital.
Each epoch is cross-checked against the book's archived or current state file
(inception_date, inception_value, inception_epoch); a mismatch raises.

An epoch is CLOSED when the ledger records its final session, and its label
then carries both dates; otherwise it is open and its label reads "from <start>".
"""
from __future__ import annotations

import json
import re
import subprocess
from dataclasses import dataclass, replace
from datetime import datetime
from functools import lru_cache
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]

# ------------------------------------------------------------- roles (builder-side)
# Who each book is, for the monthly layer (H-OPS-100: not models.*.cohort, which
# is a pipeline field). Verified against the ledger in book_epochs().
CONFIRMATORY_ARMS = ("cb_sonnet", "cb_opus", "cb_astra", "cb_grok", "cb_argon")
SNAPSHOTS = ("claude", "claude_opus", "gpt", "gemini", "grok")
EXPLORATORY_ARMS = ("deepseek",)

# The go-live transition (scripts/golive_transition.py, its ENDPOINT) archives the
# December books' state files; data/state then holds the live books.
GO_LIVE_ENDPOINT = "2026-12-31"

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
    # Set by month_epochs: a pilot epoch is the month's current epoch, ranked
    # in that month's layer (h_res_59_60_64 section 4).
    current_in_month: bool = False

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
        never ranked (the Exploratory arm, DeepSeek), or a pilot epoch shown in a
        month that is not its own (h_res_59_60_64 section 4: within a month's
        own layer the pilot epoch is that month's current epoch and its arms are
        ranked; a closed pilot epoch shown beside current ones is not)."""
        if self.group in RANKED_GROUPS or (self.group == GROUP_PILOT and self.current_in_month):
            return f"{self.group} | {self.venue} | {self.start} | ${self.capital:,.0f}"
        return None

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


def _december_state(data: Path, ep: Epoch) -> Path:
    """Where a December book's state file is: archived once the go-live transition
    has run, else current. The archive's folders are that script's: the venue
    books in venue_epoch_<endpoint>, the internal-paper books in paper_epoch_<endpoint>."""
    folder = f"{'venue' if ep.mode == 'broker_paper' else 'paper'}_epoch_{GO_LIVE_ENDPOINT}"
    archived = data / "state_archive" / folder / f"{ep.book}.json"
    return archived if archived.exists() else data / "state" / f"{ep.book}.json"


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
        _check_state(out[b][2], _december_state(data, out[b][2]))
    for b in CONFIRMATORY_ARMS:
        out[b] = [Epoch(b, GROUP_CONFIRMATORY, "validation month", VENUE_BROKER, "broker_paper",
                        venue_cap, fresh_start, None)]
        _check_state(out[b][0], _december_state(data, out[b][0]))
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
    # h_res_59_60_64 section 4: a pilot epoch is the month's current epoch until
    # the ranked roles begin (the handover's fresh books): August to October the
    # paper epoch; November the paper epoch to 2026-11-05 and the venue epoch
    # from 2026-11-06, each its own group. From the month the fresh books start,
    # a pilot epoch is a closed epoch shown beside current ones: unranked.
    ranked_from = min(e.start for es in epochs.values() for e in es if e.group in RANKED_GROUPS)
    return [replace(e, current_in_month=(e.group == GROUP_PILOT and win_end < ranked_from))
            for b in books for e in epochs[b] if e.overlaps(win_start, win_end)]


def spy_anchors(ledger: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """The SPY anchor of each later epoch start, from the ledger's per-epoch
    anchors entry (2026-11-06, 2026-12-07). The 2026-04-09 anchors are per book
    and read from the record (first_tick_anchor); the ledger's withdrawn
    spy_benchmark_anchor is not an anchor here."""
    out: dict[str, dict[str, Any]] = {}
    entry = _event(ledger, "2026-12", "spy_epoch_anchors_2026_12_11")
    for name, v in entry.items():
        m = re.search(r"_(\d{4})_(\d{2})_(\d{2})$", name)
        if m and isinstance(v, dict) and "benchmark_value" in v:
            out[f"{m[1]}-{m[2]}-{m[3]}"] = {
                "benchmark_value": float(v["benchmark_value"]),
                "source": f"ledger:operational_events.2026-12[spy_epoch_anchors_2026_12_11].{name}"}
    return out


# ------------------------------------------------------------- per-book anchors
# h_res_59_60_64_rulings_2026-12-12.md section 2.1 (replacing h_res_57 section 1
# item 1; hub H-OPS-115): "The first qualifying tick of a book is the earliest
# tick whose decision rows were committed by the production workflow on CI, with
# any trigger (cron or manual dispatch), from which the book's committed state
# descends. A run on a local computer never qualifies. Neither does a commit
# whose rows were later reverted or superseded out of the book's history."
# Each book's 2026-04-09 anchor is the benchmark_value recorded at its first
# qualifying tick.
#
# The run records are gone for the 2026-04-09 ticks (H-OPS-114), so the trigger
# is not read; section 2.1 names what counts as proof, and each candidate tick
# must pass all three, checked here from git:
#   1. identity and form: the commit is made by intraday.yml's git identity
#      (TICK_AUTHOR) with the workflow's commit form "<mode> tick <UTC>", and the
#      subject's timestamp agrees with the commit's author date;
#   2. in main: the commit is in main's history;
#   3. the book's state descends from it: the decision row is one the book's
#      trades file on main still holds, attributed to this commit (git blame,
#      following renames: a row moved into the book's file keeps its tick), and
#      the commit's write of a state file is in the history of the book's state
#      file on main (git log --follow: a state file renamed into the book counts).
# Candidates are the book's rows on main dated `start`, oldest commit first; a
# candidate that fails is skipped; when none passes, the build stops
# (AnchorUnproven). A row a local commit added is a candidate that fails proof 1.
TICK_AUTHOR = ("llm-trading-lab-bot", "actions@github.com")   # intraday.yml's git config
_TICK_SUBJECT = re.compile(r"^(intraday|end-of-day) tick (\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z)$")
# The subject's timestamp is `date -u` evaluated just before `git commit` in the
# same shell step; the author date is set by that commit.
_TICK_CLOCK_SECONDS = 120


class AnchorUnproven(RuntimeError):
    """No tick on the date passes section 2.1's three proofs for the book."""


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True,
                          encoding="utf-8").stdout


def _git_ok(*args: str) -> bool:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True).returncode == 0


@lru_cache(maxsize=None)
def main_ref() -> str:
    """The ref holding main's history: origin/main when fetched (CI's full
    checkout, a worktree), else a local main."""
    for ref in ("refs/remotes/origin/main", "refs/heads/main"):
        if _git_ok("rev-parse", "--verify", "--quiet", ref):
            return ref
    raise RuntimeError("no main ref (origin/main or main) to prove a tick against")


def _added_lines(sha: str, path: str) -> list[str]:
    """The JSON lines commit `sha` added to `path`, as committed."""
    return [line[1:].rstrip("\r") for line in _git("show", "--format=", sha, "--", path).splitlines()
            if line.startswith("+{")]


def _added_rows(sha: str, path: str) -> list[dict[str, Any]]:
    """The JSON rows commit `sha` added to `path`."""
    return [json.loads(line) for line in _added_lines(sha, path)]


def tick_identity(sha: str) -> tuple[bool, str, str | None]:
    """Proof 1: (passes, why, the subject's UTC timestamp)."""
    name, email, adate, subject = _git("log", "-1", "--format=%an%x09%ae%x09%aI%x09%s",
                                       sha).rstrip("\n").split("\t", 3)
    if (name, email) != TICK_AUTHOR:
        return False, f"author {name} <{email}> is not the workflow's identity", None
    m = _TICK_SUBJECT.match(subject)
    if not m:
        return False, f"subject {subject!r} is not the workflow's commit form", None
    stamp = datetime.fromisoformat(m[2].replace("Z", "+00:00"))
    gap = abs((datetime.fromisoformat(adate) - stamp).total_seconds())
    if gap > _TICK_CLOCK_SECONDS:
        return False, f"subject time {m[2]} is {gap:.0f} s from the author date {adate}", m[2]
    return True, f"{name} <{email}>, '{subject}', author date {adate}", m[2]


@lru_cache(maxsize=None)
def _state_history_on_main(book: str) -> dict[str, str]:
    """{commit: the path it wrote} along the book's state file's history on
    main, following renames."""
    out: dict[str, str] = {}
    log = _git("log", "--follow", "--name-only", "--format=%x00%H", main_ref(), "--",
               f"data/state/{book}.json")
    for chunk in log.split("\x00")[1:]:
        lines = [x for x in chunk.splitlines() if x.strip()]
        if lines:
            out[lines[0]] = lines[1] if len(lines) > 1 else f"data/state/{book}.json"
    return out


@lru_cache(maxsize=None)
def _blamed_rows(path: str) -> tuple[tuple[str, str, int, str], ...]:
    """(commit, the path the commit wrote, author time, line) for every line of
    `path` on main, following renames."""
    out, cur = [], {}
    for line in _git("blame", "--line-porcelain", main_ref(), "--", path).splitlines():
        if line.startswith("\t"):
            out.append((cur["sha"], cur.get("filename", path), cur.get("time", 0),
                        line[1:].rstrip("\r")))
        elif re.match(r"^[0-9a-f]{40} \d+ \d+", line):
            cur = {"sha": line.split()[0]}
        elif line.startswith("filename "):
            cur["filename"] = line[len("filename "):]
        elif line.startswith("author-time "):
            cur["time"] = int(line.split()[1])
    return tuple(out)


def tick_proofs(sha: str, book: str, row_path: str) -> dict[str, Any]:
    """Section 2.1's three proofs for one candidate tick of `book` whose row
    the book's trades file on main holds (blamed to `sha`, written at
    `row_path`)."""
    ok1, why1, stamp = tick_identity(sha)
    in_main = _git_ok("merge-base", "--is-ancestor", sha, main_ref())
    states = _state_history_on_main(book)
    wrote = states.get(sha)
    return {
        "passes": ok1 and in_main and wrote is not None, "tick_utc": stamp,
        "identity_and_form": {"passes": ok1, "detail": why1},
        "in_main": {"passes": in_main, "ref": main_ref()},
        "state_descends": {
            "passes": wrote is not None,
            "detail": (f"its decision row, written at {row_path}, is in the book's trades file "
                       f"on {main_ref()}; the commit "
                       + (f"wrote {wrote}, in the history of data/state/{book}.json (--follow)"
                          if wrote else f"wrote no state file in the history of "
                                        f"data/state/{book}.json (--follow)"))},
    }


@lru_cache(maxsize=None)
def first_tick_anchor(book: str, start: str) -> dict[str, Any]:
    """The SPY benchmark_value (and the book's total_value) at the book's first
    qualifying tick on `start` (section 2.1), read from the committed history."""
    if _git("rev-parse", "--is-shallow-repository").strip() == "true":
        raise RuntimeError("first_tick_anchor needs the full git history (a shallow clone "
                           "cannot show which tick first carried a book's row)")
    trades = f"data/trades/{book}_{start[:7]}.jsonl"
    cands: dict[str, tuple[int, str, str]] = {}
    for sha, path, t, line in _blamed_rows(trades):
        row = json.loads(line) if line.startswith("{") else {}
        if row.get("date") == start and sha not in cands:
            cands[sha] = (t, path, row.get("model_key") or book)
    refused = []
    for sha, (_t, row_path, written_key) in sorted(cands.items(), key=lambda kv: kv[1][0]):
        proofs = tick_proofs(sha, book, row_path)
        if not proofs["passes"]:
            refused.append({"tick_commit": sha, **{k: v for k, v in proofs.items()
                                                   if k not in ("passes",)}})
            continue
        # The SPY mark the tick wrote beside the row, under the key it wrote it as.
        intraday = f"data/intraday/{written_key}_{start}.jsonl"
        marks = [r for r in _added_rows(sha, intraday) if r.get("benchmark_value") is not None]
        values = {r["benchmark_value"] for r in marks}
        if len(values) != 1 or len(marks) != 1:
            raise ValueError(f"{book}: tick {sha[:9]} adds {len(marks)} rows and {len(values)} "
                             f"SPY values to {intraday}")
        return {"benchmark_value": float(values.pop()), "book_value": float(marks[0]["total_value"]),
                "tick_commit": sha, "tick_utc": proofs["tick_utc"],
                "row_written_at": row_path, "intraday_row": intraday,
                "proofs": {k: proofs[k] for k in ("identity_and_form", "in_main", "state_descends")},
                "refused_earlier": refused,
                "source": (f"first qualifying tick carrying {book}'s decision row "
                           f"(h_res_59_60_64 section 2.1): {sha[:9]} ({proofs['tick_utc']}), "
                           f"{intraday}")}
    detail = "; ".join(f"{r['tick_commit'][:9]}: " + ", ".join(
        f"{k} fails ({v.get('detail', v.get('ref'))})" for k, v in r.items()
        if isinstance(v, dict) and not v["passes"]) for r in refused)
    raise AnchorUnproven(f"{book}: no tick on {start} passes the three proofs of "
                         f"h_res_59_60_64 section 2.1" + (f" -- {detail}" if detail else ""))


def launch_anchor(book: str, start: str) -> dict[str, Any]:
    """A book's anchor on the experiment's start: its first qualifying tick."""
    return first_tick_anchor(book, start)


def book_anchor(ep: Epoch, ledger_anchors: dict[str, dict[str, Any]],
                experiment_start: str) -> dict[str, Any]:
    """The SPY anchor of one (book, epoch): per book on the experiment's start
    (read from the record), the epoch's ledgered anchor otherwise."""
    if ep.start == experiment_start:
        return launch_anchor(ep.book, ep.start)
    if ep.start not in ledger_anchors:
        raise KeyError(f"no ledgered SPY anchor for epochs from {ep.start}")
    return {**ledger_anchors[ep.start], "tick_commit": None, "tick_utc": None}


# ------------------------------------------------------------- regime facts
# h_res_61 section 3: facts about the model or the configuration are not book
# statuses. They apply by date to whichever book the model drove, across epoch
# boundaries. Each is read from its ledger entry (or committed annotation) by
# code; a fact applies to a row when its dates meet the row's span.
CLIENT_TIMEOUTS = ROOT / "data" / "annotations" / "client_timeouts_retro_2026-11-19.jsonl"
_SDK_RETRY_PROVIDERS = ("anthropic", "openai")      # the ledger's "SDK default of 2"
_ANTHROPIC_RELEASE = re.compile(
    r"anthropic (\S+), published on PyPI (\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}:\d{2}Z)\. It changed "
    r"the API version the SDK sends from (\S+) to (\S+?),")


def _meets(lo: str, hi: str, start: str | None, until: str | None) -> bool:
    """A regime in force from `start` (inclusive) until `until` (exclusive)
    meets the dates [lo, hi]. `start` and `until` are dates or UTC timestamps;
    a regime that changes inside a day meets that day on both sides."""
    return (start is None or start[:10] <= hi) and (until is None or until > lo)


# The ledger dates the Anthropic API-version change "from the first production
# install after" the release (hub H-OPS-114): the first production tick whose
# run fetched market data after the release could have installed it, and every
# earlier one could not. A cycle that started within this margin of the release
# is ambiguous without its run log, and the build stops rather than guess.
_INSTALL_MARGIN_SECONDS = 300


@lru_cache(maxsize=None)
def first_tick_after(release_utc: str, book: str = "claude") -> dict[str, Any]:
    """The first production tick (proofs 1 and 2 of h_res_59_60_64 section 2.1:
    the workflow's identity and commit form, in main) whose cycle fetched its
    data after `release_utc`, read from `book`'s trades rows."""
    rel = datetime.fromisoformat(release_utc.replace("Z", "+00:00"))
    trades = f"data/trades/{book}_{release_utc[:7]}.jsonl"
    log = _git("log", "--reverse", "--format=%H", f"--author={TICK_AUTHOR[0]}",
               f"--since={release_utc[:10]}T00:00:00Z", main_ref(), "--", trades)
    for sha in log.split():
        ok, _why, stamp = tick_identity(sha)
        if not ok or not _git_ok("merge-base", "--is-ancestor", sha, main_ref()):
            continue
        fetched = {r["fetch_started_at"] for r in _added_rows(sha, trades)
                   if r.get("fetch_started_at") and r.get("cycle_id")}
        cycles = {r["cycle_id"] for r in _added_rows(sha, trades) if r.get("cycle_id")}
        if len(fetched) != 1 or len(cycles) != 1:
            continue
        at = datetime.fromisoformat(fetched.pop())
        if at <= rel:
            continue
        if (at - rel).total_seconds() < _INSTALL_MARGIN_SECONDS:
            raise ValueError(f"tick {sha[:9]} fetched {at.isoformat()} within "
                             f"{_INSTALL_MARGIN_SECONDS} s of {release_utc}: its install time "
                             "needs the run log")
        cycle = cycles.pop()
        start = (f"{cycle[:4]}-{cycle[4:6]}-{cycle[6:8]}T{cycle[9:11]}:{cycle[11:13]}:"
                 f"{cycle[13:15]}Z")
        return {"tick_commit": sha, "tick_utc": stamp,
                "cycle_id": cycle, "cycle_start_utc": start,
                "fetch_started_at": at.isoformat()}
    raise ValueError(f"no production tick after {release_utc} in {trades}")


def regime_facts(ledger: dict[str, Any], settings: dict[str, Any], book: str,
                 lo: str, hi: str) -> list[dict[str, Any]]:
    """The model and configuration facts in force for `book` on any date in
    [lo, hi], each with its dates and source."""
    provider = settings["models"][book]["provider"]
    facts: list[dict[str, Any]] = []

    splice = ledger["integrity_events"]["deepseek_identity_splice"]
    if provider == "deepseek":
        first = min(t["date"] for t in splice["transitions"])
        if _meets(lo, hi, first, None):
            facts.append({
                "id": "deepseek_identity_splice", "kind": "model identity",
                "in_force_from": first, "in_force_until": None,
                "statement": f"alias {splice['alias']}: " + "; ".join(
                    f"{t['date']} -> {t['to']}" for t in splice["transitions"]),
                "source": "ledger integrity_events.deepseek_identity_splice"})

    if provider == "anthropic":
        ev = _event(ledger, "2026-12", "production_dependency_lock_majors_crossed")
        m = _ANTHROPIC_RELEASE.search(ev["omitted_release"])
        if not m:
            raise ValueError("ledger production_dependency_lock_majors_crossed: the anthropic "
                             "API-version change could not be read")
        version, day, clock, old, new = m.groups()
        src = ("ledger operational_events.2026-12[production_dependency_lock_majors_crossed]"
               ".omitted_release")
        tick = first_tick_after(f"{day}T{clock}")
        at = tick["cycle_start_utc"]
        where = (f"the first production tick after anthropic {version} ({day} {clock} on PyPI): "
                 f"cycle {tick['cycle_id']}, committed {tick['tick_commit'][:9]} "
                 f"(intraday tick {tick['tick_utc']})")
        for frm, to, api in ((None, at, old), (at, None, new)):
            if _meets(lo, hi, frm, to):
                facts.append({
                    "id": "anthropic_api_version", "kind": "configuration",
                    "in_force_from": frm, "in_force_until": to, "value": api,
                    "tick_commit": tick["tick_commit"], "cycle_id": tick["cycle_id"],
                    "statement": f"Anthropic API version {api}; " + (
                        f"from {where}" if frm else f"until {where}"),
                    "source": src + "; the tick read from the committed trades rows"})

    rb = ledger["regime_boundaries"]["sdk_automatic_retries_off_2026_12_01"]
    src = "ledger regime_boundaries.sdk_automatic_retries_off_2026_12_01"
    if provider in _SDK_RETRY_PROVIDERS and _meets(lo, hi, None, rb["date"]):
        facts.append({"id": "sdk_automatic_retries", "kind": "configuration",
                      "in_force_from": None, "in_force_until": rb["date"], "value": "sdk_default",
                      "statement": "SDK default automatic retries (up to 3 requests on a "
                                   "connection error or 5xx)", "source": src})
    if _meets(lo, hi, rb["date"], None):
        facts.append({"id": "sdk_automatic_retries", "kind": "configuration",
                      "in_force_from": rb["date"], "in_force_until": None, "value": "off",
                      "statement": rb["change"], "source": src})

    if CLIENT_TIMEOUTS.exists():
        for line in CLIENT_TIMEOUTS.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            a = json.loads(line)
            if a.get("model_key") == book and lo <= a.get("date", "") <= hi:
                facts.append({"id": "client_timeout", "kind": "configuration (event)",
                              "date": a["date"],
                              "value": a.get("client_timeout_ceiling_seconds"),
                              "statement": a.get("corrected_attribution"),
                              "source": "data/annotations/client_timeouts_retro_2026-11-19.jsonl"})
    return facts
