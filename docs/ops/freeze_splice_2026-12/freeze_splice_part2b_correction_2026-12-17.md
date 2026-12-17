# Freeze Splice — Part 2b Correction (2026-12-17)

- **Status:** Research's dated correction of 2026-12-17 to `freeze_splice_part2b_2026-12-17.md` (`2b4130e4…`), on H-RES-107. That document is not edited. One edit, to `docs/METHODOLOGY.md` only. Run `python3 -I freeze_splice_part2b_correction_edits.py <part2b_post_tree> <out_tree>`; the script refuses any base other than `5cbbcb26…`. Zero markers.

## 1. Receipt

| File | Base | Post | Post bytes |
|---|---|---|--:|
| `docs/METHODOLOGY.md` | `5cbbcb26bd6735face6364fd7703cee8522876b157d1c2658bcd351daa91dca5` | `876473fcb7ccd58f220cb8c63ffd90ebe74e50db284fd2e567768b324defc3f1` | 22,973 |

`docs/PRE_REGISTRATION.md` (`4b6f027f…`), the RQ5–RQ6 specification (`6f43ed04…`) and Tier 2 (`8f5275b4…`) are unchanged.

## 2. What it corrects

METHODOLOGY's reasoning paragraph, untouched since the base, still described GPT-6 Astra's level as "the provider default" and the rule as covering documented defaults only. It left out the "or reported by the API" branch of `cohort_refresh_ruling.md` §5, under which Astra sends `medium` (Route A). The sentence now matches that branch and the table in the same document. The wording is the hub's, adopted as written.

No amendment-log row is added. METHODOLOGY regenerates from the pre-registration and carries no log of its own, and Part 2's row in the pre-registration already records that the reasoning levels were stated from the December verification.

## 3. The edit, verbatim

Anchor (once only):

````text
`MEDIUM` for Gemini 4 Argon, and the provider default for GPT-6 Astra. The level is sent explicitly where the provider documents the default and that omitting it is equivalent; where no default is documented, nothing is sent.
````

Replaced by:

````text
`MEDIUM` for Gemini 4 Argon, and `medium` for GPT-6 Astra, the level its API reports when none is sent. The level is sent explicitly where the provider documents the default or its API reports it, and omitting it is equivalent; where neither holds, nothing is sent.
````

