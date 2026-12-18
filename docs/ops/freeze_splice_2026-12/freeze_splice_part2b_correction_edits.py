"""Freeze splice, Part 2b correction (2026-12-17, on H-RES-107). One edit to METHODOLOGY 5cbbcb26.

Run: python3 -I part2b_correction_edits.py <part2b_post_tree> <out_tree>
"""
import hashlib, json, sys
from pathlib import Path

METH = "docs/METHODOLOGY.md"
OLD = ("`MEDIUM` for Gemini 4 Argon, and the provider default for GPT-6 Astra. The level is sent explicitly where the provider documents the default and that omitting it is equivalent; where no default is documented, nothing is sent.")
NEW = ("`MEDIUM` for Gemini 4 Argon, and `medium` for GPT-6 Astra, the level its API reports when none is sent. The level is sent explicitly where the provider documents the default or its API reports it, and omitting it is equivalent; where neither holds, nothing is sent.")

def main(src, out):
    t = (Path(src) / METH).read_text(encoding="utf-8")
    base = hashlib.sha256(t.encode()).hexdigest()
    if base != "5cbbcb26bd6735face6364fd7703cee8522876b157d1c2658bcd351daa91dca5":
        raise SystemExit(f"unexpected base {base}")
    if t.count(OLD) != 1:
        raise SystemExit("anchor not unique")
    t = t.replace(OLD, NEW)
    p = Path(out) / METH; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(t, encoding="utf-8")
    print(json.dumps({"base": base, "post": hashlib.sha256(t.encode()).hexdigest(), "bytes": len(t.encode())}))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
