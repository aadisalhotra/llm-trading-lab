"""Push time per shakedown tick: the 'Commit + push updated data' step's
completed_at minus the tick commit's committer time (git), from the public
jobs API. Step start->end also shown. Read-only; inputs as arguments."""
import json, sys, glob
from datetime import datetime
T = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
m = json.load(open(sys.argv[1])); jdir = sys.argv[2]
out = []
for h, v in m.items():
    rid = v["runs"][0][0]
    jobs = json.load(open(f"{jdir}/jobs_{rid}.json"))["jobs"]
    st = [(j["name"], s) for j in jobs for s in j.get("steps") or [] if s["name"] == "Commit + push updated data"]
    assert len(st) == 1, (rid, len(st))
    s = st[0][1]
    push = (T(s["completed_at"]) - T(v["commit_time"])).total_seconds()
    out.append({"commit": h[:9], "commit_time": v["commit_time"], "run": rid, "step_conclusion": s["conclusion"],
                "step_started": s["started_at"], "step_completed": s["completed_at"],
                "step_s": (T(s["completed_at"]) - T(s["started_at"])).total_seconds(), "push_s": push})
out.sort(key=lambda o: -o["push_s"])
print("ticks", len(out), "max push_s", out[0]["push_s"], "max step_s", max(o["step_s"] for o in out),
      "over 75:", [o for o in out if o["push_s"] > 75])
for o in out[:5]: print(o)
t = [o for o in out if o["commit_time"].startswith("2026-12-01T12:36") or o["commit"] == "zzz"]
print([o for o in out if o["commit_time"][:16] in ("2026-12-01T12:36", "2026-12-01T17:36")])
json.dump(out, open("push_times.json", "w"), indent=1)
