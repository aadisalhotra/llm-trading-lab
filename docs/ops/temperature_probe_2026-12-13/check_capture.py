"""Check the temperature-probe capture (run 49183996955) and compute the
probe_documentation_reading_ruling_2026-12-13 section 1 comparison for Grok.

Usage: python -I check_capture.py <repo> <extracted capture dir>
The capture is read as data only. The entropy statistic is the probe's own
entropy_bits, imported from the repo at main.
"""
import collections
import hashlib
import json
import math
import random
import sys
from pathlib import Path

repo, cap = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(repo / "scripts"))
import temperature_probe as tp  # noqa: E402

EXPECTED = {"claude": 12, "astra": 2, "grok": 76, "argon": 76}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def table(phase):
    p = cap / phase / "calls.jsonl"
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else None


print("== files")
for p in sorted(cap.rglob("*")):
    if p.is_file():
        print(f"  {p.relative_to(cap).as_posix():60s} {p.stat().st_size:>9}")

print("== manifest")
man = json.loads((cap / "MANIFEST.json").read_text(encoding="utf-8"))
entries = man.get("files", man)
bad = 0
if isinstance(entries, list):
    for e in entries:
        p = cap / e["file"]
        if not p.exists() or sha(p) != e["sha256"]:
            bad += 1
            print("  MISMATCH", e["file"])
    print(f"  {len(entries)} entries, {bad} mismatches")
else:
    print("  manifest form:", list(man)[:10])

print("== calls per phase, outcome classes, stops")
for phase, n in EXPECTED.items():
    recs = table(phase)
    if recs is None:
        print(f"  {phase}: NO calls.jsonl")
        continue
    cls = collections.Counter(tp.call_outcome(r)["class"] for r in recs)
    chk = sum(1 for r in recs if "check_failed" in r)
    st = collections.Counter(str(r.get("http_status")) for r in recs)
    print(f"  {phase}: {len(recs)} records (expected {n}) classes={dict(cls)} http={dict(st)} check_failed={chk}")
    for name in ("stopped.json", "arms_stopped.json", "key_found.json"):
        if (cap / phase / name).exists():
            print(f"    STOP FILE {name}: {(cap / phase / name).read_text(encoding='utf-8')[:400]}")
    if phase in ("claude", "astra"):
        for r in recs:
            o = tp.call_outcome(r)
            print(f"    #{r.get('index')} {r.get('arm')} {r.get('condition')} http={r.get('http_status')} "
                  f"{o['class']} ({o['basis']}) finish={r.get('finish_class')} model={r.get('model_named')}")

print("== summary.json")
s = json.loads((cap / "summary.json").read_text(encoding="utf-8"))
print("  keys:", list(s))
print("  stops:", s.get("stops"))
for phase in ("grok", "argon"):
    m = s.get(phase)
    if not m:
        print(f"  {phase}: none")
        continue
    print(f"  {phase}: {m['arm']} calls={m['calls']} complete={m['complete']}")
    for c, st in m["conditions"].items():
        print(f"    {c}: calls={st['calls']} valid={st['valid']} rejected={st['rejected']} failed={st['failed']} "
              f"H={st['entropy_bits']} distinct={st['distinct_values']} mode={st['modal_value']} "
              f"share={st['modal_share']} http={st['http_status_counts']}")
    print("    permutation (method, one-sided low vs high):",
          {k: m["permutation_test"][k] for k in ("observed", "count_ge", "p")} if m["permutation_test"] else None)
    print("    5.0:", m["temperature_5_0"])
    print("    provisional:", m["provisional_outcome"])
print("  references:", json.dumps(s.get("references"), indent=None)[:1500])

print("== pages")
pages = cap / "pages"
for p in sorted(pages.glob("*")) if pages.exists() else []:
    print(f"  {p.name} {p.stat().st_size} sha256 {sha(p)}")

print("== ruling section 1: Grok high against default (two-sided)")
g = s["grok"]["conditions"]
default, high = g["default"]["values"], g["high"]["values"]
obs = tp.entropy_bits(high) - tp.entropy_bits(default)
pooled = list(default) + list(high)
rng = random.Random(tp.PERMUTATION_SEED)
ge = 0
for _ in range(tp.PERMUTATIONS):
    rng.shuffle(pooled)
    stat = tp.entropy_bits(pooled[len(default):]) - tp.entropy_bits(pooled[:len(default)])
    if abs(stat) >= abs(obs) - 1e-12:
        ge += 1
p = (1 + ge) / (1 + tp.PERMUTATIONS)
if p >= 0.20 and abs(obs) < 0.5:
    reading = "consistent with the documented cap"
elif p < 0.01 and obs > 0:
    reading = "inconsistent with the documented cap"
else:
    reading = "not established"
print(json.dumps({"statistic": "entropy_bits(high) - entropy_bits(default)",
                  "n_default": len(default), "n_high": len(high),
                  "entropy_default": tp.entropy_bits(default), "entropy_high": tp.entropy_bits(high),
                  "gap_bits": obs, "test": "two-sided permutation, |permuted| >= |observed|",
                  "seed": tp.PERMUTATION_SEED, "permutations": tp.PERMUTATIONS,
                  "count_ge": ge, "p": p, "p_formula": "(1 + count_ge) / (1 + permutations)",
                  "reading": reading}, indent=2))
