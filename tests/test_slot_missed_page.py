"""The no-run page (hub H-OPS-68 item 2, the every-slot form).

On 2026-12-03 the chain stopped before the open and dispatched no watcher, so
nothing paged until the watchdog fired 2 h 41 min late. An external cron now
sends `slot-check` at :20 and :50 ET; each run looks once at the slot that began
~20 min earlier. It and the chain's watcher share the dedup key
slot_missed:<slot_id>, claimed on main before either pages.

Covered here:
  * the key, the claim path and the slot the external check looks at;
  * the claim against real git repositories: first claim wins, the second sees
    it, a moved main is re-read, a tick's rebase never conflicts with a claim,
    and the claimer's own checkout is left untouched;
  * the two checks together page a slot exactly once, in either order;
  * the external check's verdicts, and the stdlib-only entry point.
"""
from __future__ import annotations

import json
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from scripts import check_slot_cycle as watcher
from src.alerts import slot_missed_claim as smc

UTC = timezone.utc
BOOKS = ["claude", "gpt"]
SLOT_0930 = datetime(2026, 12, 3, 14, 30, tzinfo=UTC)    # 09:30 EST, the 12-03 shape
SLOT_EDT = datetime(2026, 10, 26, 19, 30, tzinfo=UTC)    # 15:30 EDT


def rec(fetch: str) -> str:
    return json.dumps({"date": fetch[:10], "fetch_started_at": fetch})


# ------------------------------------------------------------------ the key
def test_slot_id_is_the_guards_et_identifier():
    assert smc.slot_id(SLOT_0930) == "2026-12-03T09:30"
    assert smc.slot_id(SLOT_EDT) == "2026-10-26T15:30"
    # Same identifier as the guard's record of 12-03 (data/state/missed_slots.jsonl).
    assert smc.dedup_key(SLOT_0930) == "slot_missed:2026-12-03T09:30"


def test_claim_path_has_no_colon_and_lives_under_its_own_directory():
    p = smc.claim_path(SLOT_0930)
    assert p == "data/alerts/slot_missed/2026-12-03T0930.json"
    assert ":" not in p
    assert p.startswith(smc.CLAIM_DIR + "/")
    # Never the tick-written alert state, which a claim would conflict with.
    assert "state.json" not in p


@pytest.mark.parametrize("fire,slot", [
    ("2026-12-03T14:50:00", "2026-12-03T14:30:00"),   # 09:50 ET -> the 09:30 slot
    ("2026-12-03T15:20:00", "2026-12-03T15:00:00"),   # 10:20 ET -> 10:00
    ("2026-12-03T14:44:00", "2026-12-03T14:30:00"),   # 6 min early
    ("2026-12-03T14:59:00", "2026-12-03T14:30:00"),   # 9 min late
    ("2026-10-26T19:50:00", "2026-10-26T19:30:00"),   # EDT
])
def test_the_external_check_looks_at_the_slot_that_began_20_min_earlier(fire, slot):
    now = datetime.fromisoformat(fire).replace(tzinfo=UTC)
    assert watcher.slot_for_check(now) == datetime.fromisoformat(slot).replace(tzinfo=UTC)


# ----------------------------------------------------- the claim, real git
def _git(cwd: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True,
                          check=True).stdout.strip()


@pytest.fixture
def repos(tmp_path):
    """A bare 'origin' with one commit on main, and two clones of it."""
    origin = tmp_path / "origin.git"
    subprocess.run(["git", "init", "--quiet", "--bare", "-b", "main", str(origin)], check=True)
    seed = tmp_path / "seed"
    subprocess.run(["git", "clone", "--quiet", str(origin), str(seed)], check=True,
                   capture_output=True)
    for c in (seed,):
        _git(c, "config", "user.name", "t")
        _git(c, "config", "user.email", "t@example.com")
        _git(c, "checkout", "--quiet", "-B", "main")
    (seed / "data" / "alerts").mkdir(parents=True)
    (seed / "data" / "alerts" / "state.json").write_text('{"daily": {}}\n', encoding="utf-8")
    _git(seed, "add", "-A")
    _git(seed, "commit", "--quiet", "-m", "seed")
    _git(seed, "push", "--quiet", "origin", "main")
    clones = []
    for name in ("a", "b"):
        c = tmp_path / name
        subprocess.run(["git", "clone", "--quiet", str(origin), str(c)], check=True,
                       capture_output=True)
        _git(c, "config", "user.name", "t")
        _git(c, "config", "user.email", "t@example.com")
        clones.append(c)
    return origin, seed, clones[0], clones[1]


def _origin_file(origin: Path, path: str) -> str | None:
    r = subprocess.run(["git", "--git-dir", str(origin), "show", f"main:{path}"],
                       capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


NOW = datetime(2026, 12, 3, 14, 45, tzinfo=UTC)


def test_first_claim_wins_and_the_second_sees_it(repos):
    origin, _, a, b = repos
    assert smc.git_claim(a, SLOT_0930, "chain-watcher", NOW) == smc.CLAIMED
    body = json.loads(_origin_file(origin, smc.claim_path(SLOT_0930)))
    assert body["dedup_key"] == "slot_missed:2026-12-03T09:30"
    assert body["source"] == "chain-watcher"
    assert smc.git_claim(b, SLOT_0930, "slot-check", NOW) == smc.ALREADY
    # A different slot is its own key.
    later = SLOT_0930 + timedelta(minutes=30)
    assert smc.git_claim(b, later, "slot-check", NOW) == smc.CLAIMED


def test_the_claim_commit_changes_only_its_claim_file(repos):
    origin, _, a, _ = repos
    before = subprocess.run(["git", "--git-dir", str(origin), "rev-parse", "main"],
                            capture_output=True, text=True).stdout.strip()
    assert smc.git_claim(a, SLOT_0930, "slot-check", NOW) == smc.CLAIMED
    names = subprocess.run(["git", "--git-dir", str(origin), "diff", "--name-only", before, "main"],
                           capture_output=True, text=True).stdout.split()
    assert names == [smc.claim_path(SLOT_0930)]
    msg = subprocess.run(["git", "--git-dir", str(origin), "log", "-1", "--format=%an|%s", "main"],
                         capture_output=True, text=True).stdout.strip()
    assert msg == "llm-trading-lab-bot|slot-missed alert 2026-12-03T09:30 (slot-check)"


def test_the_claimers_checkout_is_untouched(repos):
    _, _, a, _ = repos
    (a / "scratch.txt").write_text("local", encoding="utf-8")
    head, status = _git(a, "rev-parse", "HEAD"), _git(a, "status", "--porcelain")
    assert smc.git_claim(a, SLOT_0930, "slot-check", NOW) == smc.CLAIMED
    assert _git(a, "rev-parse", "HEAD") == head
    assert _git(a, "status", "--porcelain") == status
    assert not (a / smc.claim_path(SLOT_0930)).exists()


def test_a_moved_main_is_re_read_and_the_claim_still_lands(repos, monkeypatch):
    origin, seed, a, _ = repos
    real = smc._git
    moved = {"done": False}

    def racing(repo, *args, **kw):
        # Between this claimer's fetch and its push, a tick lands on main.
        if args[:1] == ("push",) and not moved["done"]:
            moved["done"] = True
            (seed / "data" / "tick.txt").write_text("tick", encoding="utf-8")
            _git(seed, "add", "-A")
            _git(seed, "commit", "--quiet", "-m", "intraday tick")
            _git(seed, "push", "--quiet", "origin", "main")
        return real(repo, *args, **kw)

    monkeypatch.setattr(smc, "_git", racing)
    assert smc.git_claim(a, SLOT_0930, "slot-check", NOW) == smc.CLAIMED
    assert _origin_file(origin, "data/tick.txt") == "tick"          # the tick survived
    assert _origin_file(origin, smc.claim_path(SLOT_0930)) is not None


def test_a_late_ticks_rebase_never_conflicts_with_a_claim(repos):
    # The hazard that ruled out data/alerts/state.json as the store: a tick
    # running late rewrites state.json and rebases onto main after the claim.
    origin, seed, a, _ = repos
    (seed / "data" / "alerts" / "state.json").write_text('{"daily": {"sent_count": 3}}\n',
                                                         encoding="utf-8")
    _git(seed, "commit", "--quiet", "-am", "intraday tick (late)")
    assert smc.git_claim(a, SLOT_0930, "chain-watcher", NOW) == smc.CLAIMED
    _git(seed, "pull", "--quiet", "--rebase", "origin", "main")       # the tick's own loop
    _git(seed, "push", "--quiet", "origin", "main")
    assert json.loads(_origin_file(origin, "data/alerts/state.json"))["daily"]["sent_count"] == 3
    assert _origin_file(origin, smc.claim_path(SLOT_0930)) is not None


def test_an_unreachable_origin_is_a_failed_claim(tmp_path):
    lonely = tmp_path / "lonely"
    subprocess.run(["git", "init", "--quiet", str(lonely)], check=True)
    assert smc.git_claim(lonely, SLOT_0930, "slot-check", NOW, attempts=2) == smc.FAILED


# ------------------------------------------- the two checks, one page a slot
class Mail:
    def __init__(self, ok=True):
        self.sent, self.ok = [], ok

    def __call__(self, severity, title, body):
        self.sent.append((severity, title, body))
        return self.ok


class SharedKey:
    """An in-memory stand-in for the claim on main."""
    def __init__(self):
        self.claimed: dict[datetime, str] = {}

    def __call__(self, slot, source):
        if slot in self.claimed:
            return smc.ALREADY
        self.claimed[slot] = source
        return smc.CLAIMED


class Clock:
    def __init__(self, t):
        self.t = t

    def now(self):
        return self.t

    def sleep(self, s):
        self.t += timedelta(seconds=s)


def empty_reader(books, slot):
    return {b: [] for b in books}


def test_watcher_first_then_slot_check_pages_once():
    key, mail = SharedKey(), Mail()
    clock = Clock(SLOT_0930 + timedelta(seconds=40))
    assert watcher.watch(SLOT_0930, BOOKS, empty_reader, mail, now=clock.now, sleep=clock.sleep,
                         claim=key) == 0
    at20 = SLOT_0930 + timedelta(minutes=20)
    assert watcher.check_once(SLOT_0930, BOOKS, empty_reader, mail, now=lambda: at20,
                              claim=key) == 0
    assert [m[0] for m in mail.sent] == ["CRITICAL"]
    assert key.claimed == {SLOT_0930: "chain-watcher"}


def test_the_12_03_shape_no_watcher_so_the_slot_check_pages():
    key, mail = SharedKey(), Mail()
    at20 = SLOT_0930 + timedelta(minutes=20)
    assert watcher.check_once(SLOT_0930, BOOKS, empty_reader, mail, now=lambda: at20,
                              claim=key) == 0
    assert len(mail.sent) == 1
    severity, title, body = mail.sent[0]
    assert severity == "CRITICAL" and title == "Slot 09:30 produced no cycle"
    assert "external slot check" in body and "chain may have stopped" in body
    assert key.claimed == {SLOT_0930: "slot-check"}


def test_a_watcher_that_finds_the_key_taken_does_not_page_again():
    key, mail = SharedKey(), Mail()
    key(SLOT_0930, "slot-check")                     # the external check got there first
    clock = Clock(SLOT_0930 + timedelta(seconds=40))
    assert watcher.watch(SLOT_0930, BOOKS, empty_reader, mail, now=clock.now, sleep=clock.sleep,
                         claim=key) == 0
    assert mail.sent == []


@pytest.mark.parametrize("check", ["watch", "check_once"])
def test_a_failed_claim_still_pages_and_reds_the_run(check):
    mail = Mail()
    failed = lambda slot, source: smc.FAILED  # noqa: E731
    if check == "watch":
        clock = Clock(SLOT_0930 + timedelta(seconds=40))
        code = watcher.watch(SLOT_0930, BOOKS, empty_reader, mail, now=clock.now,
                             sleep=clock.sleep, claim=failed)
    else:
        code = watcher.check_once(SLOT_0930, BOOKS, empty_reader, mail,
                                  now=lambda: SLOT_0930 + timedelta(minutes=20), claim=failed)
    assert code == 1
    assert [m[0] for m in mail.sent][:1] == ["CRITICAL"]


# ---------------------------------------------------- the external verdicts
def test_slot_check_passes_silently_when_the_cycle_is_there():
    mail, key = Mail(), SharedKey()

    def reader(books, slot):
        return {"claude": [rec("2026-12-03T14:32:40Z")], "gpt": []}

    assert watcher.check_once(SLOT_0930, BOOKS, reader, mail,
                              now=lambda: SLOT_0930 + timedelta(minutes=20), claim=key) == 0
    assert mail.sent == [] and key.claimed == {}


def test_slot_check_with_origin_unreadable_reds_and_claims_nothing():
    mail, key = Mail(), SharedKey()
    assert watcher.check_once(SLOT_0930, BOOKS, lambda b, s: None, mail,
                              now=lambda: SLOT_0930 + timedelta(minutes=20), claim=key) == 1
    assert mail.sent == [] and key.claimed == {}


def test_slot_check_respects_a_deliberate_skip():
    mail, key = Mail(), SharedKey()
    skip = json.dumps({"event": "TICK_SKIPPED", "skip_reason": "calendar_unavailable",
                       "timestamp": "2026-12-03T14:32:00+00:00"})
    assert watcher.check_once(SLOT_0930, BOOKS, empty_reader, mail,
                              now=lambda: SLOT_0930 + timedelta(minutes=20),
                              admission=lambda slot: [skip], claim=key) == 0
    assert mail.sent == [] and key.claimed == {}


def test_slot_check_outside_the_session_exits_before_any_read():
    # A Saturday, a holiday ('closed') and a slot at or after an early close.
    assert watcher.main(["--slot-check", "--close-et", "closed"]) == 0


def test_slot_and_slot_check_are_exclusive():
    with pytest.raises(SystemExit):
        watcher.main(["--slot", "2026-12-03T14:30:00Z", "--slot-check"])


def test_the_claim_module_is_the_only_writer_and_writes_one_path():
    src = Path(smc.__file__).read_text(encoding="utf-8")
    # One push, of one commit built from a tree with one added path.
    assert src.count('"push"') == 1
    assert src.count('"update-index", "--add"') == 1
    assert "write_text" not in src and "open(" not in src
