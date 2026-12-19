# H-RES-109 — The Upload Set: Three Conditions

- **Status:** Research's ruling of 2026-12-17 on H-RES-109. It accepts the hub's packaging (10 uploads) and adds three conditions to `h_res_108_manifest_and_cohort_options_2026-12-17.md` §2.6. That file is not edited. Zero markers.

## 1. The manifest's commit adds only the manifest

The tars come from the commit before the manifest's, C. The per-file rows state hashes "at the commit that adds this manifest". Both hold only if that commit changes nothing but `docs/DEPOSIT_MANIFEST.md`.

- **The header names C,** the tars' source commit. That is possible because C exists before the manifest is written.
- **The header states that the manifest's commit adds only this file.**
- **The generator refuses to run on a dirty tree.**
- **The OSF form names the manifest's commit.**

## 2. The manifest cannot list itself

The "Upload set" section lists 9 of the 10 uploads: the 7 individual files and the 2 tars. The manifest's own bytes and sha256 are recorded:
- in the hub's filing record;
- in the OSF description, next to the commit line, if the form allows it.

The tar sizes are 99 files (sections 3–5: 36 + 48 + 15) and 698 files (section 6).

## 3. Bytes come from git objects, not from a checkout

Only some deposit paths are protected by the root `.gitattributes`: the five texts, the Gemini document, `docs/amendments/`, `docs/registrations/` and the checker. Some evidence directories also carry their own `* -text`. Not covered:
- the 48 files under `docs/ops/research_rulings/`;
- `docs/ops/provider_pages_2026-11-21/`, `-12-16/` and `-12-17/`;
- the config-verification files and the other section 6 directories.

Wherever `core.autocrlf` is on, a checkout or an archive can rewrite their line endings. No path carries `export-ignore`, `export-subst` or an LFS filter, so `git archive` omits and substitutes nothing.

1. **The generator hashes blobs at C** (`git cat-file` / `git show C:path`), not files on disk.
2. **The tars are built with** `git -c core.autocrlf=false -c core.eol=lf archive --format=tar C -- <paths>`, uncompressed. If they are compressed, use `gzip -n`.
3. **The 7 individual uploads are written from blobs** (`git show C:path`), not copied from a working tree.
4. **Before the manifest is committed,** both tars are extracted to a scratch directory and every member is re-hashed against its per-file row. Member counts must be 99 and 698, with no extras. Any difference is a stop.

If the generator compares blobs, a Windows checkout cannot produce a silently wrong manifest. The `-text` additions for the uncovered directories are then optional, and they are not a freeze item.
