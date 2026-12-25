"""The go-live transition script: what it writes, what it refuses, and that a failure changes nothing."""
from __future__ import annotations

import json
import stat
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import pytest

from scripts import golive_transition as gt
from src import config_loader as cl
from src.portfolio import portfolio as pf
from tests.go_records import FAILED, gates, gates_for

ROOT = Path(__file__).resolve().parents[1]
SHIPPED = (ROOT / "config" / "settings.json").read_bytes()
SETTINGS = json.loads(SHIPPED)
ARMS = ["cb_sonnet", "cb_opus", "cb_astra", "cb_grok", "cb_argon"]
SNAPS = list(gt.SNAPSHOTS)
FIVE = [*ARMS[:4], "gemini"]
SAT = datetime(2027, 1, 2, 15, 0, tzinfo=timezone.utc)
SLOT = datetime(2027, 1, 4, 9, 30, tzinfo=cl.EASTERN)


def _git(repo, *args):
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.autocrlf=false", *args],
                          cwd=repo, check=True, capture_output=True, text=True).stdout.strip()


def tree(root: Path) -> dict[str, bytes]:
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in sorted(root.rglob("*"))
            if p.is_file() and ".git" not in p.parts}


@pytest.fixture
def world(tmp_path):
    root = tmp_path / "repo"
    (root / "config").mkdir(parents=True)
    (root / "config" / "settings.json").write_bytes(SHIPPED)
    state, perf = root / "data" / "state", root / "data" / "performance"
    state.mkdir(parents=True), perf.mkdir(), (root / "data" / "state_archive").mkdir()
    for b in [*ARMS, *SNAPS, "deepseek"]:
        venue, big = b in ARMS, b == "deepseek"
        (state / f"{b}.json").write_text(json.dumps({
            "model_key": b, "cash": 99_000.0 if big else 12.5, "halted": False,
            "inception_value": 100_000.0 if big else 2000.0, "inception_date": "2026-04-08" if big else "2026-12-07",
            "last_updated": "2026-12-31 21:20:00", "holdings": {}, "intraday": {}, "unsettled_cash": [],
            "inception_epoch": "broker_paper" if venue else "paper"}), encoding="utf-8")
        (perf / f"{b}.jsonl").write_text(json.dumps(
            {"date": "2026-12-31", "total_value": 2001.25, "cash": 12.5}) + "\n", encoding="utf-8")
    _git(tmp_path, "init", "-q", str(root))
    _git(root, "add", "-A")
    _git(root, "commit", "-qm", "eod")
    return root


LINEUPS = {5: ",".join(FIVE), 4: ",".join([*FIVE[:4], "excluded"])}


def go(root, books=5, now=SAT, strict=True, decided_on="2027-01-02", authority="H-RES-1; H-OPS-1", idle=None, results=None):
    lineup = LINEUPS.get(books, books)
    results = gates_for(lineup.split(",")) if results is None else results
    return gt.run(root, root, lineup=lineup, gates=results, decided_on=decided_on, authority=authority, strict=strict, now=now,
                  idle_cash=idle or ("2000.00" if books == 4 else "0.00"))


@pytest.mark.parametrize("books, lineup", [(5, FIVE), (4, FIVE[:4])])
def test_the_whole_transition(world, books, lineup):
    before = tree(world)
    out = go(world, books)
    after = tree(world)
    for b in [*ARMS, *SNAPS]:
        folder = "venue" if b in ARMS else "paper"
        archived = f"data/state_archive/{folder}_epoch_2026-12-31/{b}.json"
        assert after[archived] == before[f"data/state/{b}.json"]
        assert not (world / archived).stat().st_mode & stat.S_IWRITE
    for b in lineup:
        s = json.loads(after[f"data/state/{b}.json"])
        assert (s["inception_epoch"], s["cash"], s["inception_value"], s["holdings"], s["inception_date"]) \
            == ("live", 2000.0, 2000.0, {}, "2027-01-04")
    assert {p for p in after if p.startswith("data/state/")} \
        == {f"data/state/{b}.json" for b in [*lineup, "deepseek"]} | {"data/state/go_live.json"}
    # Everything else is untouched, and the paths to commit are exactly what changed.
    changed = {p for p in before.keys() | after.keys() if before.get(p) != after.get(p)}
    assert changed == set(out["paths_to_commit"])
    record = json.loads(after["data/state/go_live.json"])
    assert record["cohort"] == lineup and record["gates"] == gates_for(lineup)
    assert record["idle_cash_usd"] == {5: "0.00", 4: "2000.00"}[books]
    assert out["verify"]["account_cash_expected"] == 10500
    assert (out["verify"]["reserve"], out["verify"]["idle_cash"]) == (500, {5: 0, 4: 2000}[books])
    assert out["verify"]["live_cash"] == 2000.0 * books
    closes = [s for s in out["steps"] if s["kind"] == "series_close"]
    assert len(closes) == 10 and all(s["result"]["terminal_equity"] == 2001.25 for s in closes)


def test_four_books_in_an_account_never_funded_for_the_fifth(world):
    v = go(world, 4, idle="0.00")["verify"]
    assert (v["registered_capital_base"], v["idle_cash"], v["account_cash_expected"]) == (8000, 0, 8500)


@pytest.mark.parametrize("books, idle", [(5, "2000.00"), (4, "2500.00"), (4, "4000.00")])
def test_an_idle_figure_the_lab_would_refuse_writes_nothing(world, books, idle):
    before = tree(world)
    with pytest.raises(gt.Refused, match="idle_cash_usd"):
        go(world, books, idle=idle)
    assert tree(world) == before


@pytest.mark.parametrize("target, fallback", list(SETTINGS["go_live"]["fallbacks"].items()))
def test_a_fallback_closes_december_and_starts_a_fresh_live_book(world, monkeypatch, target, fallback):
    before = tree(world)
    lineup = [fallback if b == target else b for b in FIVE]
    out = go(world, ",".join(lineup))
    after = tree(world)
    assert out["verify"]["live_books"] == lineup and out["verify"]["account_cash_expected"] == 10500
    assert json.loads(after["data/state/go_live.json"])["cohort"] == lineup
    # Its December book is closed and archived byte for byte, like every other; so is the target's.
    for b, folder in ((fallback, "paper"), (target, "venue")):
        assert after[f"data/state_archive/{folder}_epoch_2026-12-31/{b}.json"] == before[f"data/state/{b}.json"]
        close = [s for s in out["steps"] if (s["kind"], s["book"]) == ("series_close", b)]
        assert len(close) == 1 and close[0]["result"]["terminal_equity"] == 2001.25
    fresh = json.loads(after[f"data/state/{fallback}.json"])
    assert (fresh["inception_epoch"], fresh["cash"], fresh["holdings"], fresh["inception_date"]) == ("live", 2000.0, {}, "2027-01-04")
    assert f"data/state/{target}.json" not in after
    assert {p for p in before.keys() | after.keys() if before.get(p) != after.get(p)} == set(out["paths_to_commit"])
    # The December book cannot come back as the live one.
    monkeypatch.setattr(pf, "STATE_DIR", world / "data" / "state")
    live = gt.as_live(SETTINGS, world / "data" / "state" / "go_live.json", SLOT)
    monkeypatch.setattr(pf, "load_settings", lambda: live)
    assert pf.load_portfolio(fallback).cash == 2000.0
    (world / "data" / "state" / f"{fallback}.json").write_bytes(before[f"data/state/{fallback}.json"])
    with pytest.raises(pf.InceptionEpochError):
        pf.load_portfolio(fallback)


def test_a_fallback_and_two_arms_left_out(world):
    v = go(world, "claude,excluded,cb_astra,excluded,gemini", idle="2000.00")["verify"]
    assert v["live_books"] == ["claude", "cb_astra", "gemini"]
    assert (v["registered_capital_base"], v["idle_cash"], v["account_cash_expected"]) == (6000, 2000, 8500)


@pytest.mark.parametrize("lineup", ["cb_sonnet,cb_opus,cb_astra,cb_grok", "claude_opus,cb_opus,cb_astra,cb_grok,gemini",
                                    "cb_sonnet,cb_opus,cb_astra,cb_grok,cb_argon"])
def test_a_lineup_the_lab_would_refuse_writes_nothing(world, lineup):
    before = tree(world)
    with pytest.raises(gt.Refused, match="one choice for each arm"):
        go(world, lineup)
    assert tree(world) == before


@pytest.mark.parametrize("lineup, results, text", [
    (LINEUPS[5], gates(cb_opus=FAILED), "not what the gate results give"),
    (LINEUPS[4], gates(), "not what the gate results give"), (LINEUPS[5], {}, "every book's results"),
    ("cb_sonnet,cb_opus,excluded,excluded,excluded", gates_for(FIVE[:2]), "Research ruling")])
def test_a_lineup_the_gates_do_not_give_writes_nothing(world, lineup, results, text):
    before = tree(world)
    with pytest.raises(gt.Refused, match=text):
        go(world, lineup, results=results)
    assert tree(world) == before


def test_the_gates_come_from_a_file(world, tmp_path, monkeypatch):
    args = ["--dry-run", "--work", str(tmp_path / "copy"), "--source", str(world), "--lineup", LINEUPS[5], "--idle-cash", "0.00",
            "--decided-on", "2027-01-02", "--authority", "x", "--gates", str(tmp_path / "gates.json")]
    assert gt.main(args) == 2                                                    # no such file
    (tmp_path / "gates.json").write_text(json.dumps(gates()), encoding="utf-8")
    seen = {}
    monkeypatch.setattr(gt, "_dry_root", lambda work, source: work)
    monkeypatch.setattr(gt, "run", lambda *a, **kw: seen.update(kw) or {"mode": "dry_run", "steps": [], "notes": [],
                                                                        "verify": {"live_books": FIVE, "live_cash": 1.0}})
    assert gt.main(args) == 0 and seen["gates"] == gates() and seen["lineup"] == LINEUPS[5]


def test_a_live_book_is_refused_on_paper_and_a_paper_book_in_live_mode(world, monkeypatch):
    """The two halves cannot come apart: either one alone places no order."""
    go(world)
    monkeypatch.setattr(pf, "STATE_DIR", world / "data" / "state")
    live = gt.as_live(SETTINGS, world / "data" / "state" / "go_live.json", SLOT)
    monkeypatch.setattr(pf, "load_settings", lambda: SETTINGS)                    # books, no record
    with pytest.raises(pf.InceptionEpochError):
        pf.load_portfolio("cb_sonnet")
    archived = world / "data" / "state_archive" / "venue_epoch_2026-12-31" / "cb_sonnet.json"
    (world / "data" / "state" / "cb_sonnet.json").write_bytes(archived.read_bytes())
    monkeypatch.setattr(pf, "load_settings", lambda: live)                        # record, no book
    with pytest.raises(pf.InceptionEpochError):
        pf.load_portfolio("cb_sonnet")


@pytest.mark.parametrize("now, text", [
    (datetime(2026, 12, 31, 20, 59, tzinfo=timezone.utc), "has not finished"),
    (datetime(2027, 1, 4, 14, 30, tzinfo=timezone.utc), "has passed")])
def test_it_runs_only_between_the_close_and_the_slot(world, now, text):
    before = tree(world)
    with pytest.raises(gt.Refused, match=text):
        go(world, now=now)
    assert tree(world) == before


def _drop_row(w): (w / "data/performance/gpt.jsonl").write_text("", encoding="utf-8")
def _drop_state(w): (w / "data/state/cb_argon.json").unlink()
def _old_record(w): (w / "data/state/go_live.json").write_text("{}", encoding="utf-8")
def _old_archive(w): (w / "data/state_archive/paper_epoch_2026-12-31").mkdir()
def _dirty(w): (w / "data/state/cb_opus.json").write_bytes((w / "data/state/cb_opus.json").read_bytes() + b"\n")


@pytest.mark.parametrize("spoil", [_drop_row, _drop_state, _old_record, _old_archive, _dirty])
def test_it_refuses_and_changes_nothing(world, spoil):
    spoil(world)
    before = tree(world)
    with pytest.raises(gt.Refused):
        go(world)
    assert tree(world) == before


@pytest.mark.parametrize("kw", [{"authority": " "}, {"decided_on": "soon"}])
def test_a_go_needs_a_date_and_an_authority(world, kw):
    before = tree(world)
    with pytest.raises((gt.Refused, ValueError)):
        go(world, **kw)
    assert tree(world) == before


@pytest.mark.parametrize("fail_at", [1, 3, 5])
def test_a_failure_partway_restores_every_byte(world, monkeypatch, fail_at):
    before, real, n = tree(world), pf.save_portfolio, []

    def save(p):
        n.append(1)
        if len(n) == fail_at:
            raise OSError("disk")
        real(p)
    monkeypatch.setattr(pf, "save_portfolio", save)
    with pytest.raises(OSError):
        go(world)
    assert tree(world) == before
    monkeypatch.setattr(pf, "save_portfolio", real)
    assert go(world)["verify"]["live_cash"] == 10000.0                            # and it can be run again


def test_a_second_run_is_refused(world):
    go(world)
    before = tree(world)
    with pytest.raises(gt.Refused):
        go(world)
    assert tree(world) == before


def test_a_dry_run_can_be_made_before_the_close(world):
    _drop_row(world)
    out = go(world, now=datetime(2026, 12, 24, 17, 0, tzinfo=timezone.utc), strict=False)
    assert out["mode"] == "dry_run" and any("has not finished" in n for n in out["notes"])


def test_no_venue_client_is_reachable():
    src = (ROOT / "scripts" / "golive_transition.py").read_text(encoding="utf-8")
    assert "BrokerClient" not in src and "urllib" not in src and "requests" not in src
