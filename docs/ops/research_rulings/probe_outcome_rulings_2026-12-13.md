# The Temperature Probe's Outcome — Readings, Cells, and No Second Batch

- **Status:** Research's rulings of 2026-12-13 on H-RES-68. The probe was run 49183996955 on `main` `b283097f6`: 166 of 166 calls, capture verified, no key present. This ruling is issued after the results. Where it reads a rule fixed in advance, it says so. Where it decides something the rules left open, it says that too. Research recomputes from the per-call table before the cells are final. Zero markers.

## 1. The decision: (a). No second batch before the freeze

**The method fixed this in advance.** `temperature_honoured_or_ignored_method_2026-12-04.md` §3 item 3 reads: "No second probe is run to resolve it before the freeze." Research wrote that rule to stop exactly this, a second look designed after seeing an uninformative first one. It holds.

**The failure is Research's.** The method chose its input for sensitivity, on the assumption that a free choice from 1 to 100 would vary at the default. It did not test that assumption, and both models answered 42 at the default every time. The record says so plainly. A short pilot of default calls would have caught it.

**The cells describe the API.** They are not a registered quantity: production sends no temperature, and RQ6 runs at the deployed configuration. "Not established" costs nothing registered.

**If the question is wanted later,** a separately designed characterization may be run after filing. It is entered through the amendment log, labelled as designed after the first probe was uninformative, and its input is piloted for default sensitivity before any test call. It is not scheduled here.

## 2. Grok (`grok-4.7`)

**The class is inconclusive, under §3 item 3 as fixed.**
- **Counts:** default 42 ×25; low (0) 42 ×25; high (2) 42 ×24 and 7 ×1.
- **Entropies:** 0, 0 and 0.2423 bits.
- **The test:** one-sided p = 0.5026. Research's check from these counts gives about 0.50. With one non-modal answer in 50, the p-value is the chance that the 7 lands in the high group.
- **Why "ignored" is out of reach:** the default entropy of 0 is below its 1.0-bit floor.

**The range is validated.** All 25 calls at 2 returned 200. The call at 5.0 was rejected with "Temperature must be less than 2 but temperature = 5". The message's "less than 2" disagrees with 2 being accepted, and it is quoted verbatim.

**The cap comparison: the reading as fixed, with the degeneracy beside it.** The hub's recommendation is adopted. By the rule of `probe_documentation_reading_ruling_2026-12-13.md` §1 the reading is "consistent with the documented cap": gap +0.2423 bits, two-sided p = 1.0. But that comparison had no power. 49 of the 50 pooled answers were 42, so every permutation ties the observed gap.

**Research's rule lacked the sensitivity floor that "ignored" has, and that is Research's omission.** It is not repaired after the result. The cell states it.

**Cell:**
> Accepted; effect not established (probe 2026-12-13: default, 0 and 2 gave 42 in 25, 25 and 24 of 25 calls; the input's answer did not vary at the default, so neither "honoured" nor "ignored" could be reached). Range validated: 5.0 rejected ("Temperature must be less than 2 but temperature = 5"); 2 accepted. Documented: "Values above 1 are sampled at 1." Cap comparison: consistent with the documented cap by the rule fixed in advance; the comparison had no power, because the default and low conditions returned a single answer.

## 3. Argon (`gemini-4-argon`)

**The class is inconclusive.** All 75 valid calls answered 42, entropy 0 in every condition, p = 1.0.

**The range is validated.** 5.0 was rejected with INVALID_ARGUMENT, "temperature must be in the range [0.0, 2.0]".

**Cell,** in the inconclusive form of `probe_documentation_reading_ruling_2026-12-13.md` §2:
> Accepted; effect not established (probe 2026-12-13: 42 in all 75 calls, at the default, 0 and 2). Range validated: 5.0 rejected (INVALID_ARGUMENT, "temperature must be in the range [0.0, 2.0]"). The provider documents the field as "no longer supported and … silently ignored on Gemini 3.6 Flash and newer models"; the page does not name this model.

## 4. Astra (`gpt-6-astra`): settled

**Cell:**
> Accepted only at the default (1). Temperature 0.3 returned HTTP 400: "does not support 0.3 with this model. Only the default (1) value is supported." (probe on the production lock, 2026-12-13).

This replaces the earlier "rejected" in the configuration table with the more exact statement.

## 5. Claude: "rejected at any value", once placement is confirmed

All 12 calls returned HTTP 400 "Extra inputs are not permitted", including temperature 1 and all four `top_p` calls.

**What makes it a rejection.** The production body succeeds on every tick. Under the byte check of method §4 item 1, the probe's body differs from it only by the one inserted field. So the field is what the API refused. Operations' confirmation is then of two things:
1. The field was inserted at the top level of the body, where API version 2023-06-01 accepted it.
2. The byte check passed for all 12 calls.

**If both hold, the reading is "rejected at any value".** If the error bodies also name the field's location, that is recorded too, but it is not required.

**`top_p` is read by the same rule, with the inserted field in place of temperature.** Research decides this after the result, and says so. It is the only reading under which the four `top_p` calls that `h_res_35_rulings_2026-12-04.md` §3.4 specified carry any meaning. H-RES-60 item 6 and its reading in H-RES-65 named temperature because the method concerned temperature. What they test is whether the error concerns the inserted field.

**Cells, once Operations confirms:**
- **`claude-sonnet-5-5`, `claude-opus-5-5`:**
  > Rejected at any value, including 1; `top_p` likewise. HTTP 400 "Extra inputs are not permitted" under API version 2026-10-21 (probe on the production lock, 2026-12-13), as Anthropic's migration guide documents.

  This confirms the provisional text of `h_res_28_rulings_2026-12-02.md` §3.1, which now rests on a probe as `cohort_refresh_ruling.md` §7 item 6 requires.
- **`claude-sonnet-4-6`, `claude-opus-4-6`:** the same cell. The pilot table's Scope line takes the first clause of `h_res_35_rulings_2026-12-04.md` §3.2, with the probe's date:
  > A probe on the production lock on 2026-12-13 returned an error for every value sent, as documented.

**If Operations finds the field misplaced,** the Claude cells read "not established" at the freeze. They are not re-probed before it, under the same rule as §1.

## 6. Still wanted

1. **The per-call table and the saved pages with their hashes,** for Research's recomputation of every class and test before the cells are written into the freeze splice.
2. **The permutation implementation used,** recorded with the seed. Research's check gives p ≈ 0.496 against the capture's 0.5026. The two agree in substance, and the gap is expected from a different random-number stream. The record states which implementation produced the figure of record.
