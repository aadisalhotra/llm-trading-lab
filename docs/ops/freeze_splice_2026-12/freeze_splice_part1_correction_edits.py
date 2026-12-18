"""Freeze splice, Part 1 correction (2026-12-16, on H-RES-100). Applied to Part 1's post files.

Run: python3 -I part1_correction_edits.py <part1_post_tree> <out_tree>
"""
import hashlib, json, sys
from pathlib import Path

PRE = "docs/PRE_REGISTRATION.md"
METH = "docs/METHODOLOGY.md"
T2 = "docs/prereg/tier2_novel_sections.md"

E = [
("C1", PRE,
 "Until 2026-09-17 the client timeout in force was:",
 "Through 2026-09-17 the client timeout in force was:"),
("C2", PRE,
 "From 2026-09-17 every arm used 300 s, cut where needed to the time left in the tick.",
 "From the first tick of 2026-09-18 every arm used 300 s, cut where needed to the time left in the tick."),
("C3", PRE,
 "The Anthropic and OpenAI clients kept their two automatic retries until 2026-11-29, so a call to those arms could run to about three times its per-attempt timeout; from 2026-12-01 no arm's client retries",
 "The Anthropic and OpenAI clients kept their two automatic retries through the close of 2026-11-30, so a call to those arms could run to about three times its per-attempt timeout; from the first tick of 2026-12-01 no arm's client retries"),
("C4", PRE,
 "These rules bind every book, and the frozen v4 prompt states them to every model.",
 "These rules bind every book, and the frozen v4 prompt states those in force under it to every model."),
("C5", PRE,
 "An **automated monitor** — fetch, snapshot, diff, a ledger-ready entry on change, and a timestamped heartbeat on every run including empty ones — runs on every session day from 2026-12-16, for every confirmatory, fallback and exploratory identifier, and is the mechanism of record from that date.",
 "A **daily monitor** runs after the close of every session day from 2026-12-16, for every confirmatory, fallback and exploratory identifier, and is the mechanism of record from that date. Until its automation lands (fetch, snapshot, diff, a ledger-ready entry on change, and a timestamped heartbeat on every run including empty ones; its landing is recorded in the ledger), it is run by hand."),
("C6", PRE,
 "the lifecycle monitor is automated and daily from 2026-12-16.",
 "the lifecycle monitor runs daily from 2026-12-16, by hand until its automation lands."),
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
