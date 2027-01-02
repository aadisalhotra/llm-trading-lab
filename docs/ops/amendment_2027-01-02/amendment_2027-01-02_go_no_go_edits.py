"""Append the two decision-day rows of 2027-01-02 to PRE §5 and mirror them in v1.json's amendments:
the final cohort, then the daily-frame gate.

Ruled in h_res_158_go_no_go_rulings_2027-01-01.md (Research, H-RES-158 of 2027-01-01).
Apply ONLY after the Go/No-Go of 2027-01-02 is decided GO with the lineup
cb_sonnet, cb_opus, cb_astra, cb_grok, gemini. Any other outcome needs another script.
Run from the repository root:  python -I amendment_2027-01-02_go_no_go_edits.py [--write]
Without --write it only checks and prints the post hashes.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

PRE = Path("docs/PRE_REGISTRATION.md")
V1 = Path("data/pre_registration/v1.json")
BASE = ("e532a74e9e56c406d277f0b8bd8545f2ff5885a0eb9fb3fa6cabe0ec4003b24b",
        "ac97c8c5553afb3b68cbd1202c8e5a34e938487127abc0e1e1854036c01d1083")
N_ROWS, LAST_START = 21, "| 2026-12-24 | Market-data window"

ROWS = [
    "| 2027-01-02 | Final cohort: the registered rule of `docs/registrations/cohort_refresh_ruling.md` §3 is applied at the Go/No-Go to the December 2026 record. Claude Sonnet 5.5 (`claude-sonnet-5-5`), Claude Opus 5.5 (`claude-opus-5-5`), GPT-6 Astra (`gpt-6-astra`) and Grok 4.7 (`grok-4.7`) pass all four gates and enter on their targets: for each, 18 validated sessions and 227 of 228 scheduled slots decided from 2026-12-07 to 2026-12-31, a book that replays exactly, no response naming another model, and every venue order filled and reconciled. The Google arm enters on its registered fallback, `gemini-3.1-pro-preview`: its target, `gemini-4-argon`, failed the identity gate on 2026-12-15 (§3.10), and the snapshot passes its three gates, with 276 of 280 scheduled slots decided from 2026-12-01. The fallback is a preview build with no announced retirement date and carries the undated supersession risk stated in §3.10. The confirmatory phase has five books of $2,000, a registered base of $10,000, and 7 trials for the Deflated Sharpe Ratio. | Pre-tick, before any Phase B data exist. §3.10 requires the Google arm's outcome to be recorded here before the first confirmatory tick, and the row of 2026-12-17 says the same of the final cohort. The gate results decided the cohort; nobody chose it. This applies a registered rule and changes none. Gate results: `data/state/go_live.json`, and ledger `go_no_go_2027_01_02`. No estimand, test, threshold or family membership changes. |",
    "| 2027-01-02 | Market-data window: the validation gate of `docs/registrations/market_data_window_ruling.md` §6 is met at the Go/No-Go, and the confirmatory phase begins on the daily frame. From 2026-11-23 to 2026-12-31, 322 of 335 ticks ran on the daily frame, in 26 of 27 sessions, 22 of them full regular sessions with all 13 slots on it. The other session, 2026-12-23, ran all 13 of its ticks on the intraday fallback, because the primary vendor lacked the 2026-12-22 bar for all 80 symbols. No session was filled from SIP bars. | Pre-tick, before any Phase B data exist. §3.9 requires this row to record which frame the confirmatory phase begins on. The gate allows fallback ticks in fewer than two sessions when each is explained by a cause outside the pipeline. Condition 1's words, every decision row from the boundary, are read as every daily-frame row, because condition 2 governs fallback ticks; that reading was fixed after the fallback session (`h_res_143_daily_frame_gate_checklist_2026-12-23.md`). The decision rows carry the window's interval, bar count and first and last dates only from 2026-12-28; for earlier sessions the committed daily files prove the same facts. Gate results: ledger `go_no_go_2027_01_02`. No estimand, test, threshold or family membership changes. |",
]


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
if (ph, vh) != BASE:
    sys.exit(f"STOP: ({ph}, {vh}) is not the pinned base pair")
pre, v1 = pb.decode("utf-8"), vb.decode("utf-8")
DATED = re.compile(r"\| \d{4}-\d{2}-\d{2} \|")


def dated_rows(text):
    return [l for l in text[text.index("## 5. Amendment log"):].split("\n") if DATED.match(l)]


def mirror(row):
    cells = row.strip()[1:-1].split(" | ")
    if len(cells) != 3 or "|" in "".join(cells):
        sys.exit("STOP: a row must have exactly three cells")
    return dict(zip(("date", "change", "rationale"), (plain(c) for c in cells)))


# PRE: the new rows go directly after the last dated row of §5.
dated = dated_rows(pre)
if len(dated) != N_ROWS or not dated[-1].startswith(LAST_START):
    sys.exit("STOP: §5 does not match its pinned base")
anchor = dated[-1] + "\n"
if pre.count(anchor) != 1:
    sys.exit("STOP: anchor not unique")
added = "".join(r + "\n" for r in ROWS)
pre_new = pre.replace(anchor, anchor + added, 1)

# v1.json: the same rows, plain-texted exactly as the v1 script does, at the end of amendments.
entries = [mirror(r) for r in ROWS]
close = "\n    }\n  ],\n"
if v1.count('  "amendments": [\n') != 1:
    sys.exit("STOP: amendments anchor not unique")
at = v1.index(close, v1.index('  "amendments": [\n')) + len("\n    }")
D = lambda o: json.dumps(o, ensure_ascii=False)
elements = "".join(",\n    {\n" + ",\n".join(f"      {D(k)}: {D(v)}" for k, v in e.items()) + "\n    }" for e in entries)
v1_new = v1[:at] + elements + v1[at:]

# Proofs.
assert pre_new.replace(added, "", 1) == pre                         # PRE: two lines added, nothing else
A, B = json.loads(v1), json.loads(v1_new)
assert B["amendments"] == A["amendments"] + entries
B.pop("amendments"); A.pop("amendments")
assert A == B                                                       # v1: deep-equal outside amendments
assert v1_new.replace(elements, "", 1) == v1                        # v1: bytes unchanged outside the elements
assert [mirror(l) for l in dated_rows(pre_new)] == json.loads(v1_new)["amendments"]  # mirror holds row for row
assert "\r" not in pre_new + v1_new and v1_new.endswith("}\n")

for path, text in ((PRE, pre_new), (V1, v1_new)):
    b = text.encode("utf-8")
    print(f"{path.as_posix()} {hashlib.sha256(b).hexdigest()} {len(b)}")
if "--write" in sys.argv:
    PRE.write_bytes(pre_new.encode("utf-8"))
    V1.write_bytes(v1_new.encode("utf-8"))
    print("written")
