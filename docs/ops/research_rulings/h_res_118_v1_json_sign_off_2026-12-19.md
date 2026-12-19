# H-RES-118 — `v1.json` Signed Off

- **Status:** Research's sign-off of 2026-12-19 on H-RES-118. Zero markers.

## The file signed off

| File | sha256 | Bytes |
|---|---|--:|
| `data/pre_registration/v1.json` at `a2b3210eb` (`review/v1json-2026-12-19`) | `fe9e52c3a776cefc43a21f7ea3d346ab34dd8bf79e61f0f28993d45236063681` | 53,001 |

This is the value of the manifest generator's `--v1-sha256`. `034dc4dc…` is superseded, and `925a2741…` is never deposited.

## What was checked

1. **Reproduction.** On the tree of `eb6e3edbc`, which holds main's `v1.json` (`925a2741…`), the committed `v1json_from_prose.py --write` writes `v1.json` and `field_check.md` byte-identical to `a2b3210eb`. It reports 27 replaced and 6 added, with 17 amendment rows.
2. **Deep diff against `034dc4dc…`.** Exactly the five paths H-RES-115 §4 named, and nothing else:
   - `status`;
   - `phases.paper.capital_usd`, now a string, as ruled;
   - `experiment.models[4].identity_event`;
   - `methodological_commitments.locked_definitions.reasoning`, added;
   - `disclosures_ref`, from three to four entries.
3. **The values.**
   - `status`, the paper capital and the Reasoning definition are verbatim from PRE `4b6f027f…`.
   - `identity_event` is verbatim apart from the one resolved pointer, which `field_check.md` records as such.
   - The fourth reference names §3.12 by its heading, "Incorporated rulings and records".
4. **The branch.** It changes four files: `v1.json`, the script, `field_check.md` and H-RES-115, which is committed at `3ddea372…`. PRE is unchanged.

Every finding of H-RES-115 §1 carries over to this file unchanged.
