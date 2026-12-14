"""Replace v1.json RQ6.notes in place (hub 2026-11-18). Checks: anchor unique, reparse,
deep-equal with the old note restored, bytes outside the line identical, CRLF kept."""
import copy
import json
import sys

PATH = sys.argv[1] + "/data/pre_registration/v1.json"
OLD = '"notes": "K, M pinned before OSF deposit; recommended K >= 10, M >= 30.",'
NEW_VAL = ("K = 10 and M = 30, registered in the RQ6 entry of docs/PRE_REGISTRATION.md, "
           "which governs; this file carries the same values.")
NEW = '"notes": ' + json.dumps(NEW_VAL) + ","

raw = open(PATH, "rb").read()
text = raw.decode("utf-8")
assert text.count(OLD) == 1, "anchor not unique"
new = text.replace(OLD, NEW, 1)
orig, parsed = json.loads(text), json.loads(new)
rq6 = next(r for r in parsed["research_questions"] if r["id"] == "RQ6")
assert rq6["notes"] == NEW_VAL
restored = copy.deepcopy(parsed)
next(r for r in restored["research_questions"] if r["id"] == "RQ6")["notes"] = \
    "K, M pinned before OSF deposit; recommended K >= 10, M >= 30."
assert restored == orig, "something else changed"
i = text.index(OLD)
assert new[:i] == text[:i] and new[i + len(NEW):] == text[i + len(OLD):]
assert "\n" not in new.replace("\r\n", ""), "bare LF introduced"
open(PATH, "wb").write(new.encode("utf-8"))
print("ok", len(raw), "->", len(new.encode("utf-8")))
