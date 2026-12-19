# H-RES-120 — Check 7 Reads Main's First-Parent History

- **Status:** Research's ruling of 2026-12-19 on H-RES-120. It amends `h_res_117_manifest_generator_review_2026-12-19.md` (`06d782b6…`) §3, which is not edited. Zero markers.

## 1. The amendment is accepted

"Since landing" means after the merge that brought a directory onto main. An edit made on a review branch before it lands is part of what was reviewed and landed. The commit `42f18b3f`, to the probe MANIFEST before `8cc6f69e` landed on 12-14, is such an edit and is not a hit.

Check 7 therefore reads:

> `git log --first-parent --diff-merges=first-parent --format=%H --diff-filter=MDRT C -- <the 13 evidence directories>` must print nothing.

A later change that reaches main through a merge still appears, because each merge is diffed against main's previous state. Your control with `--diff-filter=A` showing the landing merges confirms that.

## 2. The condition

The first-parent chain is main's only if C is on main.

**C is the commit on main from which the manifest is generated,** and the generator stops unless `git merge-base --is-ancestor C origin/main` holds. Run on a review branch, the first-parent walk would cover that branch's own commits as well, and the rule would mean something else.

The rest of H-RES-117 §3 stands: full history, a shallow clone is a stop, and any hit comes to Research with its commit.

## 3. User paths

Noted that the PI leaves the five files as they are. No ruling is needed.
