"""Append the 2026-12-24 daily-bar fill row to PRE §5 and mirror it in v1.json's amendments.

Ruled in docs/ops/research_rulings/h_res_146_vendor_restored_ruling_2026-12-24.md §2 (Research, H-RES-146).
Replaces amendment_2026-12-23_fill_edits.py, rev2 and rev3, which are not to be used.
Run from the repository root:  python -I amendment_2026-12-24_fill_edits.py [--write]
Without --write it only checks and prints the post hashes. It lands after the 2026-12-22 fee row; the two
accepted base pairs are that row's two outcomes ((V) in shadow, or (V) enforcing).
"""
import hashlib
import json
import re
import sys
from pathlib import Path

PRE = Path("docs/PRE_REGISTRATION.md")
V1 = Path("data/pre_registration/v1.json")
BASES = {  # (PRE, v1.json) -> (rows in §5, start of the last row)
    ("03fe2500c37c528a5cbcae3197128de58c8b9106836476b4a6a16737af66cdf3",
     "69c4f67ec1cc2eef5e8489e910651b0b45621287b32510f10d8299e5d634a04c"): (19, "| 2026-12-22 | Fee allocation"),
    ("32e1a6ec283dffc74aaa2e2c01bfc2b511382f6df69a4072ecb0f71d321e843c",
     "0b93484e282425f286a52856dce87e770d458f155636d60f97fabe3f1fa03ed0"): (20, "| 2026-12-22 | Fee allocation"),
}

ROW = "| 2026-12-24 | Market-data window: a completed session that the primary vendor has not supplied by the first tick of a trading day may be filled in the 30-session daily frame from the venue's consolidated (SIP) daily bars, for all symbols or none, split-adjusted and not dividend-adjusted, for at most three sessions in one window. A filled session keeps its SIP bars while it is in the window, whatever the vendor later supplies. The filled frame passes the same validity check, and each fill is recorded in the day's cache, on the decision rows and in the ledger. A filled tick that passes the window check is a daily-frame tick; RQ1 is also reported without filled ticks. When a fill is not possible the tick uses the intraday fallback, whose treatment by research question is unchanged (`docs/registrations/market_data_window_ruling.md` §7). | Pre-tick, before any Phase B data exist. On 2026-12-23 the primary vendor lacked the 2026-12-22 bar for all 80 symbols, and all 13 ticks ran on the intraday fallback. The vendor restored the bar overnight, and the first tick of 2026-12-24 ran on the vendor's own daily bars. No session had been filled when this row was written. The rule is registered because such a gap, unfilled, would keep every tick on the fallback for as long as the session stayed in the 30-session window, and those ticks are excluded from RQ1. SIP is already the registered fallback for closing valuation. The acceptance test's thresholds were fixed before the author of the ruling had seen any comparison of the sources; the operator had by then compared 5 of the test's 29 sessions. The test passed on all 2,320 symbol-sessions, with a largest close difference of 0.022% (`h_res_142_missing_daily_bar_ruling_2026-12-23.md` §3.1, as corrected by `h_res_144_daily_fill_build_ruling_2026-12-23.md`, `h_res_145_evening_cache_ruling_2026-12-23.md` and `h_res_146_vendor_restored_ruling_2026-12-24.md`). No estimand, test, threshold or family membership changes. |"


def read(path):
    b = path.read_bytes()
    if b"\r" in b:
        sys.exit(f"STOP {path}: CR bytes in the working file; check out with LF")
    return b, hashlib.sha256(b).hexdigest()


def plain(s):
    """Identical to docs/ops/v1json_regeneration_2026-12-19/v1json_from_prose.py plain()."""
    s = re.sub(r"\[([^\]]+)\]\((?:[^)]+)\)", r"\1", s)
    s = s.replace("`", "").replace("**", "")
    s = re.sub(r"(?<![\w\\*])\*(?=\S)([^*\n]+?)(?<=\S)\*(?![\w*])", r"\1", s)
    return re.sub(r"\s+", " ", s.replace("\\*", "*")).strip()


(pb, ph), (vb, vh) = read(PRE), read(V1)
if (ph, vh) not in BASES:
    sys.exit(f"STOP: ({ph}, {vh}) is not one of the two pinned base pairs")
n_rows, last_start = BASES[(ph, vh)]
pre, v1 = pb.decode("utf-8"), vb.decode("utf-8")

# PRE: the new row goes directly after the last dated row of §5, which the base pair names.
log = pre[pre.index("## 5. Amendment log"):]
dated = [l for l in log.split("\n") if re.match(r"\| \d{4}-\d{2}-\d{2} \|", l)]
if len(dated) != n_rows or not dated[-1].startswith(last_start):
    sys.exit("STOP: §5 does not match its pinned base")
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
        for l in new_dated] == json.loads(v1_new)["amendments"]    # mirror holds row for row
assert "\r" not in pre_new + v1_new and v1_new.endswith("}\n")

for path, text in ((PRE, pre_new), (V1, v1_new)):
    b = text.encode("utf-8")
    print(f"{path.as_posix()} {hashlib.sha256(b).hexdigest()} {len(b)}")
if "--write" in sys.argv:
    PRE.write_bytes(pre_new.encode("utf-8"))
    V1.write_bytes(v1_new.encode("utf-8"))
    print("written")
