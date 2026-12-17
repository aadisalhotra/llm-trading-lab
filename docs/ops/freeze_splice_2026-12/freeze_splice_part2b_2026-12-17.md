# Freeze Splice — Part 2b (2026-12-17)

- **Status:** Research's freeze splice, Part 2b, the last part. It applies to Part 2a's post files, and to the base `docs/RQ5-RQ6-specification.md` (`59216460…`, which no earlier part changed). Run `python3 -I freeze_splice_part2b_edits.py <part2a_post_tree> <spec_base_tree> freeze_splice_part2b_incorporated_rulings.json <out_tree>`. Every anchor must occur exactly once, or the script stops. It then inserts §3.12, one amendment-log row and an append-only Tier 2 note.
- **Inputs:** `config_verification_record_2026-12-17.md` (`30cd443b…`, at `704b702bd`), `freeze_splice_part2_inputs_2026-12-17.md` (`73a252d9…`), H-RES-101 (B120), H-RES-105 (the guard's first decision cycle), H-RES-100 item 5 (the Claude 4.6 cells). The record runs through the 15:30 ET tick of 2026-12-17, the day's last model call, so no Friday addendum is needed.

## 1. Receipt

| File | Base sha256 | Post sha256 | Post bytes |
|---|---|---|--:|
| `docs/PRE_REGISTRATION.md` | `8c3e8c2b41d90f664a6cec211a188472ea8076c5fc80ea4f39549cf45c145920` | `4b6f027fa5d8d405ed34224dee0e2728872b8b9ecb7f89b4c750b36d70fb40b5` | 114,035 |
| `docs/METHODOLOGY.md` | `92759fdc048910e8ae6141595d5ead2fb7abce496f246a6398ea4c56e7fa128f` | `5cbbcb26bd6735face6364fd7703cee8522876b157d1c2658bcd351daa91dca5` | 22,933 |
| `docs/prereg/tier2_novel_sections.md` | `90b768522daac2d398d02f2c04843152b2bf168748590ce239224cc239bdc025` | `8f5275b46766de771bcf4bc89a1f22d446a8021087529da35933e6f5c60462a6` | 90,061 |
| `docs/RQ5-RQ6-specification.md` | `592164601008657da63721312b6b95fab40e448a3c274ebb640b9da9cfbf9021` | `6f43ed0411c25ae03cd6d4150989d0f8fd284ea2d05ac62dfe7a2735133faa2b` | 24,225 |

**The census on the post files: VERIFY markers 0 / 0 / 0** (PRE, METHODOLOGY, RQ5–RQ6 specification), from 31 / 11 / 11. Tier 2 contains nine strings of the form `CITE-FILL`. Every one is a quotation inside Tier 2's own marker inventory, where each is recorded as filled or discharged. None is a live placeholder, and none was added by the splice. The base file has the same nine.

**Checker:** `scripts/check_incorporated_registrations.py` gives 36 rows, 36 files and 0 problems. The 48 rows of the new §3.12 were checked separately against their files. 40 are on `main` at `6e1686cb8`. The other 8 were checked against the copies as issued, or as attached for the record, and all 48 hashes match.

## 2. Rulings on H-RES-106

1. **Gemini 4 Argon fails completeness as well as identity.** Over the window it has 86 of 117 records, 0.735. Before the event it had 86 of 87, and from the 14:00 ET tick of 2026-12-15 it has 0 of 30. Of its 31 failures, 30 are the identity mismatches and one is the 503 of 2026-12-07. Both failures are stated in its row and in §3.10. The gate outcome is still recorded at the Go/No-Go, not in the deposit (`google_arm_identity_event_rulings_2026-12-15.md` §2).
2. **A reported reasoning count of 0 meets item 3, and it means the call did not reason.**
   - **What item 3 asks.** `cohort_refresh_ruling.md` §7 item 3 asks that reasoning tokens be present "where the provider reports a count". That is evidence that reasoning is on as a mode.
   - **Why a 0 is a real 0.** For the adaptive arms the model decides per call, and the 2026-12-01 diagnostic established that a reported 0 is a real "did not reason". It is not a missing count.
   - **Each arm meets item 3.** Each reports counts, and each reasons on part of its calls: Sonnet 5.5 on 46 of 117 decision calls, Opus 5.5 on 100, Astra on 102, Grok and DeepSeek on all, and Argon on 53 of 86 before the event.
   - **Sonnet 5.5 never reasoned on a screening call.** That is a descriptive fact, and the table states it.
   - **P8's "reasoning on at its provider's default level" stands** as a statement about the mode. The table adds that adaptive models decide per call, and §3.7 already rules out conditioning any confirmatory analysis on it.
3. **The numbering follows §7's own list.** Item 1 is the request fields, read from the adapters at `6e1686cb8`; each row states them in its columns, and the paragraph under the tables states the source. The record's completeness, identity, reasoning and budget figures are §7 items 2 to 4 and the completeness gate. The cells give the figures, not the numbers, so neither list is misread.

## 3. What Part 2b does

- **B1:** the tick-position definition is bounded to the first guarded decision cycle, as H-RES-105 gives it.
- **B2–B4:** the configuration tables are rebuilt in all three documents.
  - **The new column:** client library and API version.
  - **The confirmatory cells:** filled from the record and the probes.
  - **The fallback table:** retitled as the configuration a fallback runs in Phase B. The Claude 4.6 temperature cells carry both API versions, as agreed in H-RES-100.
- **B5–B6:** the evidence paragraphs under the tables, including the output caps, timeouts and retries, and the reading of a reported 0.
- **B7–B15:** the exposure tables, filled from the lifecycle monitor of 2026-12-15 to 2026-12-17, with the saved pages named.
- **B16:** §3.9 gains the calendar-fallback paragraph, the `thoughts_tokens` paragraph and the Phase A configuration as run.
- **§3.12:** a new section that incorporates the 48 governing rulings and records by hash. They are kept outside §3.11 so that the registration checker's tree rule is unchanged. Rulings that govern only presentation or the deposit's assembly are left out.

## 4. Freeze conditions

1. **These 8 files land on `main` at the stated sha256 before the freeze,** so that §3.12 is true:
   - in the splice lane: `h_res_62`, `h_res_93`, `news_coverage_disclosure_correction`, `v1_json_values_ruling` and the configuration verification record;
   - with the halt lane: `drawdown_halt_defect_ruling`, `h_res_88` and `h_res_90`.
2. **The halt lane and the forced-exit filter lane land before the filing,** with their ledger entries, as stated in the Part 1 correction §4.
3. **A ledger entry records the slot-identity guard's landing** (H-RES-105): merge `7e4195d80`, the first governed run, and the first decision cycle carrying `slot_id`.
4. **The `v1.json` patch** is made from these post files, under `v1_json_values_ruling_2026-12-16.md`. Research checks it field by field.
5. **The deposit manifest** is generated after the splice lands, with its "Not deposited" list. Research checks it against this receipt before 2026-12-20.

## 5. Edits, verbatim

### B1 — `docs/PRE_REGISTRATION.md`

Anchor (once only, 53 characters, sha256 `045b135b333b315d396211fd2570bd3f061cc6b007c4ce0053dcac2eac72d407`):

````text
not the time its run started or its model was called:
````

Replaced by:

````text
not the time its run started or its model was called, from the 11:00 ET slot of 2026-12-03, the first decision cycle under the slot-identity guard (merge `7e4195d80`, 2026-12-02); rows before it carry no slot identifier and are assigned to slots from their timestamps, as the §3.9 figures are:
````

### B2 — `docs/PRE_REGISTRATION.md`

Anchor (once only, 4420 characters, sha256 `8270fbb8d0e0e013564d4dbd09b94e34b3e5992b13e32c3fb2b2500d0ce98946`):

````text
**Confirmatory cohort and the exploratory arm** — the configuration of Phase B:

| Model | Provider | Pinned identifier (class) | Thinking/reasoning mode | reasoning_effort (provider-standard) | Temperature behavior | Temperature value used |
|---|---|---|---|---|---|---|
| Claude Sonnet 5.5 | Anthropic | `claude-sonnet-5-5` (C) | On: adaptive thinking is the provider default and cannot be disabled. `[VERIFY — December verification]` | `high`, the documented default, sent explicitly | Rejected, on the provider's documentation: a non-default sampling parameter returns an error on this model. `[VERIFY — December verification]`; none is sent in production | None sent (provider default) |
| Claude Opus 5.5 | Anthropic | `claude-opus-5-5` (C) | On: adaptive thinking is always on. `[VERIFY — December verification]` | `medium`, the documented default, sent explicitly | Rejected, on the provider's documentation: a non-default sampling parameter returns an error on this model. `[VERIFY — December verification]`; none is sent in production | None sent (provider default) |
| GPT-6 Astra | OpenAI | `gpt-6-astra` (C) | On: the provider offers no setting that turns reasoning off on this model. `[VERIFY — December verification]` | Provider default. No default level is stated on the provider pages read on 2026-11-21; none is sent unless one is documented or reported by the API. `[VERIFY — December verification]` | `[VERIFY — December verification]`; none is sent in production | None sent (provider default) |
| Grok 4.7 | xAI | `grok-4.7` (C) | On: the provider documents that reasoning cannot be disabled. `[VERIFY — December verification]` | `high`, the documented default, sent explicitly | `[VERIFY — December verification]`; none is sent in production | None sent (provider default) |
| Gemini 4 Argon | Google | `gemini-4-argon` (C) | On: thinking is enabled by default and cannot be disabled. `[VERIFY — December verification]` | `MEDIUM`, the documented default, sent explicitly | `[VERIFY — December verification]`; none is sent in production | None sent (provider default) |
| DeepSeek v4-pro | DeepSeek | `deepseek-v4-pro` (C) | Enabled | `high` | Silently ignored (inoperative in thinking mode) | n/a (inoperative) |

**Pilot cohort and registered fallbacks** — the configuration of Phase A, verified 2026-11-19. A fallback that enters Phase B runs at this configuration:

| Model | Provider | Pinned identifier (class) | Thinking/reasoning mode | reasoning_effort (provider-standard) | Temperature behavior | Temperature value used |
|---|---|---|---|---|---|---|
| Claude Sonnet 4.6 | Anthropic | `claude-sonnet-4-6` (C) | Off: no `thinking` parameter is sent. Not read from a counter; Anthropic reports no reasoning-token count | None sent (provider default) | Honoured when sent (O-2, 2026-11-14); none is sent in production | None sent (provider default) |
| Claude Opus 4.6 | Anthropic | `claude-opus-4-6` (C) | Off: no `thinking` parameter is sent. Not read from a counter; Anthropic reports no reasoning-token count | None sent (provider default) | Honoured when sent (O-2, 2026-11-14); none is sent in production | None sent (provider default) |
| GPT-5.4 | OpenAI | `gpt-5.4-2026-03-05` (D; `config/settings.json` `models.gpt.model`) | Off: zero reasoning tokens on 165 of 165 successful November records through 2026-11-18 | None sent (provider default) | Honoured when sent (O-2, 2026-11-14); none is sent in production | None sent (provider default) |
| Gemini 3.1 Pro | Google | `gemini-3.1-pro-preview` (P) | On: thinking tokens on 164 of 164 successful November records through 2026-11-18 | None sent: no `thinking_config` (provider default) | Honoured when sent (O-2, 2026-11-14); none is sent in production | None sent (provider default) |
| Grok 4.20 Reasoning | xAI | `grok-4.20-0309-reasoning` (D; `config/settings.json` `models.grok.model`) | On: reasoning tokens on 164 of 164 successful November records through 2026-11-18 | Not established from primary sources: xAI documents `reasoning_effort` for Grok 4.5–4.7 only, and the default for `grok-4.20-0309-reasoning` is undocumented. The pipeline sends none; reasoning tokens are present on every successful November record (164 of 164 through 2026-11-18), so reasoning is on at an undocumented provider-default level. | Silently ignored when sent (O-2, 2026-11-14); none is sent in production | None sent (provider default) |
````

Replaced by:

````text
**Confirmatory cohort and the exploratory arm** — the configuration of Phase B:

| Model | Provider | Pinned identifier (class) | Client library and API version | Thinking/reasoning mode | reasoning_effort (provider-standard) | Temperature behavior | Temperature value used |
|---|---|---|---|---|---|---|---|
| Claude Sonnet 5.5 | Anthropic | `claude-sonnet-5-5` (C) | `anthropic` 2.3.0; API version `2026-10-21`; Messages API, streamed | On: adaptive thinking is the provider default and cannot be disabled; the model decides per call whether to reason. December record (117 records, 2026-12-07 to the 15:30 ET tick of 2026-12-17): reasoning tokens above zero on 46 of 117 decision calls (162 to 519), reported as 0 on 71; reported as 0 on all 117 screening calls | `high`, the documented default, sent explicitly (`output_config.effort`) | Rejected at any value, including 1, and `top_p` likewise: HTTP 400 "Extra inputs are not permitted" under API version 2026-10-21 (probe on the production lock, 2026-12-13); none is sent in production | None sent |
| Claude Opus 5.5 | Anthropic | `claude-opus-5-5` (C) | `anthropic` 2.3.0; API version `2026-10-21`; Messages API, streamed | On: adaptive thinking is always on; the model decides per call whether to reason. December record (117 records, 2026-12-07 to the 15:30 ET tick of 2026-12-17): reasoning tokens above zero on 100 of 117 decision calls (120 to 602), reported as 0 on 17; above zero on 62 of 117 screening calls (118 to 504), reported as 0 on 55 | `medium`, the documented default, sent explicitly (`output_config.effort`) | Rejected at any value, including 1, and `top_p` likewise: HTTP 400 "Extra inputs are not permitted" under API version 2026-10-21 (probe on the production lock, 2026-12-13); none is sent in production | None sent |
| GPT-6 Astra | OpenAI | `gpt-6-astra` (C) | `openai` 3.37.0; no dated API version is sent; Chat Completions (`/v1`) | On: the provider offers no setting that turns reasoning off on this model. December record (117 records, 2026-12-07 to the 15:30 ET tick of 2026-12-17): reasoning tokens above zero on 102 of 117 decision calls (35 to 234), reported as 0 on 15; above zero on 116 of 117 screening calls (67 to 223), reported as 0 on 1 | `medium`, sent explicitly (`reasoning_effort`): the level the OpenAI Responses API reports when none is sent (2026-11-21; on the production lock, 2026-12-05). Production calls Chat Completions, which reports no level; there, sending and omitting are shown equivalent by the registered paired test | Accepted only at the default (1): temperature 0.3 returned HTTP 400, "Only the default (1) value is supported" (probe on the production lock, 2026-12-13); none is sent in production | None sent |
| Grok 4.7 | xAI | `grok-4.7` (C) | `requests` 2.34.2, no provider SDK; no dated API version is sent; `https://api.x.ai/v1/chat/completions` | On: the provider documents that reasoning cannot be disabled. December record (117 records, 2026-12-07 to the 15:30 ET tick of 2026-12-17): reasoning tokens above zero on 117 of 117 decision calls (1,336 to 10,142) and 117 of 117 screening calls (583 to 4,940) | `high`, the documented default, sent explicitly | Accepted; effect not established (probe on the production lock, 2026-12-13: the default, 0 and 2 gave the same answer in 25, 25 and 24 of 25 calls). Range validated: 5.0 rejected, 2 accepted. Documented: "Values above 1 are sampled at 1." None is sent in production | None sent |
| Gemini 4 Argon | Google | `gemini-4-argon` (C) | `google-genai` 2.33.0; API version `v1beta`; `generateContent` | On: thinking is enabled by default and cannot be disabled. December record before the identity event (through the 13:30 ET tick of 2026-12-15): thinking tokens above zero on 53 of 86 decision calls (43 to 568), field absent on 33; above zero on 1 of 87 screening calls (272), absent on 86; where absent, total minus prompt minus answer tokens is 0 on 119 of 119 calls. **Identity failed from the 14:00 ET tick of 2026-12-15**, when Google routed the identifier to `gemini-4-carbon`; completeness 0.735 (86 of 117) over the window (§3.10) | `MEDIUM`, the documented default, sent explicitly | Accepted; effect not established (probe on the production lock, 2026-12-13: the same answer in all 75 calls at the default, 0 and 2). Range validated: 5.0 rejected ("temperature must be in the range [0.0, 2.0]"). The provider documents the field as "silently ignored on Gemini 3.6 Flash and newer models"; the page does not name this model. None is sent in production | None sent |
| DeepSeek v4-pro | DeepSeek | `deepseek-v4-pro` (C) | `requests` 2.34.2, no provider SDK; no dated API version is sent; `https://api.deepseek.com/v1/chat/completions` | Enabled (`thinking: enabled`). December record (117 records, 2026-12-07 to the 15:30 ET tick of 2026-12-17): reasoning tokens above zero on 117 of 117 decision calls (836 to 7,396) and 117 of 117 screening calls (593 to 6,188) | `high` | Silently ignored (inoperative in thinking mode) | n/a (inoperative) |

**Registered fallbacks** — the configuration a fallback runs if it enters Phase B. These are the Phase A pilot cohort's models; their configuration as run in Phase A, before the dependency lock, is in §3.9:

| Model | Provider | Pinned identifier (class) | Client library and API version | Thinking/reasoning mode | reasoning_effort (provider-standard) | Temperature behavior | Temperature value used |
|---|---|---|---|---|---|---|---|
| Claude Sonnet 4.6 | Anthropic | `claude-sonnet-4-6` (C) | `anthropic` 2.3.0; API version `2026-10-21`; Messages API | Off: no `thinking` parameter is sent. Anthropic reports no reasoning-token count (none on 234 of 234 calls in the December record (117 records, 2026-12-07 to the 15:30 ET tick of 2026-12-17)) | None sent (provider default) | Honoured when sent under API version 2023-06-01 (O-2, 2026-11-14); rejected at any value under API version 2026-10-21, on which the arm runs from the 12:00 ET tick of 2026-10-21 (probe on the production lock, 2026-12-13); none is sent in production | None sent |
| Claude Opus 4.6 | Anthropic | `claude-opus-4-6` (C) | `anthropic` 2.3.0; API version `2026-10-21`; Messages API | Off: no `thinking` parameter is sent. Anthropic reports no reasoning-token count (none on 234 of 234 calls in the December record (117 records, 2026-12-07 to the 15:30 ET tick of 2026-12-17)) | None sent (provider default) | Honoured when sent under API version 2023-06-01 (O-2, 2026-11-14); rejected at any value under API version 2026-10-21, on which the arm runs from the 12:00 ET tick of 2026-10-21 (probe on the production lock, 2026-12-13); none is sent in production | None sent |
| GPT-5.4 | OpenAI | `gpt-5.4-2026-03-05` (D; `config/settings.json` `models.gpt.model`) | `openai` 3.37.0; no dated API version is sent; Chat Completions (`/v1`) | Off: reasoning tokens reported as 0 on 234 of 234 calls in the December record (117 records, 2026-12-07 to the 15:30 ET tick of 2026-12-17) | None sent (provider default) | Honoured when sent (O-2, 2026-11-14, before the dependency lock); none is sent in production | None sent |
| Gemini 3.1 Pro | Google | `gemini-3.1-pro-preview` (P) | `google-genai` 2.33.0; API version `v1beta`; `generateContent` | On: thinking tokens above zero on 117 of 117 decision calls (916 to 5,241) and 117 of 117 screening calls (907 to 3,992) in the December record (117 records, 2026-12-07 to the 15:30 ET tick of 2026-12-17) | None sent: no `thinking_config` (provider default) | Honoured when sent (O-2, 2026-11-14, before the dependency lock); none is sent in production | None sent |
| Grok 4.20 Reasoning | xAI | `grok-4.20-0309-reasoning` (D; `config/settings.json` `models.grok.model`) | `requests` 2.34.2, no provider SDK; no dated API version is sent; `https://api.x.ai/v1/chat/completions` | On: reasoning tokens above zero on 117 of 117 decision calls (1,809 to 7,902) and 117 of 117 screening calls (1,249 to 4,289) in the December record (117 records, 2026-12-07 to the 15:30 ET tick of 2026-12-17) | Not established from primary sources: xAI documents `reasoning_effort` for Grok 4.5–4.7 only, and the default for `grok-4.20-0309-reasoning` is undocumented. The pipeline sends none, and reasoning is on at an undocumented provider-default level. | Silently ignored when sent (O-2, 2026-11-14, before the dependency lock); none is sent in production | None sent |
````

### B3 — `docs/METHODOLOGY.md`

Anchor (once only, 4420 characters, sha256 `8270fbb8d0e0e013564d4dbd09b94e34b3e5992b13e32c3fb2b2500d0ce98946`):

````text
**Confirmatory cohort and the exploratory arm** — the configuration of Phase B:

| Model | Provider | Pinned identifier (class) | Thinking/reasoning mode | reasoning_effort (provider-standard) | Temperature behavior | Temperature value used |
|---|---|---|---|---|---|---|
| Claude Sonnet 5.5 | Anthropic | `claude-sonnet-5-5` (C) | On: adaptive thinking is the provider default and cannot be disabled. `[VERIFY — December verification]` | `high`, the documented default, sent explicitly | Rejected, on the provider's documentation: a non-default sampling parameter returns an error on this model. `[VERIFY — December verification]`; none is sent in production | None sent (provider default) |
| Claude Opus 5.5 | Anthropic | `claude-opus-5-5` (C) | On: adaptive thinking is always on. `[VERIFY — December verification]` | `medium`, the documented default, sent explicitly | Rejected, on the provider's documentation: a non-default sampling parameter returns an error on this model. `[VERIFY — December verification]`; none is sent in production | None sent (provider default) |
| GPT-6 Astra | OpenAI | `gpt-6-astra` (C) | On: the provider offers no setting that turns reasoning off on this model. `[VERIFY — December verification]` | Provider default. No default level is stated on the provider pages read on 2026-11-21; none is sent unless one is documented or reported by the API. `[VERIFY — December verification]` | `[VERIFY — December verification]`; none is sent in production | None sent (provider default) |
| Grok 4.7 | xAI | `grok-4.7` (C) | On: the provider documents that reasoning cannot be disabled. `[VERIFY — December verification]` | `high`, the documented default, sent explicitly | `[VERIFY — December verification]`; none is sent in production | None sent (provider default) |
| Gemini 4 Argon | Google | `gemini-4-argon` (C) | On: thinking is enabled by default and cannot be disabled. `[VERIFY — December verification]` | `MEDIUM`, the documented default, sent explicitly | `[VERIFY — December verification]`; none is sent in production | None sent (provider default) |
| DeepSeek v4-pro | DeepSeek | `deepseek-v4-pro` (C) | Enabled | `high` | Silently ignored (inoperative in thinking mode) | n/a (inoperative) |

**Pilot cohort and registered fallbacks** — the configuration of Phase A, verified 2026-11-19. A fallback that enters Phase B runs at this configuration:

| Model | Provider | Pinned identifier (class) | Thinking/reasoning mode | reasoning_effort (provider-standard) | Temperature behavior | Temperature value used |
|---|---|---|---|---|---|---|
| Claude Sonnet 4.6 | Anthropic | `claude-sonnet-4-6` (C) | Off: no `thinking` parameter is sent. Not read from a counter; Anthropic reports no reasoning-token count | None sent (provider default) | Honoured when sent (O-2, 2026-11-14); none is sent in production | None sent (provider default) |
| Claude Opus 4.6 | Anthropic | `claude-opus-4-6` (C) | Off: no `thinking` parameter is sent. Not read from a counter; Anthropic reports no reasoning-token count | None sent (provider default) | Honoured when sent (O-2, 2026-11-14); none is sent in production | None sent (provider default) |
| GPT-5.4 | OpenAI | `gpt-5.4-2026-03-05` (D; `config/settings.json` `models.gpt.model`) | Off: zero reasoning tokens on 165 of 165 successful November records through 2026-11-18 | None sent (provider default) | Honoured when sent (O-2, 2026-11-14); none is sent in production | None sent (provider default) |
| Gemini 3.1 Pro | Google | `gemini-3.1-pro-preview` (P) | On: thinking tokens on 164 of 164 successful November records through 2026-11-18 | None sent: no `thinking_config` (provider default) | Honoured when sent (O-2, 2026-11-14); none is sent in production | None sent (provider default) |
| Grok 4.20 Reasoning | xAI | `grok-4.20-0309-reasoning` (D; `config/settings.json` `models.grok.model`) | On: reasoning tokens on 164 of 164 successful November records through 2026-11-18 | Not established from primary sources: xAI documents `reasoning_effort` for Grok 4.5–4.7 only, and the default for `grok-4.20-0309-reasoning` is undocumented. The pipeline sends none; reasoning tokens are present on every successful November record (164 of 164 through 2026-11-18), so reasoning is on at an undocumented provider-default level. | Silently ignored when sent (O-2, 2026-11-14); none is sent in production | None sent (provider default) |
````

Replaced by:

````text
**Confirmatory cohort and the exploratory arm** — the configuration of Phase B:

| Model | Provider | Pinned identifier (class) | Client library and API version | Thinking/reasoning mode | reasoning_effort (provider-standard) | Temperature behavior | Temperature value used |
|---|---|---|---|---|---|---|---|
| Claude Sonnet 5.5 | Anthropic | `claude-sonnet-5-5` (C) | `anthropic` 2.3.0; API version `2026-10-21`; Messages API, streamed | On: adaptive thinking is the provider default and cannot be disabled; the model decides per call whether to reason. December record (117 records, 2026-12-07 to the 15:30 ET tick of 2026-12-17): reasoning tokens above zero on 46 of 117 decision calls (162 to 519), reported as 0 on 71; reported as 0 on all 117 screening calls | `high`, the documented default, sent explicitly (`output_config.effort`) | Rejected at any value, including 1, and `top_p` likewise: HTTP 400 "Extra inputs are not permitted" under API version 2026-10-21 (probe on the production lock, 2026-12-13); none is sent in production | None sent |
| Claude Opus 5.5 | Anthropic | `claude-opus-5-5` (C) | `anthropic` 2.3.0; API version `2026-10-21`; Messages API, streamed | On: adaptive thinking is always on; the model decides per call whether to reason. December record (117 records, 2026-12-07 to the 15:30 ET tick of 2026-12-17): reasoning tokens above zero on 100 of 117 decision calls (120 to 602), reported as 0 on 17; above zero on 62 of 117 screening calls (118 to 504), reported as 0 on 55 | `medium`, the documented default, sent explicitly (`output_config.effort`) | Rejected at any value, including 1, and `top_p` likewise: HTTP 400 "Extra inputs are not permitted" under API version 2026-10-21 (probe on the production lock, 2026-12-13); none is sent in production | None sent |
| GPT-6 Astra | OpenAI | `gpt-6-astra` (C) | `openai` 3.37.0; no dated API version is sent; Chat Completions (`/v1`) | On: the provider offers no setting that turns reasoning off on this model. December record (117 records, 2026-12-07 to the 15:30 ET tick of 2026-12-17): reasoning tokens above zero on 102 of 117 decision calls (35 to 234), reported as 0 on 15; above zero on 116 of 117 screening calls (67 to 223), reported as 0 on 1 | `medium`, sent explicitly (`reasoning_effort`): the level the OpenAI Responses API reports when none is sent (2026-11-21; on the production lock, 2026-12-05). Production calls Chat Completions, which reports no level; there, sending and omitting are shown equivalent by the registered paired test | Accepted only at the default (1): temperature 0.3 returned HTTP 400, "Only the default (1) value is supported" (probe on the production lock, 2026-12-13); none is sent in production | None sent |
| Grok 4.7 | xAI | `grok-4.7` (C) | `requests` 2.34.2, no provider SDK; no dated API version is sent; `https://api.x.ai/v1/chat/completions` | On: the provider documents that reasoning cannot be disabled. December record (117 records, 2026-12-07 to the 15:30 ET tick of 2026-12-17): reasoning tokens above zero on 117 of 117 decision calls (1,336 to 10,142) and 117 of 117 screening calls (583 to 4,940) | `high`, the documented default, sent explicitly | Accepted; effect not established (probe on the production lock, 2026-12-13: the default, 0 and 2 gave the same answer in 25, 25 and 24 of 25 calls). Range validated: 5.0 rejected, 2 accepted. Documented: "Values above 1 are sampled at 1." None is sent in production | None sent |
| Gemini 4 Argon | Google | `gemini-4-argon` (C) | `google-genai` 2.33.0; API version `v1beta`; `generateContent` | On: thinking is enabled by default and cannot be disabled. December record before the identity event (through the 13:30 ET tick of 2026-12-15): thinking tokens above zero on 53 of 86 decision calls (43 to 568), field absent on 33; above zero on 1 of 87 screening calls (272), absent on 86; where absent, total minus prompt minus answer tokens is 0 on 119 of 119 calls. **Identity failed from the 14:00 ET tick of 2026-12-15**, when Google routed the identifier to `gemini-4-carbon`; completeness 0.735 (86 of 117) over the window (§3.10) | `MEDIUM`, the documented default, sent explicitly | Accepted; effect not established (probe on the production lock, 2026-12-13: the same answer in all 75 calls at the default, 0 and 2). Range validated: 5.0 rejected ("temperature must be in the range [0.0, 2.0]"). The provider documents the field as "silently ignored on Gemini 3.6 Flash and newer models"; the page does not name this model. None is sent in production | None sent |
| DeepSeek v4-pro | DeepSeek | `deepseek-v4-pro` (C) | `requests` 2.34.2, no provider SDK; no dated API version is sent; `https://api.deepseek.com/v1/chat/completions` | Enabled (`thinking: enabled`). December record (117 records, 2026-12-07 to the 15:30 ET tick of 2026-12-17): reasoning tokens above zero on 117 of 117 decision calls (836 to 7,396) and 117 of 117 screening calls (593 to 6,188) | `high` | Silently ignored (inoperative in thinking mode) | n/a (inoperative) |

**Registered fallbacks** — the configuration a fallback runs if it enters Phase B. These are the Phase A pilot cohort's models; their configuration as run in Phase A, before the dependency lock, is in §3.9:

| Model | Provider | Pinned identifier (class) | Client library and API version | Thinking/reasoning mode | reasoning_effort (provider-standard) | Temperature behavior | Temperature value used |
|---|---|---|---|---|---|---|---|
| Claude Sonnet 4.6 | Anthropic | `claude-sonnet-4-6` (C) | `anthropic` 2.3.0; API version `2026-10-21`; Messages API | Off: no `thinking` parameter is sent. Anthropic reports no reasoning-token count (none on 234 of 234 calls in the December record (117 records, 2026-12-07 to the 15:30 ET tick of 2026-12-17)) | None sent (provider default) | Honoured when sent under API version 2023-06-01 (O-2, 2026-11-14); rejected at any value under API version 2026-10-21, on which the arm runs from the 12:00 ET tick of 2026-10-21 (probe on the production lock, 2026-12-13); none is sent in production | None sent |
| Claude Opus 4.6 | Anthropic | `claude-opus-4-6` (C) | `anthropic` 2.3.0; API version `2026-10-21`; Messages API | Off: no `thinking` parameter is sent. Anthropic reports no reasoning-token count (none on 234 of 234 calls in the December record (117 records, 2026-12-07 to the 15:30 ET tick of 2026-12-17)) | None sent (provider default) | Honoured when sent under API version 2023-06-01 (O-2, 2026-11-14); rejected at any value under API version 2026-10-21, on which the arm runs from the 12:00 ET tick of 2026-10-21 (probe on the production lock, 2026-12-13); none is sent in production | None sent |
| GPT-5.4 | OpenAI | `gpt-5.4-2026-03-05` (D; `config/settings.json` `models.gpt.model`) | `openai` 3.37.0; no dated API version is sent; Chat Completions (`/v1`) | Off: reasoning tokens reported as 0 on 234 of 234 calls in the December record (117 records, 2026-12-07 to the 15:30 ET tick of 2026-12-17) | None sent (provider default) | Honoured when sent (O-2, 2026-11-14, before the dependency lock); none is sent in production | None sent |
| Gemini 3.1 Pro | Google | `gemini-3.1-pro-preview` (P) | `google-genai` 2.33.0; API version `v1beta`; `generateContent` | On: thinking tokens above zero on 117 of 117 decision calls (916 to 5,241) and 117 of 117 screening calls (907 to 3,992) in the December record (117 records, 2026-12-07 to the 15:30 ET tick of 2026-12-17) | None sent: no `thinking_config` (provider default) | Honoured when sent (O-2, 2026-11-14, before the dependency lock); none is sent in production | None sent |
| Grok 4.20 Reasoning | xAI | `grok-4.20-0309-reasoning` (D; `config/settings.json` `models.grok.model`) | `requests` 2.34.2, no provider SDK; no dated API version is sent; `https://api.x.ai/v1/chat/completions` | On: reasoning tokens above zero on 117 of 117 decision calls (1,809 to 7,902) and 117 of 117 screening calls (1,249 to 4,289) in the December record (117 records, 2026-12-07 to the 15:30 ET tick of 2026-12-17) | Not established from primary sources: xAI documents `reasoning_effort` for Grok 4.5–4.7 only, and the default for `grok-4.20-0309-reasoning` is undocumented. The pipeline sends none, and reasoning is on at an undocumented provider-default level. | Silently ignored when sent (O-2, 2026-11-14, before the dependency lock); none is sent in production | None sent |
````

### B4 — `docs/RQ5-RQ6-specification.md`

Anchor (once only, 4420 characters, sha256 `8270fbb8d0e0e013564d4dbd09b94e34b3e5992b13e32c3fb2b2500d0ce98946`):

````text
**Confirmatory cohort and the exploratory arm** — the configuration of Phase B:

| Model | Provider | Pinned identifier (class) | Thinking/reasoning mode | reasoning_effort (provider-standard) | Temperature behavior | Temperature value used |
|---|---|---|---|---|---|---|
| Claude Sonnet 5.5 | Anthropic | `claude-sonnet-5-5` (C) | On: adaptive thinking is the provider default and cannot be disabled. `[VERIFY — December verification]` | `high`, the documented default, sent explicitly | Rejected, on the provider's documentation: a non-default sampling parameter returns an error on this model. `[VERIFY — December verification]`; none is sent in production | None sent (provider default) |
| Claude Opus 5.5 | Anthropic | `claude-opus-5-5` (C) | On: adaptive thinking is always on. `[VERIFY — December verification]` | `medium`, the documented default, sent explicitly | Rejected, on the provider's documentation: a non-default sampling parameter returns an error on this model. `[VERIFY — December verification]`; none is sent in production | None sent (provider default) |
| GPT-6 Astra | OpenAI | `gpt-6-astra` (C) | On: the provider offers no setting that turns reasoning off on this model. `[VERIFY — December verification]` | Provider default. No default level is stated on the provider pages read on 2026-11-21; none is sent unless one is documented or reported by the API. `[VERIFY — December verification]` | `[VERIFY — December verification]`; none is sent in production | None sent (provider default) |
| Grok 4.7 | xAI | `grok-4.7` (C) | On: the provider documents that reasoning cannot be disabled. `[VERIFY — December verification]` | `high`, the documented default, sent explicitly | `[VERIFY — December verification]`; none is sent in production | None sent (provider default) |
| Gemini 4 Argon | Google | `gemini-4-argon` (C) | On: thinking is enabled by default and cannot be disabled. `[VERIFY — December verification]` | `MEDIUM`, the documented default, sent explicitly | `[VERIFY — December verification]`; none is sent in production | None sent (provider default) |
| DeepSeek v4-pro | DeepSeek | `deepseek-v4-pro` (C) | Enabled | `high` | Silently ignored (inoperative in thinking mode) | n/a (inoperative) |

**Pilot cohort and registered fallbacks** — the configuration of Phase A, verified 2026-11-19. A fallback that enters Phase B runs at this configuration:

| Model | Provider | Pinned identifier (class) | Thinking/reasoning mode | reasoning_effort (provider-standard) | Temperature behavior | Temperature value used |
|---|---|---|---|---|---|---|
| Claude Sonnet 4.6 | Anthropic | `claude-sonnet-4-6` (C) | Off: no `thinking` parameter is sent. Not read from a counter; Anthropic reports no reasoning-token count | None sent (provider default) | Honoured when sent (O-2, 2026-11-14); none is sent in production | None sent (provider default) |
| Claude Opus 4.6 | Anthropic | `claude-opus-4-6` (C) | Off: no `thinking` parameter is sent. Not read from a counter; Anthropic reports no reasoning-token count | None sent (provider default) | Honoured when sent (O-2, 2026-11-14); none is sent in production | None sent (provider default) |
| GPT-5.4 | OpenAI | `gpt-5.4-2026-03-05` (D; `config/settings.json` `models.gpt.model`) | Off: zero reasoning tokens on 165 of 165 successful November records through 2026-11-18 | None sent (provider default) | Honoured when sent (O-2, 2026-11-14); none is sent in production | None sent (provider default) |
| Gemini 3.1 Pro | Google | `gemini-3.1-pro-preview` (P) | On: thinking tokens on 164 of 164 successful November records through 2026-11-18 | None sent: no `thinking_config` (provider default) | Honoured when sent (O-2, 2026-11-14); none is sent in production | None sent (provider default) |
| Grok 4.20 Reasoning | xAI | `grok-4.20-0309-reasoning` (D; `config/settings.json` `models.grok.model`) | On: reasoning tokens on 164 of 164 successful November records through 2026-11-18 | Not established from primary sources: xAI documents `reasoning_effort` for Grok 4.5–4.7 only, and the default for `grok-4.20-0309-reasoning` is undocumented. The pipeline sends none; reasoning tokens are present on every successful November record (164 of 164 through 2026-11-18), so reasoning is on at an undocumented provider-default level. | Silently ignored when sent (O-2, 2026-11-14); none is sent in production | None sent (provider default) |
````

Replaced by:

````text
**Confirmatory cohort and the exploratory arm** — the configuration of Phase B:

| Model | Provider | Pinned identifier (class) | Client library and API version | Thinking/reasoning mode | reasoning_effort (provider-standard) | Temperature behavior | Temperature value used |
|---|---|---|---|---|---|---|---|
| Claude Sonnet 5.5 | Anthropic | `claude-sonnet-5-5` (C) | `anthropic` 2.3.0; API version `2026-10-21`; Messages API, streamed | On: adaptive thinking is the provider default and cannot be disabled; the model decides per call whether to reason. December record (117 records, 2026-12-07 to the 15:30 ET tick of 2026-12-17): reasoning tokens above zero on 46 of 117 decision calls (162 to 519), reported as 0 on 71; reported as 0 on all 117 screening calls | `high`, the documented default, sent explicitly (`output_config.effort`) | Rejected at any value, including 1, and `top_p` likewise: HTTP 400 "Extra inputs are not permitted" under API version 2026-10-21 (probe on the production lock, 2026-12-13); none is sent in production | None sent |
| Claude Opus 5.5 | Anthropic | `claude-opus-5-5` (C) | `anthropic` 2.3.0; API version `2026-10-21`; Messages API, streamed | On: adaptive thinking is always on; the model decides per call whether to reason. December record (117 records, 2026-12-07 to the 15:30 ET tick of 2026-12-17): reasoning tokens above zero on 100 of 117 decision calls (120 to 602), reported as 0 on 17; above zero on 62 of 117 screening calls (118 to 504), reported as 0 on 55 | `medium`, the documented default, sent explicitly (`output_config.effort`) | Rejected at any value, including 1, and `top_p` likewise: HTTP 400 "Extra inputs are not permitted" under API version 2026-10-21 (probe on the production lock, 2026-12-13); none is sent in production | None sent |
| GPT-6 Astra | OpenAI | `gpt-6-astra` (C) | `openai` 3.37.0; no dated API version is sent; Chat Completions (`/v1`) | On: the provider offers no setting that turns reasoning off on this model. December record (117 records, 2026-12-07 to the 15:30 ET tick of 2026-12-17): reasoning tokens above zero on 102 of 117 decision calls (35 to 234), reported as 0 on 15; above zero on 116 of 117 screening calls (67 to 223), reported as 0 on 1 | `medium`, sent explicitly (`reasoning_effort`): the level the OpenAI Responses API reports when none is sent (2026-11-21; on the production lock, 2026-12-05). Production calls Chat Completions, which reports no level; there, sending and omitting are shown equivalent by the registered paired test | Accepted only at the default (1): temperature 0.3 returned HTTP 400, "Only the default (1) value is supported" (probe on the production lock, 2026-12-13); none is sent in production | None sent |
| Grok 4.7 | xAI | `grok-4.7` (C) | `requests` 2.34.2, no provider SDK; no dated API version is sent; `https://api.x.ai/v1/chat/completions` | On: the provider documents that reasoning cannot be disabled. December record (117 records, 2026-12-07 to the 15:30 ET tick of 2026-12-17): reasoning tokens above zero on 117 of 117 decision calls (1,336 to 10,142) and 117 of 117 screening calls (583 to 4,940) | `high`, the documented default, sent explicitly | Accepted; effect not established (probe on the production lock, 2026-12-13: the default, 0 and 2 gave the same answer in 25, 25 and 24 of 25 calls). Range validated: 5.0 rejected, 2 accepted. Documented: "Values above 1 are sampled at 1." None is sent in production | None sent |
| Gemini 4 Argon | Google | `gemini-4-argon` (C) | `google-genai` 2.33.0; API version `v1beta`; `generateContent` | On: thinking is enabled by default and cannot be disabled. December record before the identity event (through the 13:30 ET tick of 2026-12-15): thinking tokens above zero on 53 of 86 decision calls (43 to 568), field absent on 33; above zero on 1 of 87 screening calls (272), absent on 86; where absent, total minus prompt minus answer tokens is 0 on 119 of 119 calls. **Identity failed from the 14:00 ET tick of 2026-12-15**, when Google routed the identifier to `gemini-4-carbon`; completeness 0.735 (86 of 117) over the window (§3.10) | `MEDIUM`, the documented default, sent explicitly | Accepted; effect not established (probe on the production lock, 2026-12-13: the same answer in all 75 calls at the default, 0 and 2). Range validated: 5.0 rejected ("temperature must be in the range [0.0, 2.0]"). The provider documents the field as "silently ignored on Gemini 3.6 Flash and newer models"; the page does not name this model. None is sent in production | None sent |
| DeepSeek v4-pro | DeepSeek | `deepseek-v4-pro` (C) | `requests` 2.34.2, no provider SDK; no dated API version is sent; `https://api.deepseek.com/v1/chat/completions` | Enabled (`thinking: enabled`). December record (117 records, 2026-12-07 to the 15:30 ET tick of 2026-12-17): reasoning tokens above zero on 117 of 117 decision calls (836 to 7,396) and 117 of 117 screening calls (593 to 6,188) | `high` | Silently ignored (inoperative in thinking mode) | n/a (inoperative) |

**Registered fallbacks** — the configuration a fallback runs if it enters Phase B. These are the Phase A pilot cohort's models; their configuration as run in Phase A, before the dependency lock, is in §3.9:

| Model | Provider | Pinned identifier (class) | Client library and API version | Thinking/reasoning mode | reasoning_effort (provider-standard) | Temperature behavior | Temperature value used |
|---|---|---|---|---|---|---|---|
| Claude Sonnet 4.6 | Anthropic | `claude-sonnet-4-6` (C) | `anthropic` 2.3.0; API version `2026-10-21`; Messages API | Off: no `thinking` parameter is sent. Anthropic reports no reasoning-token count (none on 234 of 234 calls in the December record (117 records, 2026-12-07 to the 15:30 ET tick of 2026-12-17)) | None sent (provider default) | Honoured when sent under API version 2023-06-01 (O-2, 2026-11-14); rejected at any value under API version 2026-10-21, on which the arm runs from the 12:00 ET tick of 2026-10-21 (probe on the production lock, 2026-12-13); none is sent in production | None sent |
| Claude Opus 4.6 | Anthropic | `claude-opus-4-6` (C) | `anthropic` 2.3.0; API version `2026-10-21`; Messages API | Off: no `thinking` parameter is sent. Anthropic reports no reasoning-token count (none on 234 of 234 calls in the December record (117 records, 2026-12-07 to the 15:30 ET tick of 2026-12-17)) | None sent (provider default) | Honoured when sent under API version 2023-06-01 (O-2, 2026-11-14); rejected at any value under API version 2026-10-21, on which the arm runs from the 12:00 ET tick of 2026-10-21 (probe on the production lock, 2026-12-13); none is sent in production | None sent |
| GPT-5.4 | OpenAI | `gpt-5.4-2026-03-05` (D; `config/settings.json` `models.gpt.model`) | `openai` 3.37.0; no dated API version is sent; Chat Completions (`/v1`) | Off: reasoning tokens reported as 0 on 234 of 234 calls in the December record (117 records, 2026-12-07 to the 15:30 ET tick of 2026-12-17) | None sent (provider default) | Honoured when sent (O-2, 2026-11-14, before the dependency lock); none is sent in production | None sent |
| Gemini 3.1 Pro | Google | `gemini-3.1-pro-preview` (P) | `google-genai` 2.33.0; API version `v1beta`; `generateContent` | On: thinking tokens above zero on 117 of 117 decision calls (916 to 5,241) and 117 of 117 screening calls (907 to 3,992) in the December record (117 records, 2026-12-07 to the 15:30 ET tick of 2026-12-17) | None sent: no `thinking_config` (provider default) | Honoured when sent (O-2, 2026-11-14, before the dependency lock); none is sent in production | None sent |
| Grok 4.20 Reasoning | xAI | `grok-4.20-0309-reasoning` (D; `config/settings.json` `models.grok.model`) | `requests` 2.34.2, no provider SDK; no dated API version is sent; `https://api.x.ai/v1/chat/completions` | On: reasoning tokens above zero on 117 of 117 decision calls (1,809 to 7,902) and 117 of 117 screening calls (1,249 to 4,289) in the December record (117 records, 2026-12-07 to the 15:30 ET tick of 2026-12-17) | Not established from primary sources: xAI documents `reasoning_effort` for Grok 4.5–4.7 only, and the default for `grok-4.20-0309-reasoning` is undocumented. The pipeline sends none, and reasoning is on at an undocumented provider-default level. | Silently ignored when sent (O-2, 2026-11-14, before the dependency lock); none is sent in production | None sent |
````

### B5 — `docs/PRE_REGISTRATION.md`

Anchor (once only, 1020 characters, sha256 `9950dc702418cc6e9fb9e9d414b9e222e6fdf279bc395d0f9d1353ceeb685e60`):

````text
For the pilot cohort and DeepSeek, the four configuration columns record the per-model API-configuration verification of 2026-11-19 (`docs/registrations/api_configuration_verification.md`): what each adapter sends, read from the code, and what the November record shows. The temperature-behavior column records what Operations' O-2 verification of 2026-11-14 found when a temperature was sent outside production; production sends none. The five confirmatory identifiers are undated, and no dated identifier is listed beneath any of them on the provider pages read on 2026-11-21, so each is class C; whether a provider documents its identifier as a fixed snapshot is recorded in the identity-monitoring registration. The confirmatory rows state each provider's documentation as read on 2026-11-21 and the rules of `docs/registrations/cohort_refresh_ruling.md` §5. Their evidence is the December 2026 verification of the refreshed arms, which is a condition of the freeze (§7 of that ruling) and replaces each marked cell.
````

Replaced by:

````text
The five confirmatory identifiers are undated, and no dated identifier is listed beneath any of them on the provider pages read on 2026-11-21, so each is class C; whether a provider documents its identifier as a fixed snapshot is recorded in the identity-monitoring registration. **Evidence.** Every row's request fields are read from the adapters at `6e1686cb8` (unchanged since 2026-12-05) and the client libraries are the pins of `requirements.txt`; the API versions shown are those the pinned clients send by default, and the adapters set none. The December figures are from the configuration verification record (§3.12): production records from 2026-12-07 through the 15:30 ET tick of 2026-12-17, 117 per arm over 9 sessions, each with a screening call and a decision call. On that record every arm except Gemini 4 Argon has completeness 117 of 117, a response naming its configured identifier on 234 of 234 calls, and no call that ended on its output cap; Gemini 4 Argon fails completeness and identity from the 14:00 ET tick of 2026-12-15 (§3.10). Output caps: 20,480 tokens, reasoning and answer together, for Claude Sonnet 5.5, Claude Opus 5.5, GPT-6 Astra and Gemini 4 Argon; 16,384 tokens for the answer only, for Grok 4.7; 16,384 tokens for every fallback and for DeepSeek v4-pro. Every arm has a 300-second timeout per call, cut to the time left before the tick deadline of 810 seconds, and no client retries. A reported reasoning count of 0 is the provider's count for a call that did not reason: reasoning is on as a mode, adaptive models decide per call, and no confirmatory analysis conditions on it (§3.7). The temperature columns record the probes of 2026-11-14 (O-2, before the dependency lock) and 2026-12-13 (on the production lock, `docs/ops/temperature_probe_2026-12-13/`); production sends no sampling parameter. The rules for the confirmatory rows are those of `docs/registrations/cohort_refresh_ruling.md` §5.
````

### B6 — `docs/METHODOLOGY.md`

Anchor (once only, 235 characters, sha256 `c3743f889877b066a5dad36d5eeacf6853c62971afcc9bcf830b4cef59851b93`):

````text
The confirmatory rows state each provider's documentation as read on 2026-11-21; their evidence is the December 2026 verification, which replaces each marked cell before the freeze, and their temperature behavior may also be: rejected.
````

Replaced by:

````text
Every row's December evidence is the configuration verification record (`docs/ops/config_verification_2026-12-17/config_verification_record_2026-12-17.md`) and the temperature probes of 2026-12-13 (`docs/ops/temperature_probe_2026-12-13/`), as stated under the canonical table; temperature behavior may also be: rejected, or accepted only at the default.
````

### B7 — `docs/PRE_REGISTRATION.md`

Anchor (once only, 124 characters, sha256 `8e98b5bd67510df341f9c78881ea97ab6b35b85769293a4a35a794884899155b`):

````text
**Exposure table.** Populated from the deposit-day lifecycle audit (Monitoring mechanism, below) as of the OSF deposit date.
````

Replaced by:

````text
**Exposure table.** Populated from the lifecycle monitor's entries of 2026-12-15 to 2026-12-17 (Monitoring mechanism, below; `docs/ops/provider_pages_2026-12-15/`, `…-16/` and `…-17/`, each with a `MANIFEST.json`; the 2026-12-17 manifest's sha256 is `dd94ad3ababa13712d42db5cbd30e9c13dcef9bb1a1853708f61f2ad7cff800d`). The deposit-day audit on the filing date confirms them, and any change is recorded in the amendment log.
````

### B8 — `docs/PRE_REGISTRATION.md`

Anchor (once only, 158 characters, sha256 `0fefe0c313bb17994b556926caa0372007a019f3cfbbf419fddaed3954fdc904`):

````text
| `gpt-6-astra` | OpenAI | `[VERIFY — deposit-day audit]` | `[VERIFY — deposit-day audit]` | `[VERIFY — deposit-day audit]` | `[VERIFY — deposit-day audit]` |
````

Replaced by:

````text
| `gpt-6-astra` | OpenAI | Available (released 2026-09-03); no deprecation notice | No date published. OpenAI gives at least 6 months' notice before retiring a generally available model, unless safety or compliance concerns require a faster timeline | No date published; a notice given from now on could take effect inside the window | https://developers.openai.com/api/docs/deprecations (saved 2026-12-17 in `docs/ops/provider_pages_2026-12-17/`: `openai_deprecations.html`, `openai_model_gpt_6_astra.html`) |
````

### B9 — `docs/PRE_REGISTRATION.md`

Anchor (once only, 152 characters, sha256 `ce408ef4443077b4c12a6fd11d30c0cf749e904a5f2962f5806004e871a46b0a`):

````text
| `grok-4.7` | xAI | `[VERIFY — deposit-day audit]` | `[VERIFY — deposit-day audit]` | `[VERIFY — deposit-day audit]` | `[VERIFY — deposit-day audit]` |
````

Replaced by:

````text
| `grok-4.7` | xAI | Available (released 2026-09-21); no deprecation notice | No date published, and no minimum notice period stated on the saved xAI pages. xAI has kept retired identifiers answering by redirecting them to another model (2026-05-15) | No date published; a notice given from now on could take effect inside the window | https://docs.x.ai/developers/release-notes; https://docs.x.ai/developers/models/grok-4.7 (saved 2026-12-17 in `docs/ops/provider_pages_2026-12-17/`: `xai_release_notes.html`, `xai_model_grok_4_7.html`, `xai_may15_retirement.html`) |
````

### B10 — `docs/PRE_REGISTRATION.md`

Anchor (once only, 161 characters, sha256 `ee78893114aa37f93cd81904f0905975169cd27789222360a32f3427e3f94d89`):

````text
| `gemini-4-argon` | Google | `[VERIFY — deposit-day audit]` | `[VERIFY — deposit-day audit]` | `[VERIFY — deposit-day audit]` | `[VERIFY — deposit-day audit]` |
````

Replaced by:

````text
| `gemini-4-argon` | Google | Deprecated (notice of 2026-12-01). New projects cannot call it | Requests from existing projects have been routed to `gemini-4-carbon` since 2026-12-15, the shutdown date in Google's table; the arm fails its identity gate (Identity event, below) | No: the change took effect before the window opens | https://ai.google.dev/gemini-api/docs/deprecations; https://ai.google.dev/gemini-api/docs/changelog (saved 2026-12-17 in `docs/ops/provider_pages_2026-12-17/`: `google_deprecations.html`, `google_changelog.html`) |
````

### B11 — `docs/PRE_REGISTRATION.md`

Anchor (once only, 165 characters, sha256 `e0f42a01435c5d198b95963d35c909e2ef28a9f5fa0125d8acf22ded9930c9d1`):

````text
| `gpt-5.4-2026-03-05` | OpenAI | `[VERIFY — deposit-day audit]` | `[VERIFY — deposit-day audit]` | `[VERIFY — deposit-day audit]` | `[VERIFY — deposit-day audit]` |
````

Replaced by:

````text
| `gpt-5.4-2026-03-05` | OpenAI | Available; listed as a dated snapshot of GPT-5.4; no deprecation notice that covers this project's use. A notice of 2026-11-18 ends GPT-5.4 with EU data residency and `service_tier` fast or priority on 2027-01-11; the adapter sends no `service_tier` and calls the default endpoint | No date published. OpenAI gives at least 6 months' notice before retiring a generally available model, unless safety or compliance concerns require a faster timeline | No date published; a notice given from now on could take effect inside the window | https://developers.openai.com/api/docs/deprecations; https://developers.openai.com/api/docs/models/gpt-5.4 (saved 2026-12-17 in `docs/ops/provider_pages_2026-12-17/`: `openai_deprecations.html`, `openai_model_gpt_5_4.html`) |
````

### B12 — `docs/PRE_REGISTRATION.md`

Anchor (once only, 168 characters, sha256 `56e7215f70ddd4758155716b55e0761b28ae8668e24dcf5424333266b5ffeb70`):

````text
| `grok-4.20-0309-reasoning` | xAI | `[VERIFY — deposit-day audit]` | `[VERIFY — deposit-day audit]` | `[VERIFY — deposit-day audit]` | `[VERIFY — deposit-day audit]` |
````

Replaced by:

````text
| `grok-4.20-0309-reasoning` | xAI | Available, with its own model page and listed price; no deprecation notice | No date published, and no minimum notice period stated on the saved xAI pages. xAI has kept retired identifiers answering by redirecting them to another model (2026-05-15) | No date published; a notice given from now on could take effect inside the window | https://docs.x.ai/developers/release-notes; https://docs.x.ai/developers/models/grok-4.20-0309-reasoning (saved 2026-12-17 in `docs/ops/provider_pages_2026-12-17/`: `xai_release_notes.html`, `xai_model_grok_4_20.html`, `xai_pricing.html`) |
````

### B13 — `docs/PRE_REGISTRATION.md`

Anchor (once only, 245 characters, sha256 `55173e7b6053c12c6ed8b654147a8d921f378057f4b11fd1a51848916b172106`):

````text
| `gemini-3.1-pro-preview` | Google | Active — preview (pre-GA) build | Structural preview-supersession risk; a successor generation has been generally available since 2026-10-13; no dated retirement floor published | Yes — undated, structural |
````

Replaced by:

````text
| `gemini-3.1-pro-preview` | Google | Active — preview (pre-GA) build; "No shutdown date announced" (re-read 2026-12-17) | Structural preview-supersession risk; a successor generation has been generally available since 2026-10-13; no dated retirement floor published. Google states that preview models "will be deprecated with at least 2 weeks notice" | Yes — undated, structural |
````

### B14 — `docs/PRE_REGISTRATION.md`

Anchor (once only, 83 characters, sha256 `37e9fb80299b9034f96547af4b1cb014d1f68e14ff641c590e5d66771f516141`):

````text
The OpenAI, xAI and Google rows of both tables are filled by the deposit-day audit.
````

Replaced by:

````text
The OpenAI, xAI and Google rows of both tables were filled from the monitor's entry of 2026-12-17; the other rows were re-read on that date and are unchanged. "Available" is this record's word: neither OpenAI nor xAI prints a status for these models.
````

### B15 — `docs/PRE_REGISTRATION.md`

Anchor (once only, 146 characters, sha256 `d2d6db5fa1ae847a601f41df5abcdf4d77a9446e055a08f0d3573708dcacdb11`):

````text
Research found no retirement date for Argon on the pages it read on 2026-11-21; the deposit-day audit records what Google's lifecycle pages state.
````

Replaced by:

````text
Research found no retirement date for Argon on the pages it read on 2026-11-21. Google deprecated it on 2026-12-01 and routed it to Carbon from 2026-12-15 (Identity event, below).
````

### B16 — `docs/PRE_REGISTRATION.md`

Anchor (once only, 42 characters, sha256 `cd95e710d7e7bfa0d14cfbdb683671549c0d6d3522cbbba6dfa6fe2b0758ac6d`):

````text
**Gemini snapshot-identifier limitation.**
````

Replaced by:

````text
**Trading-day calendar fallback (Phase A).** From the first commit (2026-04-08, `c2d08fcd2`) until a fix merged on 2026-12-01 at 17:35 ET (`6cfa0fb7a`, merge `eba4ed2fc`), the pipeline's market check fell back to a weekday test if the calendar package could not be imported: every Monday to Friday counted as a full session, holidays and early closes included, and nothing was logged. No record shows whether the fallback was ever used, because no field recorded which test had answered; on an ordinary session both give the same answer. No row shows an effect of it. The exchange was closed on five weekdays in that period (2026-05-25, 06-19, 07-03, 09-07 and 11-26), and no arm has a record on any of them. On the one early close, 2026-11-27, the last record is at 12:34 ET, before the 13:00 ET close. The first session under the fix was 2026-12-02. Since then an unreadable calendar skips the tick for every arm, with no model call and no order, and writes a `TICK_SKIPPED` record with the reason `calendar_unavailable`; none had been written through the 15:30 ET tick of 2026-12-17.

**Gemini's `thoughts_tokens` series (Phase A).** The field of the pilot Gemini arm (`gemini-3.1-pro-preview`) changes meaning twice. It is absent from the 964 records before 2026-07-28 13:34Z, and null on all 52 records from then to 2026-07-31, 48 of them successful calls, because the client library then in use reported the count as 0 or not at all. The first value is at 2026-08-03 13:41Z, after the move to `google-genai`. From then to 2026-11-30 the adapter stored the count only when it was above zero, so a reported 0 would have been stored as null. A change that landed on 2026-11-30 (`3e6eb6c79`, merge `a68a78142`) stores the count as reported, with 0 kept as 0 and null meaning that the provider sent none; it governs from the first tick of 2026-12-01. No record was affected by the second change: of the 1,065 records from 2026-08-03 to 2026-11-30, 1,051 carry a count above zero and 14 are null (12 failed calls that returned no usage, and 2 administrative rows of 2026-10-23 that made no call), and all 166 records from 2026-12-01 through the 15:30 ET tick of 2026-12-17 carry a count above zero. For `gemini-4-argon`, the November calibration tables stored an absent count as 0 on 242 calls; its production records, from 2026-12-01, store it as null. The screening call's count is recorded from 2026-12-01, for every arm.

**Phase A configuration, as run.** The registered fallbacks' table (RQ6) gives the configuration a fallback runs in Phase B. In Phase A the same models ran as follows; the other columns are as verified on 2026-11-19 (`docs/registrations/api_configuration_verification.md`), and client timeouts and retries are as stated above:

| Model | Provider | Pinned identifier (class) | Client library and API version, as run | Thinking/reasoning mode | reasoning_effort (provider-standard) | Temperature behavior | Temperature value used |
|---|---|---|---|---|---|---|---|
| Claude Sonnet 4.6 | Anthropic | `claude-sonnet-4-6` (C) | `anthropic`, unpinned until the lock of 2026-10-24; API version 2023-06-01 through the 11:30 ET tick of 2026-10-21, `2026-10-21` from the 12:00 ET tick | Off: no `thinking` parameter is sent. Not read from a counter; Anthropic reports no reasoning-token count | None sent (provider default) | Honoured when sent under API version 2023-06-01 (O-2, 2026-11-14); none is sent in production | None sent |
| Claude Opus 4.6 | Anthropic | `claude-opus-4-6` (C) | `anthropic`, unpinned until the lock of 2026-10-24; API version 2023-06-01 through the 11:30 ET tick of 2026-10-21, `2026-10-21` from the 12:00 ET tick | Off: no `thinking` parameter is sent. Not read from a counter; Anthropic reports no reasoning-token count | None sent (provider default) | Honoured when sent under API version 2023-06-01 (O-2, 2026-11-14); none is sent in production | None sent |
| GPT-5.4 | OpenAI | `gpt-5.4-2026-03-05` (D) | `openai`, unpinned until the lock of 2026-10-24; no dated API version | Off: zero reasoning tokens on 165 of 165 successful November records through 2026-11-18 | None sent (provider default) | Honoured when sent (O-2, 2026-11-14); none is sent in production | None sent |
| Gemini 3.1 Pro | Google | `gemini-3.1-pro-preview` (P) | `google-generativeai` to 2026-08-02, then `google-genai`, unpinned until the lock of 2026-10-24; the SDK's default API version | On: thinking tokens on 164 of 164 successful November records through 2026-11-18 | None sent: no `thinking_config` (provider default) | Honoured when sent (O-2, 2026-11-14); none is sent in production | None sent |
| Grok 4.20 Reasoning | xAI | `grok-4.20-0309-reasoning` (D) | `requests`, no provider SDK; no dated API version | On: reasoning tokens on 164 of 164 successful November records through 2026-11-18 | Not established from primary sources; none sent; reasoning on at an undocumented provider-default level | Silently ignored when sent (O-2, 2026-11-14); none is sent in production | None sent |
| DeepSeek v4-pro | DeepSeek | `deepseek-v4-pro` (C) | `requests`, no provider SDK; no dated API version | Enabled | `high` | Silently ignored (inoperative in thinking mode) | n/a (inoperative) |

**Gemini snapshot-identifier limitation.**
````

### §3.12, inserted after the last row of §3.11

The section heading, its preamble paragraph and the table header are as in the script. The 48 rows are listed in `freeze_splice_part2b_incorporated_rulings.json`, in the order inserted: the path, the title (the file's first heading) and the sha256.

### The amendment-log row and the Tier 2 note

As in the script, verbatim.
