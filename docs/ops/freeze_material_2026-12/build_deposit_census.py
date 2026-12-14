"""Deposit census (read-only). Set = files of the 11-18 deposit landing (75d643ae5..953d61a3b,
merged 294857ae2) U deposit_batch2_2026-11-19 U deposit_batch3_2026-11-19 (committable parts only).
Per path: last commit on main touching it, sha256+bytes of main's blob (object store) and of the
checkout file, and the batch-2/3 copies' sha256 with whether they equal main.
Usage: python -I census.py <repo> <downloads> <out.csv>"""
import csv, hashlib, subprocess, sys
from pathlib import Path
repo, dl, outp = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
def git(*a, binary=False):
    r = subprocess.run(["git", "-C", str(repo), *a], capture_output=True)
    return r.stdout if binary else r.stdout.decode().strip()
H = lambda b: hashlib.sha256(b).hexdigest()
b1 = git("diff", "--name-only", "75d643ae5", "953d61a3b").splitlines()
def batch(name):
    root = dl / name
    return {p.relative_to(root).as_posix(): p for p in root.rglob("*") if p.is_file()
            and not p.relative_to(root).as_posix().startswith(("_not_committed/", "fallback_if_rq1"))
            and p.name != "MANIFEST.md"}
B2, B3 = batch("deposit_batch2_2026-11-19"), batch("deposit_batch3_2026-11-19")
mainreg = [p for p in git("ls-tree","-r","--name-only","main","--","docs/registrations","docs/prereg").splitlines()]
paths = sorted(set(b1) | set(B2) | set(B3) | set(mainreg))
cols = ["path","sources","on_main","last_commit_main","last_commit_date","main_blob_sha256","main_blob_bytes",
        "checkout_sha256","checkout_bytes","batch2_sha256","batch2_eq_main","batch3_sha256","batch3_eq_main"]
rows = []
for p in paths:
    blob = subprocess.run(["git","-C",str(repo),"show",f"main:{p}"],capture_output=True)
    on = blob.returncode == 0
    lc = git("log","-1","--format=%H|%cI","main","--",p).split("|") if on else ["",""]
    co = (repo/p).read_bytes() if (repo/p).exists() else None
    def bh(B):
        if p not in B: return "", ""
        b = B[p].read_bytes(); n = b.replace(b"\r\n", b"\n")
        return H(b), ("" if not on else ("yes" if n == blob.stdout else "no"))
    s2, e2 = bh(B2); s3, e3 = bh(B3)
    src = "+".join(x for x, s in (("landed_11-18", p in b1), ("batch2", p in B2), ("batch3", p in B3)) if s) or "main_only"
    rows.append([p, src, "yes" if on else "no", lc[0], lc[1], H(blob.stdout) if on else "", len(blob.stdout) if on else "",
                 H(co) if co else "", len(co) if co else "", s2, e2, s3, e3])
with open(outp,"w",newline="",encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(cols); w.writerows(rows)
for r in rows: print(r[0], r[1], r[2], r[3][:9], r[4][:10], r[5][:12], r[6], "b2", r[10] or "-", "b3", r[12] or "-")
print("paths", len(rows), "main HEAD", git("rev-parse","main"))
