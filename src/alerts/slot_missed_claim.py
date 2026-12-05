"""One page per missed slot, across two independent checks (hub H-OPS-68 item 2).

Two checks can page for the same slot:

  * the chain's watcher (scripts/check_slot_cycle.py, dispatched by the chain
    right after it dispatches a slot), at slot + 15 min;
  * the external slot check (the same script with --slot-check, started by an
    external cron through repository_dispatch `slot-check` at :20 and :50 ET),
    at slot + 20 min. It exists for the morning the chain itself stops and
    dispatches no watcher (2026-12-03).

They share one dedup key, ``slot_missed:<slot_id>``, where slot_id is the slot
guard's own identifier, the ET start "YYYY-MM-DDTHH:MM"
(data/state/missed_slots.jsonl). Whichever check pages first CLAIMS the key by
committing a claim file to main; the other finds the file and does not page.

Why a file of its own and not data/alerts/state.json (the calendar alert's
store): a claim is made exactly when a tick may still be running late, and
every tick rewrites state.json. A tick whose `pull --rebase` met a claim
commit on state.json would conflict on every retry and lose its commit, order
records included. The claim file is new, one per slot, and no tick ever
touches it, so a claim cannot conflict with a tick. Two claimers racing for the
same slot conflict only with each other: the push that loses is re-read and
finds the file.

The claim is built with git plumbing on a temporary index (read-tree,
update-index, write-tree, commit-tree), so it never changes the worktree, the
index or HEAD of the checkout it runs in.

STDLIB ONLY: the slot watcher installs nothing (tests/test_stdlib_only_entry_points.py).
"""
from __future__ import annotations

import json
import logging
import os
import subprocess
import tempfile
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

logger = logging.getLogger("llmlab.slot_missed_claim")

EASTERN = ZoneInfo("America/New_York")
CLAIM_DIR = "data/alerts/slot_missed"
ATTEMPTS = 5
BOT_NAME = "llm-trading-lab-bot"
BOT_EMAIL = "actions@github.com"

CLAIMED, ALREADY, FAILED = "claimed", "already", "failed"


def slot_id(slot_utc: datetime) -> str:
    """The slot guard's identifier: the slot's ET start, YYYY-MM-DDTHH:MM."""
    return slot_utc.astimezone(EASTERN).strftime("%Y-%m-%dT%H:%M")


def dedup_key(slot_utc: datetime) -> str:
    return f"slot_missed:{slot_id(slot_utc)}"


def claim_path(slot_utc: datetime) -> str:
    """Repo path of the slot's claim file. No ':' in the name, so the file can
    be checked out on Windows."""
    return f"{CLAIM_DIR}/{slot_id(slot_utc).replace(':', '')}.json"


def claim_record(slot_utc: datetime, source: str, claimed_at: datetime) -> dict:
    return {"dedup_key": dedup_key(slot_utc), "slot_id": slot_id(slot_utc),
            "slot_utc": slot_utc.strftime("%Y-%m-%dT%H:%M:%SZ"), "source": source,
            "claimed_at": claimed_at.isoformat(), "run_id": os.getenv("GITHUB_RUN_ID") or None}


def _git(repo: Path, *args: str, env: dict | None = None, inp: str | None = None,
         check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True,
                          encoding="utf-8", input=inp, env=env, check=check, timeout=120)


def git_claim(repo: Path, slot_utc: datetime, source: str, claimed_at: datetime,
              remote: str = "origin", branch: str = "main", attempts: int = ATTEMPTS) -> str:
    """CLAIMED (this call pushed the claim: page), ALREADY (the claim file is on
    the remote: someone paged), or FAILED (could not read or push: the caller
    pages anyway and goes red, since a missed slot must not go unpaged)."""
    path = claim_path(slot_utc)
    body = json.dumps(claim_record(slot_utc, source, claimed_at), indent=2, sort_keys=True) + "\n"
    for attempt in range(1, attempts + 1):
        try:
            _git(repo, "fetch", "--quiet", "--depth=1", remote, branch)
            tip = _git(repo, "rev-parse", "FETCH_HEAD").stdout.strip()
            if _git(repo, "cat-file", "-e", f"{tip}:{path}", check=False).returncode == 0:
                return ALREADY
            blob = _git(repo, "hash-object", "-w", "--stdin", inp=body).stdout.strip()
            with tempfile.TemporaryDirectory() as tmp:
                env = {**os.environ, "GIT_INDEX_FILE": str(Path(tmp) / "index"),
                       "GIT_AUTHOR_NAME": BOT_NAME, "GIT_AUTHOR_EMAIL": BOT_EMAIL,
                       "GIT_COMMITTER_NAME": BOT_NAME, "GIT_COMMITTER_EMAIL": BOT_EMAIL}
                _git(repo, "read-tree", tip, env=env)
                _git(repo, "update-index", "--add", "--cacheinfo", f"100644,{blob},{path}", env=env)
                tree = _git(repo, "write-tree", env=env).stdout.strip()
                commit = _git(repo, "commit-tree", tree, "-p", tip, "-m",
                              f"slot-missed alert {slot_id(slot_utc)} ({source})", env=env).stdout.strip()
            push = _git(repo, "push", "--quiet", remote, f"{commit}:refs/heads/{branch}", check=False)
            if push.returncode == 0:
                return CLAIMED
            logger.warning("claim push rejected (attempt %d/%d): %s; re-reading %s",
                           attempt, attempts, push.stderr.strip()[:200], branch)
        except (subprocess.SubprocessError, OSError) as e:
            logger.warning("claim attempt %d/%d failed: %s", attempt, attempts, e)
    return FAILED
