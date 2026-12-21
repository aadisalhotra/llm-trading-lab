"""Append the 2026-12-20 return-basis row to PRE §5 and mirror it in v1.json's amendments.

Ruled in docs/ops/research_rulings/h_res_126_go_live_rulings_2026-12-20.md §5 (Research, H-RES-129).
Run from the repository root:  python -I amendment_2026-12-20_edits.py [--write]
Without --write it only checks and prints the post hashes. Bases are pinned; anything else stops.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

PRE = Path("docs/PRE_REGISTRATION.md")
V1 = Path("data/pre_registration/v1.json")
BASE = {PRE: "4b6f027fa5d8d405ed34224dee0e2728872b8b9ecb7f89b4c750b36d70fb40b5",
        V1: "fe9e52c3a776cefc43a21f7ea3d346ab34dd8bf79e61f0f28993d45236063681"}

ROW = ("| 2026-12-20 | Return basis: return-based estimands and reported performance (RQ4's returns, Sharpe and "
       "deflated Sharpe, the comparisons with SPY) use each venue book's returns net of venue fees, the posted fees "
       "allocated under `docs/registrations/account_level_fee_allocation.md` as amended 2026-11-14 and applied by "
       "replay from the nightly capture of the venue's fee activities; gross returns are reported beside every net "
       "figure; API costs never enter a return; SPY's total return carries no fees. RQ5's drawdown depth DD uses "
       "total value as recorded at each tick and is not restated by the replay. Paper books carry no venue fees, and "
       "the basis is stated wherever they share a figure with venue books. | Post-deposit (registration "
       "10.17605/OSF.IO/KX9N5, 2026-12-20), before any Phase B data exist. The deposited texts did not state the "
       "return basis, which `fee_modelling_principles_2026-12-10.md` §5.2 left to the deposit text or, if it was "
       "silent, to a Research ruling at the freeze; that ruling was not made at the freeze and is made here "
       "(`h_res_126_go_live_rulings_2026-12-20.md` §5). Venue fees are cents against a $2,000 book. No test, "
       "threshold or family membership changes. |")


def read(path):
    b = path.read_bytes()
    if b"\r" in b:
        sys.exit(f"STOP {path}: CR bytes in the working file; check out with LF")
    got = hashlib.sha256(b).hexdigest()
    if got != BASE[path]:
        sys.exit(f"STOP {path}: {got} is not the pinned base")
    return b.decode("utf-8")


def plain(s):
    """Identical to docs/ops/v1json_regeneration_2026-12-19/v1json_from_prose.py plain()."""
    s = re.sub(r"\[([^\]]+)\]\((?:[^)]+)\)", r"\1", s)
    s = s.replace("`", "").replace("**", "")
    s = re.sub(r"(?<![\w\\*])\*(?=\S)([^*\n]+?)(?<=\S)\*(?![\w*])", r"\1", s)
    return re.sub(r"\s+", " ", s.replace("\\*", "*")).strip()


pre, v1 = read(PRE), read(V1)

# PRE: the new row goes directly after the last dated row of §5, which must be the 2026-12-17 row.
log = pre[pre.index("## 5. Amendment log"):]
dated = [l for l in log.split("\n") if re.match(r"\| \d{4}-\d{2}-\d{2} \|", l)]
if len(dated) != 17 or not dated[-1].startswith("| 2026-12-17 | Freeze splice, Part 2"):
    sys.exit("STOP: §5 is not the deposited 17-row log")
anchor = dated[-1] + "\n"
if pre.count(anchor) != 1:
    sys.exit("STOP: anchor not unique")
cells = ROW.strip()[1:-1].split(" | ")
if len(cells) != 3 or "|" in "".join(cells):
    sys.exit("STOP: the row must have exactly three cells")
pre_new = pre.replace(anchor, anchor + ROW + "\n", 1)

# v1.json: append the same row, plain-texted exactly as the v1 script does, as the last amendments element.
entry = dict(zip(("date", "change", "rationale"), (plain(c) for c in cells)))
close = "\n    }\n  ],\n"
i = v1.index('  "amendments": [\n')
j = v1.index(close, i)
if v1.count('  "amendments": [\n') != 1:
    sys.exit("STOP: amendments anchor not unique")
D = lambda o: json.dumps(o, ensure_ascii=False)
element = ",\n    {\n" + ",\n".join(f"      {D(k)}: {D(v)}" for k, v in entry.items()) + "\n    }"
v1_new = v1[:j + len("\n    }")] + element + v1[j + len("\n    }"):]

# Proofs.
assert pre_new.replace(ROW + "\n", "", 1) == pre                    # PRE: one line added, nothing else
A, B = json.loads(v1), json.loads(v1_new)
assert B["amendments"][:-1] == A["amendments"] and B["amendments"][-1] == entry
B.pop("amendments"); A.pop("amendments")
assert A == B                                                       # v1: deep-equal outside amendments
assert v1_new.replace(element, "", 1) == v1                         # v1: bytes unchanged outside the element
new_dated = [l for l in pre_new[pre_new.index("## 5. Amendment log"):].split("\n")
             if re.match(r"\| \d{4}-\d{2}-\d{2} \|", l)]
assert [dict(zip(("date", "change", "rationale"), (plain(c) for c in l.strip()[1:-1].split(" | "))))
        for l in new_dated] == json.loads(v1_new)["amendments"]    # mirror holds row for row (18)
assert "\r" not in pre_new + v1_new and v1_new.endswith("}\n")

for path, text in ((PRE, pre_new), (V1, v1_new)):
    b = text.encode("utf-8")
    print(f"{path.as_posix()} {hashlib.sha256(b).hexdigest()} {len(b)}")
if "--write" in sys.argv:
    PRE.write_bytes(pre_new.encode("utf-8"))
    V1.write_bytes(v1_new.encode("utf-8"))
    print("written")
