# v1.json regeneration: the November scripts, recovered

`data/pre_registration/v1.json` was last changed by two commits on 2026-11-17. This folder holds the two scripts that made them, so that Thursday's freeze step can name a commit for the method (`selection_bias_and_v1_json_bases_2026-12-14.md` section 2; hub H-OPS-129, H-OPS-130).

| Script | sha256 | Bytes | Made |
|---|---|--:|---|
| `v1json_regen.py` | `2f2305733c4a6b1633312db2d576e3d757e314bdedd65bd0814e3ce24a8cde62` | 6,633 | `12399f296`, "v1.json: regenerate the fields the corrected prose changes" |
| `v1json_notes.py` | `31013a365247f2eab42f9fd39343a7bea9322a4f7a2c851ef35a92ca7d91c781` | 1,326 | `953d61a3b`, "v1.json: replace the stale RQ6 notes" |

## Where they came from

- **Never committed in November.** Both scripts were written in a session scratch folder under `%TEMP%`.
- **Lost on 2026-11-26.** Windows Storage Sense's temporary-file cleanup removed them; the folder is empty and was last changed 2026-11-26 11:43 ET.
- **Recovered on 2026-12-14** from the 2026-11-17 session's transcript. Each was written there by a single file write and never edited afterwards. The files here are that text, byte for byte, with the hashes above.

## What they reproduce

They were run on the lock interpreter (Python 3.14.4, standard library only: `copy`, `json`, `sys`), on a scratch copy, never on the repository. Starting from `v1.json` at `12399f296`'s parent, checked out with CRLF as the scripts expect:

1. `v1json_regen.py` gives `3417bf53d5871b588e5345253d50255647a2329107d0d445e1e65ea630d7cbb2`, which is `12399f296`'s blob;
2. `v1json_notes.py` then gives `925a27411a1e4e275524aa54556627d4b8a94be63baf8c09a1127418f2c26520`, which is main's copy.

Both match exactly, compared on the LF form git stores.

## What they are, and what they are not

They are **field patches with hand-entered values**, not a generator from the prose.
- **What they do.** Each replaces named fields by anchored text replacement, and checks the result three ways: it reparses, it is deep-equal to the original outside the named fields, and the bytes outside the edits are unchanged.
- **Where the values come from.** They are written into the script by hand, from the prose of the time. That includes the whole RQ6 per-model configuration table. Nothing is read from `docs/PRE_REGISTRATION.md`.

So they cannot regenerate `v1.json` from new prose. **Thursday's freeze step is a new patch of the same kind**, with its values taken from the final prose after the freeze splice:
- Every field it changes is "not regenerable by code", and Research supplies or confirms its value.
- The list of fields the 11-26 chain and the freeze splice reach, each with its current value and the prose section that governs it, is due Wednesday evening.
- The regenerated file and its diff against `925a2741…` go to Research before its hash enters `docs/DEPOSIT_MANIFEST.md`.
