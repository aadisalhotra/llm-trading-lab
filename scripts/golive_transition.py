"""The go-live transition of 2027-01-02/03: every state change, scripted (H-OPS-206/207).

Run on the weekend after the 2026-12-31 close, only after a Go, and committed only
on the hub's sign-off. On a No-Go it is not run at all: without the Go record the
lab stays on paper, and the four fallbacks and cb_argon end on their own slot.

The lineup is one book for each arm, in order: its target, its registered
fallback or "excluded" (H-OPS-248). The gate results decide it (H-RES-152): they
are given in a file, all nine books', and a lineup they do not give is refused, as
is one of fewer than three arms. A chosen fallback's December book closes and is
archived like the rest, and it starts a fresh live one.

The gates file is one JSON object. For each target:
  "cb_sonnet": {"slots_decided": 0, "slots_scheduled": 0, "book_uncorrupted": true,
                "identity_stable": true, "validated_sessions": 0, "execution_integrity": true}
and for each snapshot (claude, claude_opus, gpt, grok, gemini) the first four.

  1. series close    each closing book's terminal equity at the 2026-12-31 marks,
                     read from its end-of-day row: the five venue books and the
                     five snapshot books on internal paper
  2. archive         each of those state files, byte for byte and read-only, under
                     data/state_archive/ (venue_epoch_<endpoint>, paper_epoch_<endpoint>)
  3. inception       a fresh $2,000 book, epoch `live`, for each book of the lineup
  4. Go record       data/state/go_live.json

DeepSeek's paper book is not touched. No request is made to the venue: the live
account is read back by scripts/live_account_check.py before this, and by the first
live run (src/execution/live_baseline.py).

It fails closed. The books without the record, or the record without the books,
trips the epoch guard (portfolio._assert_epoch) and no order is placed; and before
the go-live slot nothing changes mode whatever is committed.

  --dry-run --work DIR [--source CHECKOUT]   on a copy; time checks become notes
  --execute                                  on this checkout; every precondition binds

Usage:
  python scripts/golive_transition.py --dry-run --work DIR \\
      --lineup cb_sonnet,cb_opus,cb_astra,cb_grok,gemini --idle-cash 0.00 \\
      --gates gates.json --decided-on 2027-01-02 --authority "H-RES-nnn; H-OPS-nnn"
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import stat
import sys
from dataclasses import asdict
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.handover_transition import (  # noqa: E402
    HandoverRefused as Refused, Journal, Step, _dry_root, _read_json, eod_row, git_blob, git_dirty, git_head,
    hash_object)
from src import config_loader as cl  # noqa: E402

logger = logging.getLogger("llmlab.golive")
ENDPOINT = "2026-12-31"
SNAPSHOTS = ("claude", "claude_opus", "gpt", "gemini", "grok")


def closing_books(settings: dict) -> dict[str, tuple[str, str]]:
    """{book: (its epoch now, its archive folder)}"""
    return {**{b: ("broker_paper", f"venue_epoch_{ENDPOINT}") for b in settings["capital_structure"]["live_cohort_keys"]},
            **{b: ("paper", f"paper_epoch_{ENDPOINT}") for b in SNAPSHOTS}}


def go_record(settings: dict, lineup: list[str], gates: dict, decided_on: str, authority: str,
              idle_cash: str) -> dict[str, Any]:
    return {"decision": "GO", "from_slot": settings["go_live"]["from_slot"], "decided_on": decided_on,
            "authority": authority, "cohort": lineup, "idle_cash_usd": idle_cash, "gates": gates}


def as_live(settings: dict, record_path: Path, at: datetime) -> dict[str, Any]:
    """The settings the first live run will load, through the production code."""
    saved = cl.GO_LIVE_RECORD
    try:
        cl.GO_LIVE_RECORD = record_path
        return cl._apply_go_live(json.loads(json.dumps(settings)), at)
    finally:
        cl.GO_LIVE_RECORD = saved


def preconditions(root: Path, repo: Path, settings: dict, now: datetime, strict: bool) -> tuple[list[str], list[str]]:
    from src.data.market_data import session_bounds
    blocking, notes = [], []
    timed = blocking if strict else notes
    slot = settings["go_live"]["from_slot"]
    if session_bounds(datetime.fromisoformat(slot).replace(tzinfo=cl.EASTERN)) is None:
        blocking.append(f"{slot} is not in a session")
    if cl.slot_label(now) <= f"{ENDPOINT}T16:00":
        timed.append(f"the {ENDPOINT} session has not finished")
    if cl.slot_label(now) >= slot:
        blocking.append("the go-live slot has passed")
    for b, (epoch, folder) in closing_books(settings).items():
        path = root / "data" / "state" / f"{b}.json"
        if not path.exists():
            blocking.append(f"no state file for {b}")
            continue
        found = _read_json(path).get("inception_epoch") or "paper"
        if found != epoch:
            blocking.append(f"{b}'s state is epoch {found!r}, expected {epoch!r}")
        if eod_row(root, b, ENDPOINT) is None:
            timed.append(f"{b} has no end-of-day row for {ENDPOINT}")
        if (root / "data" / "state_archive" / folder).exists():
            blocking.append(f"data/state_archive/{folder} already exists")
    for name in ("go_live.json", "live_baseline.json"):
        if (root / "data" / "state" / name).exists():
            blocking.append(f"data/state/{name} already exists")
    if strict and git_dirty(repo, ["config/settings.json", "data/state", "data/state_archive"]):
        blocking.append("uncommitted changes under the transition's paths")
    return sorted(set(blocking)), notes


def run(root: Path, repo: Path, *, lineup: str, gates: dict, decided_on: str, authority: str, idle_cash: str,
        strict: bool, now: datetime) -> dict[str, Any]:
    """The transition on `root`. Everything written is restored if a later step fails."""
    from src.portfolio import portfolio as pf
    settings = _read_json(root / "config" / "settings.json")
    if not authority.strip() or not date.fromisoformat(decided_on):
        raise Refused("the Go needs its date and its authority")
    try:
        chosen = cl.go_lineup(lineup, settings)
        cl.go_agreed(chosen, gates, settings["go_live"])
        cl.go_idle_cash(idle_cash, len(chosen), settings)
    except ValueError as e:
        raise Refused(str(e)) from e
    blocking, notes = preconditions(root, repo, settings, now, strict)
    if blocking:
        raise Refused("; ".join(blocking))
    state, archive = root / "data" / "state", root / "data" / "state_archive"
    slot = datetime.fromisoformat(settings["go_live"]["from_slot"]).replace(tzinfo=cl.EASTERN)
    head, closing, steps, journal = git_head(repo), closing_books(settings), [], Journal()

    def done(kind: str, book: str | None, detail: str, result: dict[str, Any]) -> None:
        steps.append(Step(len(steps) + 1, kind, book, detail, True, result))

    saved = pf.STATE_DIR, pf.load_settings
    try:
        for b in closing:
            row, st = eod_row(root, b, ENDPOINT), _read_json(state / f"{b}.json")
            done("series_close", b, f"terminal equity at the {ENDPOINT} close", {
                "terminal_equity": row and row.get("total_value"), "terminal_cash": row and row.get("cash"),
                "inception_date": st.get("inception_date"), "inception_value": st.get("inception_value")})
        for b, (_, folder) in closing.items():
            src, rel = state / f"{b}.json", f"data/state/{b}.json"
            data, pinned = src.read_bytes(), git_blob(repo, rel)
            blob = hash_object(repo, rel, data)
            if strict and blob != pinned:
                raise Refused(f"{rel} differs from its blob at HEAD")
            dest = archive / folder / f"{b}.json"
            journal.mkdir(dest.parent)
            journal.before_write(dest)
            dest.write_bytes(data)
            os.chmod(dest, stat.S_IREAD)
            journal.before_write(src)
            src.unlink()
            done("archive", b, f"{rel} -> data/state_archive/{folder}/", {
                "archived_to": f"data/state_archive/{folder}/{b}.json",
                "sha256": hashlib.sha256(data).hexdigest(), "git_blob": blob,
                "pinned_to_commit": head if blob == pinned else None})

        record_path = state / "go_live.json"
        journal.before_write(record_path)
        record = go_record(settings, chosen, gates, decided_on, authority, idle_cash)
        record_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8", newline="\n")
        live = as_live(settings, record_path, slot)
        if live["mode"] != "live":
            raise RuntimeError(f"the Go record is refused: {live.get('_go_live')}")
        live_books = cl.live_cohort_keys(live)
        if live_books != chosen:
            raise RuntimeError(f"the lab would run {live_books}, not {chosen}")

        pf.STATE_DIR, pf.load_settings = state, lambda: live
        for b in live_books:
            capital = cl.book_inception_capital(b, live, "live")
            journal.before_write(state / f"{b}.json")
            pf.save_portfolio(pf.Portfolio(
                model_key=b, cash=capital, holdings={}, halted=False, inception_value=capital,
                inception_date=slot.date().isoformat(), last_updated="", inception_epoch="live"))
            done("inception", b, "fresh live book", {"epoch": "live", "capital": capital,
                                                     "inception_date": slot.date().isoformat()})
        done("go_record", None, "data/state/go_live.json", record)

        # As the first live run will read it: every active book loads.
        active = cl.active_model_keys(live, slot)
        loaded = {b: pf.load_portfolio(b) for b in active}
        verify = {"active_books": active, "live_books": live_books,
                  "live_cash": sum(loaded[b].cash for b in live_books),
                  "registered_capital_base": cl.registered_capital_base(live),
                  "reserve": cl.reserve_master(live), "idle_cash": cl.idle_cash(live),
                  "epochs": {b: loaded[b].inception_epoch for b in active},
                  "mode_one_slot_earlier": as_live(settings, record_path,
                                                   slot.replace(hour=9, minute=0))["mode"]}
        verify["account_cash_expected"] = verify["live_cash"] + verify["reserve"] + verify["idle_cash"]
        if (verify["live_cash"] != verify["registered_capital_base"] or set(active) != {*live_books, "deepseek"}
                or any(loaded[b].holdings for b in live_books) or verify["mode_one_slot_earlier"] != "broker_paper"):
            raise RuntimeError(f"verification failed: {verify}")
    except BaseException:
        journal.restore()
        raise
    finally:
        pf.STATE_DIR, pf.load_settings = saved

    out = {"kind": "go_live_transition", "endpoint": ENDPOINT, "from_slot": settings["go_live"]["from_slot"],
           "run_at": now.isoformat(), "mode": "execute" if strict else "dry_run", "head": head, "notes": notes,
           "verify": verify, "steps": [asdict(s) for s in steps]}
    out["paths_to_commit"] = sorted(
        {f"data/state/{b}.json" for b in [*closing, *live_books]} | {"data/state/go_live.json"}
        | {s.result["archived_to"] for s in steps if s.kind == "archive"}
        | {f"data/state_archive/go_live_{ENDPOINT}.json"})
    (archive / f"go_live_{ENDPOINT}.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8", newline="\n")
    return out


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(stream=sys.stdout, level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    cl.force_utf8_console()
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--dry-run", action="store_true")
    g.add_argument("--execute", action="store_true")
    ap.add_argument("--lineup", required=True,
                    help='one choice for each arm, in order: its target, its fallback or "excluded", comma-separated')
    ap.add_argument("--gates", required=True, help="JSON file: every book's gate results (see above)")
    ap.add_argument("--idle-cash", required=True,
                    help="cash of the arms left out: 2000.00 each, less any the account was not funded for")
    ap.add_argument("--decided-on", required=True, help="the Go's date, YYYY-MM-DD")
    ap.add_argument("--authority", required=True, help="the rulings that say Go")
    ap.add_argument("--work", help="--dry-run: an empty folder for the copy")
    ap.add_argument("--source", help="--dry-run: the checkout whose data is copied (default: this one)")
    args = ap.parse_args(argv)
    source = Path(args.source) if args.dry_run and args.source else ROOT
    try:
        if args.dry_run and not args.work:
            raise Refused("--dry-run needs --work")
        try:
            gates = json.loads(Path(args.gates).read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            raise Refused(f"the gates file cannot be read: {e}") from e
        root = _dry_root(Path(args.work), source) if args.dry_run else ROOT
        out = run(root, source, lineup=args.lineup, gates=gates, decided_on=args.decided_on, authority=args.authority,
                  idle_cash=args.idle_cash, strict=args.execute, now=datetime.now(timezone.utc))
    except Refused as e:
        logger.error("REFUSED, nothing changed: %s", e)
        return 2
    logger.info("%s: %d steps; live %s, cash %.2f; record %s", out["mode"], len(out["steps"]),
                out["verify"]["live_books"], out["verify"]["live_cash"],
                root / "data" / "state_archive" / f"go_live_{ENDPOINT}.json")
    for n in out["notes"]:
        logger.info("note: %s", n)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
