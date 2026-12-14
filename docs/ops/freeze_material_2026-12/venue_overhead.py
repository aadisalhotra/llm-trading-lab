"""H-RES-35 s1.1 / hub H-OPS-75 item 1: venue-side work on the snapshots' venue
ticks 2026-12-01..04, added tick by tick to O = P + N + Q1 (the recompute tool's
own function, imported from the repo). Read-only.

V  = fetch_started_at - the (V) shadow check's start stamp for that boundary
     (the check runs immediately before the fetch stamp, outside P).
S  = last venue-book row written - max over venue books of
     (cycle start + screening latency + decision latency).
     Upper bound on the venue work after the last venue book's call returned:
     it also holds that book's in-thread work before and after its call (stop
     sweep included), the barrier release, submission, polling by order id,
     and the fill waits (which the ruling excludes). Conservative by design.
"""
import glob, json, sys, importlib.util
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(sys.argv[1])
spec = importlib.util.spec_from_file_location("rc", REPO / "scripts/calibration/recompute_2026_12_04.py")
rc = importlib.util.module_from_spec(spec); sys.path.insert(0, str(REPO)); spec.loader.exec_module(rc)

def ts(s):
    d = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)

O = {t["cycle_id"]: t for t in rc.overhead_per_tick(REPO, "2026-11-30", "2026-12-04")}  # bare --since drops the start date before now-time; 11-30 rows unused
venue = defaultdict(list)
for f in glob.glob(str(REPO / "data/trades/*_2026-12.jsonl")):
    for l in open(f, encoding="utf-8"):
        if not l.strip(): continue
        r = json.loads(l)
        if "2026-12-01" <= (r.get("date") or "") <= "2026-12-04" and r.get("cycle_id") \
                and r.get("execution_mode") == "broker_paper":
            venue[r["cycle_id"]].append(r)
vstarts = sorted({ts(json.loads(l)["timestamp"]) for l in open(REPO / "data/admission/venue_check/2026-12.jsonl", encoding="utf-8") if l.strip()})

out = []
for cid, rows in sorted(venue.items()):
    c0 = datetime.strptime(cid, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
    fs = ts(rows[0]["fetch_started_at"]) if rows[0].get("fetch_started_at") else None
    v = [s for s in vstarts if fs and 0 <= (fs - s).total_seconds() <= 300]
    V = round((fs - max(v)).total_seconds(), 1) if v else None
    call_end = max(c0.timestamp() + (r.get("screening_latency_seconds") or 0) + (r.get("api_latency_seconds") or 0) for r in rows)
    last = max(ts(r["timestamp"]).timestamp() for r in rows)
    S = round(last - call_end, 1)
    orders = [e for r in rows for e in (r.get("executions") or []) if e.get("broker_order")]
    t = O.get(cid)
    rec = {"cycle_id": cid, "venue_books": len(rows), "venue_orders": len(orders), "V": V, "S": S,
           "O": t and t["O"], "P": t and t["P"], "N": t and t["N"], "Q1": t and t["Q1"]}
    rec["O_plus_V_S"] = round(t["O"] + (V or 0) + S, 1) if t else None
    out.append(rec)
missing_O = [r["cycle_id"] for r in out if r["O"] is None]
noV = [r["cycle_id"] for r in out if r["V"] is None]
top = sorted([r for r in out if r["O_plus_V_S"] is not None], key=lambda r: -r["O_plus_V_S"])[:5]
print(json.dumps({"venue_ticks": len(out), "ticks_without_O": missing_O, "ticks_without_V": noV,
                  "V_max": max(r["V"] for r in out if r["V"] is not None),
                  "S_max": max(r["S"] for r in out), "top5": top}, indent=1))
json.dump(out, open(Path(__file__).with_name("venue_overhead.json"), "w"), indent=1)
