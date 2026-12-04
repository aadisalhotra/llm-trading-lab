"""The 2026-12-04 recomputation tool: the same rules on more records."""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "recompute", ROOT / "scripts" / "calibration" / "recompute_2026_12_04.py")
rc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rc)


def obs(src, leg, reasoning, latency=10.0, valid=True, budget=False, ref="x"):
    return rc._obs(src, "a", leg, ref, reasoning, latency, valid, budget)


# --------------------------------------------------------------- the rules
def test_d_is_the_formula_rounded_down_to_30():
    assert rc.d_from_overhead(99.0) == 840.0       # the 2026-11-22 derivation
    assert rc.d_from_overhead(98.7) == 840.0
    assert rc.d_from_overhead(122.8) == 810.0      # 1800-720-197.8-60 = 822.2


def test_argon_reasoning_is_recovered_where_the_field_is_absent():
    assert rc.argon_reasoning(364, 10_000, 8_000, 1_636) == 364
    assert rc.argon_reasoning(None, 10_076, 8_338, 1_738) == 0
    assert rc.argon_reasoning(None, 10_400, 8_338, 1_738) == 324
    assert rc.argon_reasoning(None, None, 8_338, 1_738) is None


def test_a_cap_only_rises():
    o = rc.arm_outcome("cb_sonnet", [obs("shakedown", "trade", 300)], 20_480)
    assert o["R"] == 300 and o["cap_recomputed"] == 20_480 and o["cap_after"] == 20_480
    o = rc.arm_outcome("cb_sonnet", [obs("shakedown", "trade", 2_100)], 20_480)
    assert o["cap_recomputed"] == 16_384 + 8_192 and o["cap_after"] == 24_576
    # a lower recomputation never lowers the configured cap
    o = rc.arm_outcome("cb_sonnet", [obs("calibration", "trade", 10)], 24_576)
    assert o["cap_after"] == 24_576


def test_r_is_the_maximum_over_every_source_and_leg():
    o = rc.arm_outcome("cb_opus", [obs("calibration", "trade", 649), obs("shakedown", "screen", 700),
                                   obs("replay", "trade", 500)], 20_480)
    assert o["R"] == 700 and o["R_at"].startswith("shakedown")
    assert set(o["by_source_and_leg"]) == {"calibration/trade", "shakedown/screen", "replay/trade"}


def test_invalid_calls_do_not_set_r():
    o = rc.arm_outcome("cb_opus", [obs("shakedown", "trade", 90_000, valid=False),
                                   obs("shakedown", "trade", 100)], 20_480)
    assert o["R"] == 100 and o["invalid_calls"] == 1


def test_a_budget_stop_leaves_r_unknown_and_moves_the_rung():
    o = rc.arm_outcome("cb_astra", [obs("shakedown", "trade", 100), obs("shakedown", "trade", None,
                                                                        valid=False, budget=True)],
                       20_480)
    assert o["R"] is None and o["ladder"]["rung"] == 3 and o["budget_stops"]


def test_grok_has_no_rung_and_keeps_its_answer_budget():
    o = rc.arm_outcome("cb_grok", [obs("shakedown", "trade", 10_240)], 16_384)
    assert o["ladder"]["rung"] is None and o["cap_after"] == 16_384


# --------------------------------------------------------- the overhead
def _git(repo, *a, env=None):
    subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True,
                   env={**os.environ, **(env or {})})


def test_overhead_reads_in_thread_work_off_the_barrier_only(tmp_path):
    """A venue book's row waits for the barrier; only paper books measure N."""
    repo = tmp_path
    (repo / "data" / "trades").mkdir(parents=True)
    cid = "20261112T203253Z"
    rows = {
        # venue book with no order, written after a 296 s barrier wait
        "gemini": {"model_key": "gemini", "execution_mode": "broker_paper",
                   "timestamp": "2026-11-12T20:38:00+00:00", "api_latency_seconds": 22.0,
                   "screening_latency_seconds": 30.0},
        "deepseek": {"model_key": "deepseek", "execution_mode": "paper",
                     "timestamp": "2026-11-12T20:33:30+00:00", "api_latency_seconds": 9.0,
                     "screening_latency_seconds": 22.0},
    }
    for mk, r in rows.items():
        r.update(date="2026-11-12", cycle_id=cid, fetch_started_at="2026-11-12T20:32:30+00:00",
                 executions=[])
        (repo / "data" / "trades" / f"{mk}_2026-11.jsonl").write_text(json.dumps(r) + "\n",
                                                                      encoding="utf-8")
    _git(repo, "init", "-q")
    _git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "add", ".")
    when = "2026-11-12T20:38:20+00:00"
    _git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m",
         "intraday tick 2026-11-12T20:38:20Z",
         env={"GIT_COMMITTER_DATE": when, "GIT_AUTHOR_DATE": when})
    ticks = rc.overhead_per_tick(repo, "2026-11-06", "2026-11-30")
    assert len(ticks) == 1
    t = ticks[0]
    assert t["P"] == 23.0                         # 20:32:30 -> 20:32:53
    assert t["N"] == pytest.approx(6.0, abs=0.1)  # deepseek: 37 s - 22 - 9; gemini ignored
    assert t["Q1"] == 20.0
    assert t["O"] == pytest.approx(49.0, abs=0.1)


# ------------------------------------------------ calibration, as recorded
@pytest.mark.parametrize("arm, r", [("cb_sonnet", 537), ("cb_opus", 649), ("cb_astra", 232),
                                    ("cb_grok", 10_462)])
def test_calibration_r_matches_the_recorded_outcome(arm, r):
    """calibration_outcomes_record_2026-11-26.md: the tool's R over the calls
    that count. The recomputation's calibration source reproduces it."""
    o = rc.arm_outcome(arm, rc.calibration_obs(arm), 20_480)
    assert o["R"] == r


def test_the_timeout_only_rises_and_never_exceeds_d(monkeypatch):
    monkeypatch.setattr(rc, "current_config", lambda: {
        "caps": {a: 20_480 for a in rc.calib.ARMS} | {"cb_grok": 16_384},
        "timeout_s": 300.0, "D_s": 840.0})
    monkeypatch.setattr(rc, "calibration_obs", lambda arm: [obs("calibration", "trade", 1, 250.0)])
    monkeypatch.setattr(rc, "shakedown_obs", lambda arm, through, repo=None: [])
    monkeypatch.setattr(rc, "overhead_per_tick", lambda repo, a, b: [
        {"cycle_id": "c", "date": "2026-12-02", "P": 90.0, "N": 10.0, "Q1": 22.8, "O": 122.8,
         "books": 11}])
    s = rc.recompute([], "2026-12-04")
    assert s["D"] == {"now": 840.0, "recomputed": 810.0, "after": 810.0}
    # 250 s x 1.4 = 350 -> 360, under the new D
    assert s["timeout"]["after"] == 360.0
    assert {c["value"] for c in s["corrections"]} == {"D", "timeout"}


def test_d_never_rises(monkeypatch):
    monkeypatch.setattr(rc, "current_config", lambda: {
        "caps": {a: 20_480 for a in rc.calib.ARMS}, "timeout_s": 300.0, "D_s": 810.0})
    monkeypatch.setattr(rc, "calibration_obs", lambda arm: [])
    monkeypatch.setattr(rc, "shakedown_obs", lambda arm, through, repo=None: [])
    monkeypatch.setattr(rc, "overhead_per_tick", lambda repo, a, b: [
        {"cycle_id": "c", "date": "2026-11-16", "P": 50.0, "N": 3.0, "Q1": 20.0, "O": 73.0,
         "books": 6}])
    s = rc.recompute([], "2026-12-04")
    assert s["D"]["recomputed"] == 870.0 and s["D"]["after"] == 810.0


def test_the_tool_is_read_only():
    src = (ROOT / "scripts" / "calibration" / "recompute_2026_12_04.py").read_text(encoding="utf-8")
    assert "settings.json\").write" not in src and "write_text" in src   # only --out
    assert src.count("write_text(") == 1
