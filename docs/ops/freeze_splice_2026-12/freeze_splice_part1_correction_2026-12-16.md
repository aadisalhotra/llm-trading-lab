# Freeze Splice — Part 1 Correction (2026-12-16)

- **Status:** Research's dated correction of 2026-12-16 to `freeze_splice_part1_2026-12-16.md` (`5184f6da…`), on H-RES-100. That document is not edited. Apply `freeze_splice_part1_correction_edits.py` to Part 1's post files; Part 2 is then applied on top of this correction's post files. Zero markers.

## 1. Receipt

| File | Base (Part 1 post) | Post | Post bytes |
|---|---|---|--:|
| `docs/PRE_REGISTRATION.md` | `4e4598f96ab5ee587e397385f7ea6abfb91d84f645c60e7b80b0286449d85e92` | `62ebd7e40a86446338a62becce94f60b0da280c1e0240e9a10cf6cf6dcfd90e8` | 86,965 |
| `docs/METHODOLOGY.md` | `92759fdc048910e8ae6141595d5ead2fb7abce496f246a6398ea4c56e7fa128f` | unchanged | 18,841 |
| `docs/prereg/tier2_novel_sections.md` | `90b768522daac2d398d02f2c04843152b2bf168748590ce239224cc239bdc025` | unchanged | 89,085 |

On the post tree: the checker gives 36 rows, 36 files and 0 problems; the VERIFY-marker census is unchanged at 31 / 11 / 11.

## 2. What it corrects

1. **C1, C2: the timeout boundary,** per the ledger's `regime_boundaries.api_call_timeout_300_2026_09_18`. The old timeouts were in force through 2026-09-17, and 300 s from the first tick of 2026-09-18. `pilot_timeout_groups_record_2026-12-09.md` §1 gave the boundary as 2026-09-17; the ledger's tick governs.
2. **C3: the retry boundary,** per the ledger's `sdk_automatic_retries_off_2026_12_01`. Retries were on through the close of 2026-11-30 and off from the first tick of 2026-12-01. As first written, 11-30 was unaccounted for.
3. **C4: the rules block's lead sentence.** The v4 prompt does not state the Phase A short stop, and the stop sweep's timing is mechanism, not prompt. The sentence now says the prompt states the rules in force under it.
4. **C5, C6: the monitor is daily and run by hand,** until its automation lands and the ledger records it. Research's text called it automated, which it is not yet. Same-day reporting and the rule for notices under 8 days stand.

## 3. Edits, verbatim

### C1 — `docs/PRE_REGISTRATION.md`

Anchor (once only):

````text
Until 2026-09-17 the client timeout in force was:
````

Replaced by:

````text
Through 2026-09-17 the client timeout in force was:
````

### C2 — `docs/PRE_REGISTRATION.md`

Anchor (once only):

````text
From 2026-09-17 every arm used 300 s, cut where needed to the time left in the tick.
````

Replaced by:

````text
From the first tick of 2026-09-18 every arm used 300 s, cut where needed to the time left in the tick.
````

### C3 — `docs/PRE_REGISTRATION.md`

Anchor (once only):

````text
The Anthropic and OpenAI clients kept their two automatic retries until 2026-11-29, so a call to those arms could run to about three times its per-attempt timeout; from 2026-12-01 no arm's client retries
````

Replaced by:

````text
The Anthropic and OpenAI clients kept their two automatic retries through the close of 2026-11-30, so a call to those arms could run to about three times its per-attempt timeout; from the first tick of 2026-12-01 no arm's client retries
````

### C4 — `docs/PRE_REGISTRATION.md`

Anchor (once only):

````text
These rules bind every book, and the frozen v4 prompt states them to every model.
````

Replaced by:

````text
These rules bind every book, and the frozen v4 prompt states those in force under it to every model.
````

### C5 — `docs/PRE_REGISTRATION.md`

Anchor (once only):

````text
An **automated monitor** — fetch, snapshot, diff, a ledger-ready entry on change, and a timestamped heartbeat on every run including empty ones — runs on every session day from 2026-12-16, for every confirmatory, fallback and exploratory identifier, and is the mechanism of record from that date.
````

Replaced by:

````text
A **daily monitor** runs after the close of every session day from 2026-12-16, for every confirmatory, fallback and exploratory identifier, and is the mechanism of record from that date. Until its automation lands (fetch, snapshot, diff, a ledger-ready entry on change, and a timestamped heartbeat on every run including empty ones; its landing is recorded in the ledger), it is run by hand.
````

### C6 — `docs/PRE_REGISTRATION.md`

Anchor (once only):

````text
the lifecycle monitor is automated and daily from 2026-12-16.
````

Replaced by:

````text
the lifecycle monitor runs daily from 2026-12-16, by hand until its automation lands.
````

## 4. Freeze conditions, stated in the receipt

1. **The halt lane (`a489cf200`, or its final head) lands on `main`, and its ledger entry names the fix's commit and first governed tick, before the filing on 2026-12-21,** not only before 2027-01-04. P2's halt text and §3.9's "before the fix" paragraph describe the halt as fixed, and the deposit must be true when it is filed. The lane lands after the splice that registers `DRAWDOWN_HALT`.
2. **The forced-exit filter lane lands before the filing too,** for the same reason: §3.9 says the filter was built in December.
3. **If either has not landed by the filing,** the affected sentences are not filed as written. Research replaces them, by a dated correction before the filing, with the state as it is.

## 5. For Part 2's table rebuild

The fallback table's cells for `claude-sonnet-4-6` and `claude-opus-4-6` carry both facts. The cell text:

````text
Honoured when sent under API version 2023-06-01 (O-2, 2026-11-14); rejected at any value under API version 2026-10-21, on which the arm runs from the 12:00 ET tick of 2026-10-21 (probe on the production lock, 2026-12-13); none is sent in production
````

A reader of the fallback table is then never told that a fallback honours temperature on the version it runs.
