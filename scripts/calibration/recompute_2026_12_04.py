"""The 2026-12-04 recomputation: the same rules on more records.

Governing texts: calibration_contingencies_ruling_2026-11-21.md section 4.4
(the allowance rule, the ladder and the timeout derivation run once more, at
the close of 2026-12-04, on calibration's calls together with the shakedown's
production calls; a correction can only raise a cap or the timeout; a budget
stop leaves R unknown and moves the arm a rung; each correction has a ledger
entry); deadline_overhead_ruling_2026-11-22.md section 2 (D recomputed on the
largest overhead in November and the shakedown together, so D can only fall,
and the timeout's cap falls with it); grok_cap_and_argon_reasoning_ruling_
2026-11-27.md section 2 item 4 and h_res_24_rulings_2026-11-30.md section 2
(Argon: where the thoughts field is absent, reasoning = total - prompt -
candidates); h_res_28_rulings_2026-12-02.md section 2.3 (every valid replay
call enters). Hub H-OPS-65.

Read-only. It reads the committed calibration tables, the shakedown's decision
logs on main, the git log for tick commit times, and any replay call files
given; it prints and writes one JSON summary. It changes no configuration: a
value that moves is reported as a correction for the hub, with the record that
caused it.

Sources and validity
  calibration  docs/ops/calibration_2026-11-25/<arm>_calls.jsonl, the record that
               counts per call (calibrate_refreshed_arms.latest_records); valid =
               class "valid" naming the configured model. Both legs, both
               settings (the tool's own R used the omitted calls; the sent calls
               are valid calls of the same arm and can only raise R).
  shakedown    data/trades/<arm>_2026-12.jsonl, rows dated 2026-12-01..2026-12-04.
               Decision leg valid = api_success and finish_class "normal" and the
               configured model named; screening leg valid = a normal screening
               finish naming the configured model. Latency = api_latency_seconds
               and screening_latency_seconds.
  replay       JSONL files from the H-RES-28 replay (replay_claude.py), valid =
               class "valid" naming the configured model; set-aside calls count
               if valid (they are calls), and are flagged in the counts.

Usage
  python scripts/calibration/recompute_2026_12_04.py \
      [--replay <calls.jsonl> ...] [--through 2026-12-04] [--out <summary.json>]
"""
from __future__ import annotations

import argparse
import glob
import importlib.util
import json
import math
import subprocess
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

_spec = importlib.util.spec_from_file_location(
    "calib", ROOT / "scripts" / "calibration" / "calibrate_refreshed_arms.py")
calib = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(calib)

CALIBRATION_DIR = ROOT / "docs" / "ops" / "calibration_2026-11-25"
SHAKEDOWN_FROM = "2026-12-01"
NOVEMBER_FROM = "2026-11-06"          # the venue record the 99 s came from began here
PUSH_WORST_S = 75.0                   # H-OPS-14: worst-case push added to the overhead
SLOT_S, BARRIER_S, MARGIN_S = 1800, 720, 60
EASTERN = ZoneInfo("America/New_York")

# Normal finishes per arm on the screening leg (the decision leg carries finish_class).
NORMAL_FINISH = {"cb_sonnet": {"end_turn"}, "cb_opus": {"end_turn"}, "cb_astra": {"stop"},
                 "cb_grok": {"stop"}, "cb_argon": {"STOP"}}
TRUNCATED_FINISH = {"cb_sonnet": {"max_tokens"}, "cb_opus": {"max_tokens"},
                    "cb_astra": {"length"}, "cb_grok": {"length"}, "cb_argon": {"MAX_TOKENS"}}


# ----------------------------------------------------------- current config
def current_config() -> dict[str, Any]:
    """The values in force now, read from the code and settings."""
    from src.adapters import anthropic_adapter, base, gemini_adapter, openai_adapter, xai_adapter
    settings = json.loads((ROOT / "config" / "settings.json").read_text(encoding="utf-8"))
    return {
        "caps": {"cb_sonnet": anthropic_adapter.REFRESHED_MAX_TOKENS,
                 "cb_opus": anthropic_adapter.REFRESHED_MAX_TOKENS,
                 "cb_astra": openai_adapter.REFRESHED_MAX_COMPLETION_TOKENS,
                 "cb_grok": xai_adapter.REFRESHED_MAX_TOKENS,
                 "cb_argon": gemini_adapter.REFRESHED_MAX_OUTPUT_TOKENS},
        "timeout_s": float(base.API_CALL_TIMEOUT_SECONDS),
        "D_s": float(settings["tick_deadline"]["seconds"]),
    }


# ------------------------------------------------------------------ records
def _obs(source: str, arm: str, leg: str, ref: str, reasoning: int | None, latency: float | None,
         valid: bool, budget_stop: bool, flags: str = "") -> dict[str, Any]:
    return {"source": source, "arm": arm, "leg": leg, "ref": ref, "reasoning": reasoning,
            "latency_s": latency, "valid": valid, "budget_stop": budget_stop, "flags": flags}


def calibration_obs(arm: str) -> list[dict[str, Any]]:
    model = calib.ARMS[arm]["model"]
    recs = [json.loads(l) for l in (CALIBRATION_DIR / f"{arm}_calls.jsonl").read_text(
        encoding="utf-8").splitlines() if l.strip()]
    out = []
    for r in calib.latest_records(recs).values():
        valid = r["cls"] == calib.VALID and r.get("model_named") == model
        out.append(_obs("calibration", arm, r["leg"], f"{r['input_id']}|{r['leg']}|{r['setting']}",
                        r.get("reasoning_tokens"), r.get("latency_s"), valid,
                        r["cls"] == calib.BUDGET))
    return out


def argon_reasoning(thoughts, total, prompt, candidates) -> int | None:
    """H-RES-24 section 2: the reported count, else total - prompt - candidates."""
    if thoughts is not None:
        return int(thoughts)
    if None in (total, prompt, candidates):
        return None
    return int(total) - int(prompt) - int(candidates)


def shakedown_obs(arm: str, through: str, repo: Path = ROOT) -> list[dict[str, Any]]:
    model = calib.ARMS[arm]["model"]
    out = []
    for f in sorted(glob.glob(str(repo / "data" / "trades" / f"{arm}_2026-12.jsonl"))):
        for line in open(f, encoding="utf-8"):
            if not line.strip():
                continue
            r = json.loads(line)
            if not (SHAKEDOWN_FROM <= (r.get("date") or "") <= through):
                continue
            cid = r.get("cycle_id") or r.get("timestamp")
            # decision leg
            if arm == "cb_argon":
                reas = argon_reasoning(r.get("thoughts_tokens"), r.get("total_token_count"),
                                       r.get("prompt_token_count"), r.get("candidates_token_count"))
            else:
                reas = r.get("thoughts_tokens")
            fc = r.get("finish_class")
            budget = bool(r.get("decision_truncated")) or fc == "truncated" or \
                r.get("api_error_class") == "DECISION_TRUNCATED"
            valid = bool(r.get("api_success")) and fc == "normal" and \
                r.get("model_id_returned") == model
            out.append(_obs("shakedown", arm, "trade", f"{cid}|trade", reas,
                            r.get("api_latency_seconds"), valid, budget))
            # screening leg (present when the screen ran)
            sfr = r.get("screening_finish_reason")
            if sfr is None and r.get("screening_latency_seconds") is None:
                continue
            if arm == "cb_argon":
                sreas = argon_reasoning(r.get("screening_thoughts_tokens"),
                                        r.get("screening_total_token_count"),
                                        r.get("screening_prompt_token_count"),
                                        r.get("screening_candidates_token_count"))
            else:
                sreas = r.get("screening_thoughts_tokens")
            svalid = sfr in NORMAL_FINISH[arm] and r.get("screening_model_returned") == model
            out.append(_obs("shakedown", arm, "screen", f"{cid}|screen", sreas,
                            r.get("screening_latency_seconds"), svalid,
                            sfr in TRUNCATED_FINISH[arm]))
    return out


def replay_obs(arm: str, paths: list[Path]) -> list[dict[str, Any]]:
    model = calib.ARMS[arm]["model"]
    out = []
    for p in paths:
        for line in p.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get("arm") != arm:
                continue
            valid = r.get("cls") == calib.VALID and r.get("model_named") == model
            out.append(_obs("replay", arm, "trade",
                            f"{r['input_id']}|{r['set']}|run{r.get('pair_run', 1)}",
                            r.get("reasoning_tokens"), r.get("latency_s"), valid,
                            r.get("cls") == calib.BUDGET,
                            "set_aside" if r.get("set_aside") else ""))
    return out


# --------------------------------------------------------------- the rules
def arm_outcome(arm: str, obs: list[dict[str, Any]], current_cap: int) -> dict[str, Any]:
    spec = calib.ARMS[arm]
    valid = [o for o in obs if o["valid"] and o["reasoning"] is not None]
    budget = [o for o in obs if o["budget_stop"]]
    top = max(valid, key=lambda o: o["reasoning"], default=None)
    R = None if budget else (top["reasoning"] if top else 0)
    ladder = calib.ladder(spec, R)
    new_cap = ladder.get("cap")
    by_source = {}
    for src in ("calibration", "shakedown", "replay"):
        for leg in ("trade", "screen"):
            v = [o for o in valid if o["source"] == src and o["leg"] == leg]
            if v:
                m = max(v, key=lambda o: o["reasoning"])
                by_source[f"{src}/{leg}"] = {"valid_calls": len(v), "max_reasoning": m["reasoning"],
                                             "at": m["ref"],
                                             "zero_reasoning": sum(1 for o in v if o["reasoning"] == 0)}
    lat = [o for o in obs if o["valid"] and o["latency_s"] is not None]
    slow = max(lat, key=lambda o: o["latency_s"], default=None)
    return {
        "arm": arm, "model": spec["model"], "R": R,
        "R_at": None if budget or top is None else f"{top['source']} {top['ref']}",
        "budget_stops": [f"{o['source']} {o['ref']}" for o in budget],
        "ladder": ladder, "cap_now": current_cap,
        "cap_recomputed": new_cap if new_cap is not None else None,
        # A correction can only raise a cap (section 4.4 item 2).
        "cap_after": max(current_cap, new_cap) if new_cap is not None else current_cap,
        "by_source_and_leg": by_source,
        "invalid_calls": sum(1 for o in obs if not o["valid"]),
        "set_aside_valid_calls": sum(1 for o in valid if o["flags"] == "set_aside"),
        "slowest_valid_s": slow["latency_s"] if slow else None,
        "slowest_valid_at": f"{slow['source']} {slow['ref']}" if slow else None,
        "_latencies": [o["latency_s"] for o in lat],
    }


def et_day_bounds(since: str, through: str) -> tuple[str, str]:
    """The git log bounds for the ET trading days `since`..`through`, whole days:
    <since>T00:00:00 and <through + 1 day>T00:00:00 in America/New_York, each
    written with its UTC offset (hub H-OPS-77).

    Until 2026-12-05 the tool passed --since=<bare date>. Git completes a bare
    date with the CURRENT time of day, so the result depended on when the tool
    ran: the summary of record of 2026-12-04 (bcfc794a..., run at 18:42 ET)
    dropped every tick of 2026-11-06 (236 ticks, not 249). An explicit offset
    also makes the bound independent of the machine's own time zone."""
    lo = datetime.strptime(since, "%Y-%m-%d").replace(tzinfo=EASTERN)
    hi = (datetime.strptime(through, "%Y-%m-%d") + timedelta(days=1)).replace(tzinfo=EASTERN)
    return lo.isoformat(), hi.isoformat()


def overhead_per_tick(repo: Path, since: str, through: str) -> list[dict[str, Any]]:
    """O = P + N + Q1 per tick (H-OPS-14 / deadline_overhead_ruling section 1):
    P  = Executor creation (cycle_id) - pipeline start (fetch_started_at)
    N  = max over the books OFF the venue barrier (execution_mode "paper": DeepSeek,
         and the cb_* books in the shakedown) of (row written - cycle start -
         screening latency - decision latency): the in-thread work. A venue
         book's row is written after the cross-book barrier, so its residual
         holds the wait for the slowest book (2026-11-12 20:32Z: Gemini, no
         order, 272 s = Grok's 296 s call) and is not overhead. This is the
         basis of the 99 s (H-OPS-10: "DeepSeek in-thread max 12").
    Q1 = the tick's commit on main - the last row written."""
    def ts(s):
        d = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
        return d if d.tzinfo else d.replace(tzinfo=timezone.utc)

    cyc: dict[str, list[dict]] = defaultdict(list)
    for f in glob.glob(str(repo / "data" / "trades" / "*_2026-1[12].jsonl")):
        for line in open(f, encoding="utf-8"):
            if not line.strip():
                continue
            r = json.loads(line)
            if not (since <= (r.get("date") or "") <= through):
                continue
            if not r.get("cycle_id") or not r.get("fetch_started_at") or \
                    r.get("api_latency_seconds") is None:
                continue
            cyc[r["cycle_id"]].append(r)
    lo, hi = et_day_bounds(since, through)
    log = subprocess.run(["git", "-C", str(repo), "log", "HEAD", f"--since={lo}", f"--until={hi}",
                          "--format=%cI|%s"], capture_output=True, text=True).stdout.splitlines()
    commits = sorted(ts(c.split("|")[0]) for c in log if "intraday tick" in c.split("|", 1)[1])
    out = []
    for cid, rows in cyc.items():
        start = ts(rows[0]["fetch_started_at"])
        c0 = datetime.strptime(cid, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
        P = (c0 - start).total_seconds()
        resid = [(ts(r["timestamp"]) - c0).total_seconds() - (r.get("screening_latency_seconds") or 0)
                 - (r.get("api_latency_seconds") or 0)
                 for r in rows if r.get("execution_mode") == "paper"]
        N = max(resid) if resid else 0.0
        last_row = max(ts(r["timestamp"]) for r in rows)
        commit = next((c for c in commits if c >= last_row), None)
        if commit is None or (commit - last_row).total_seconds() > 1200:
            continue
        Q1 = (commit - last_row).total_seconds()
        out.append({"cycle_id": cid, "date": rows[0]["date"], "P": round(P, 1), "N": round(N, 1),
                    "Q1": round(Q1, 1), "O": round(P + N + Q1, 1), "books": len(rows)})
    return sorted(out, key=lambda o: o["cycle_id"])


def d_from_overhead(o_max: float) -> float:
    """D = 1800 - 720 - (O + 75) - 60, rounded down to 30 s."""
    raw = SLOT_S - BARRIER_S - (o_max + PUSH_WORST_S) - MARGIN_S
    return math.floor(raw / 30.0) * 30.0


def recompute(replay: list[Path], through: str, repo: Path = ROOT) -> dict[str, Any]:
    cfg = current_config()
    arms = {}
    for arm in calib.ARMS:
        obs = calibration_obs(arm) + shakedown_obs(arm, through, repo) + replay_obs(arm, replay)
        arms[arm] = arm_outcome(arm, obs, cfg["caps"][arm])
    ticks = overhead_per_tick(repo, NOVEMBER_FROM, through)
    nov = [t for t in ticks if t["date"] < SHAKEDOWN_FROM]
    shk = [t for t in ticks if t["date"] >= SHAKEDOWN_FROM]
    o_max = max((t["O"] for t in ticks), default=None)
    worst = max(ticks, key=lambda t: t["O"], default=None)
    d_new = d_from_overhead(o_max) if o_max is not None else cfg["D_s"]
    d_after = min(cfg["D_s"], d_new)                     # D can only fall
    lat = [x for a in arms.values() for x in a.pop("_latencies")]
    t_new = calib.derived_timeout(lat, False, d_after)
    t_after = min(max(cfg["timeout_s"], t_new), d_after)  # only rises; never above D
    corrections = []
    for a in arms.values():
        if a["cap_after"] != a["cap_now"]:
            corrections.append({"value": f"{a['arm']} cap", "before": a["cap_now"],
                                "after": a["cap_after"], "record": a["R_at"] or a["budget_stops"]})
    if d_after != cfg["D_s"]:
        corrections.append({"value": "D", "before": cfg["D_s"], "after": d_after,
                            "record": worst["cycle_id"] if worst else None})
    if t_after != cfg["timeout_s"]:
        slow = max(arms.values(), key=lambda a: a["slowest_valid_s"] or 0)
        corrections.append({"value": "timeout", "before": cfg["timeout_s"], "after": t_after,
                            "record": slow["slowest_valid_at"]})
    return {
        "through": through, "current": cfg, "arms": arms,
        "overhead": {"ticks": len(ticks), "november_ticks": len(nov), "shakedown_ticks": len(shk),
                     "november_max_O": max((t["O"] for t in nov), default=None),
                     "shakedown_max_O": max((t["O"] for t in shk), default=None),
                     "max_O": o_max, "max_O_at": worst["cycle_id"] if worst else None,
                     "push_worst_s": PUSH_WORST_S},
        "D": {"now": cfg["D_s"], "recomputed": d_new, "after": d_after},
        "timeout": {"now": cfg["timeout_s"], "recomputed": t_new, "after": t_after,
                    "valid_latencies": len(lat)},
        "corrections": corrections,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--replay", nargs="*", default=[], help="replay call files (JSONL)")
    ap.add_argument("--through", default="2026-12-04", help="last shakedown date included")
    ap.add_argument("--out", help="write the summary JSON here")
    args = ap.parse_args(argv)
    summary = recompute([Path(p) for p in args.replay], args.through)
    text = json.dumps(summary, indent=2, default=str)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
