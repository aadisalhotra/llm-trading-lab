"""Reapply the 11-26 splice (P*, M*) and addendum R2 to the 11-26 base copies; check every hash in the chain."""
import hashlib, re, sys
from pathlib import Path
dl = Path(sys.argv[1]); out = Path(sys.argv[2])
H = lambda b: hashlib.sha256(b).hexdigest()
spl = (dl/"deposit_splice_2026-11-26.md").read_text(encoding="utf-8")
r2 = (dl/"deposit_splice_2026-11-26_addendum_R2.md").read_text(encoding="utf-8")
FENCE = re.compile(r"(Anchor|Replacement):\n\n~~~~text\n(.*?)\n~~~~", re.S)
def edits(text, prefix):
    blocks = re.split(r"\n\*\*([A-Z]+\d+[a-z]?)\*\* — ", text)
    res = []
    for i in range(1, len(blocks), 2):
        tag, body = blocks[i], blocks[i+1]
        if not tag.startswith(prefix): continue
        d = dict((k, v) for k, v in FENCE.findall(body))
        res.append((tag, d["Anchor"], d["Replacement"]))
    return res
def apply(b, eds, crlf):
    t = b.decode("utf-8")
    for tag, a, r in eds:
        if crlf: a, r = a.replace("\n", "\r\n"), r.replace("\n", "\r\n")
        n = t.count(a)
        if n != 1: raise SystemExit(f"{tag}: anchor occurs {n} times")
        t = t.replace(a, r)
    return t.encode("utf-8")
pre0 = (dl/"docs/PRE_REGISTRATION.md").read_bytes(); met0 = (dl/"docs/METHODOLOGY.md").read_bytes()
print("PRE base", H(pre0), len(pre0), "crlf" if b"\r\n" in pre0 else "lf")
print("METH base", H(met0), len(met0), "crlf" if b"\r\n" in met0 else "lf")
pe, me = edits(spl, "P"), edits(spl, "M")
print("edits P", len(pe), "M", len(me))
pre1 = apply(pre0, pe, b"\r\n" in pre0)
rows = re.search(r"## 3\. The table rows.*?~~~~text\n(.*?)\n~~~~", spl, re.S).group(1).split("\n")
lines = pre1.decode("utf-8").split("\n")
tab = [i for i, l in enumerate(lines) if l.startswith("| `docs/amendments/") or l.startswith("| `docs/registrations/")]
assert tab == list(range(tab[0], tab[-1] + 1))
cur = {l.split("`")[1]: l for l in lines[tab[0]:tab[-1] + 1]}
for r in rows: cur[r.split("`")[1]] = r
print("table rows", len(tab), "->", len(cur))
lines[tab[0]:tab[-1] + 1] = [cur[k] for k in sorted(cur)]
pre1 = "\n".join(lines).encode("utf-8"); met1 = apply(met0, me, b"\r\n" in met0)
print("PRE post-splice", H(pre1), len(pre1), "want d7c869ac…72448")
print("METH post-splice", H(met1), len(met1), "want 2acf48a0…18038")
r2e = [("R2",) + tuple(v for k, v in FENCE.findall(r2))]
pre2 = apply(pre1, r2e, b"\r\n" in pre1)
print("PRE post-R2", H(pre2), len(pre2), "want 7a262ace…72448")
out.mkdir(exist_ok=True)
(out/"PRE_REGISTRATION.md").write_bytes(pre2); (out/"METHODOLOGY.md").write_bytes(met1)
