"""Freeze splice, Part 2a (2026-12-17): the Part 2 items that need no input from Operations.
Applied to the Part 1 correction's post files. Part 2b is applied on top of this one's.

Run: python3 -I part2a_edits.py <part1c_post_tree> <out_tree>
"""
import hashlib, json, sys
from pathlib import Path

PRE = "docs/PRE_REGISTRATION.md"
METH = "docs/METHODOLOGY.md"
T2 = "docs/prereg/tier2_novel_sections.md"

E = [
("A1", PRE,
 "Volatility is annualized as daily-std × √252.",
 "Volatility is annualized as daily-std × √252: the sample standard deviation (ddof = 1) of simple daily returns of SPY closes, over rolling windows of 20 trading days (bull-trending and range-bound rules) and 5 trading days (vol-spike rule); a rule has no value, and cannot fire, until its window is full."),
("A2", PRE,
 "**Per-RQ handling of the tick-position selection bias.** Within-session tick-position is a registered cohort-wide analysis covariate / stratification dimension; each RQ conditions on it appropriately:",
 "**Per-RQ handling of the tick-position selection bias.** Within-session tick-position is a registered cohort-wide analysis covariate / stratification dimension; each RQ conditions on it appropriately. A cycle's tick position is its slot identifier (09:30, 10:00, … ET, by the registered slot-identity guard, `docs/ops/research_rulings/slot_identity_guard_ruling_2026-11-21.md`), not the time its run started or its model was called:"),
("A3", PRE,
 "so a Claude arm that falls back is expected to truncate early.",
 "so a Claude arm that falls back is expected to truncate early. **Expected truncation.** Recent Anthropic retirements came 12 to 14 months after release; the two confirmatory Claude models were released on 2026-09-22 and 2026-09-28, so their retirement is expected between late September and late November 2027, inside the window, and the two Claude arms are expected to run between about 180 and 225 of its 252 sessions. This is the expected case, not a contingency; RQ1's cohort-reduction estimator (Tier 2, RQ1) carries it. **RQ6's second run** for every arm is completed between 2027-09-04 and 2027-09-21, before the earlier floor."),
]

def main(src, out):
    src, out = Path(src), Path(out)
    files = {f: (src / f).read_text(encoding="utf-8") for f in (PRE, METH, T2)}
    base = {f: hashlib.sha256(t.encode()).hexdigest() for f, t in files.items()}
    for eid, f, old, new in E:
        n = files[f].count(old)
        if n != 1:
            raise SystemExit(f"{eid}: anchor occurs {n} times in {f}")
        files[f] = files[f].replace(old, new)
    for f, t in files.items():
        p = out / f; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(t, encoding="utf-8")
    post = {f: hashlib.sha256(t.encode()).hexdigest() for f, t in files.items()}
    print(json.dumps({"base": base, "post": post, "bytes": {f: len(t.encode()) for f, t in files.items()}}, indent=1))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
