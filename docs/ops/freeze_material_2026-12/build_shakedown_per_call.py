"""Shakedown per-call table (read-only): the recompute tool's own shakedown_obs()
over data/trades/cb_*_2026-12.jsonl rows dated 2026-12-01..2026-12-04, at the
checkout given, plus the per-row fields the contingencies ruling names. Checks
that the tool's per-source/leg figures in the summary of record reproduce.
Usage: python -I shake_table.py <repo> <summary_of_record.json> <out.csv>"""
import csv, json, sys, importlib.util
from pathlib import Path
repo, summ, outp = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
sys.path.insert(0, str(repo))
spec = importlib.util.spec_from_file_location("rc", repo / "scripts/calibration/recompute_2026_12_04.py")
rc = importlib.util.module_from_spec(spec); spec.loader.exec_module(rc)
S = json.load(open(summ, encoding="utf-8"))
cols = ["arm","leg","ref","cycle_id","date","model_expected","model_named","finish_reason","finish_class",
        "latency_s","reasoning_tokens","output_tokens_logged","valid","budget_stop"]
rows, bad = [], 0
for arm in ["cb_sonnet","cb_opus","cb_astra","cb_grok","cb_argon"]:
    model = rc.calib.ARMS[arm]["model"]
    raw = {}
    for line in open(repo/"data"/"trades"/f"{arm}_2026-12.jsonl", encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            if rc.SHAKEDOWN_FROM <= (r.get("date") or "") <= S["through"]:
                raw[r.get("cycle_id") or r.get("timestamp")] = r
    obs = rc.shakedown_obs(arm, S["through"], repo)
    for o in obs:
        cid, leg = o["ref"].rsplit("|", 1); r = raw[cid]
        if leg == "trade":
            fr, fc, mn, vis = r.get("api_finish_reason"), r.get("finish_class"), r.get("model_id_returned"), r.get("output_tokens")
        else:
            fr, fc, mn, vis = r.get("screening_finish_reason"), None, r.get("screening_model_returned"), r.get("screening_tokens")
        rows.append([arm, leg, o["ref"], cid, r.get("date"), model, mn, fr, fc, o["latency_s"], o["reasoning"], vis, o["valid"], o["budget_stop"]])
    # reproduce the summary's shakedown figures
    for leg in ("trade","screen"):
        v = [o for o in obs if o["leg"]==leg and o["valid"]]
        got = {"valid_calls": len(v), "max_reasoning": max((o["reasoning"] or 0) for o in v) if v else None}
        want = S["arms"][arm]["by_source_and_leg"].get(f"shakedown/{leg}", {})
        ok = all(got[k]==want.get(k) for k in got)
        bad += not ok
        print(arm, leg, "rows", sum(1 for o in obs if o["leg"]==leg), got, "summary", {k: want.get(k) for k in got}, "OK" if ok else "MISMATCH")
with open(outp, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(cols); w.writerows(rows)
print("rows", len(rows), "mismatches", bad)
