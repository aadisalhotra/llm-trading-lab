# Configuration verification record, 2026-12-17 (H-OPS-148 item 1)

- **As of:** the 15:30 ET tick of 2026-12-17 (cycle `20261217T203245Z`, commit `6e1686cb8bd818d2654cc35c2e3b48c144b6fb0a`), the last decision tick of the session. The end-of-day pass makes no model call, so no figure here changes after it.
- **Window:** from 2026-12-07 09:30 ET, for all eleven rows. For the five confirmatory arms it is their first validated session. For the snapshots and DeepSeek it is the first session after the handover of 2026-12-06. The shakedown of 2026-12-01 to 12-04 is not included.
- **Denominator:** 9 sessions of 13 ticks, 117 records per arm. No tick was missed. Each record has a screening call and a decision call, 234 in all.
- **Source:** `data/trades/<arm>_2026-12.jsonl`. Built by `build_record.py` in this folder; nothing was typed by hand from the logs.

## 1. The record, one row per arm

| Model | Identifier | Records (sessions) | (1) Completeness, gate 0.80 | (2) Calls whose response named the identifier | (3) Reasoning tokens | (4) Budget stops | Client library and API version on the lock |
|---|---|--:|---|---|---|--:|---|
| Claude Sonnet 5.5 | `claude-sonnet-5-5` | 117 (9) | 117 of 117 = 1.000 PASS | 234 of 234 | Decision: above zero on 46 of 117 (162 to 519), reported as 0 on 71. Screening: above zero on 0 of 117, reported as 0 on 117 | 0 of 234 | `anthropic` 2.3.0; API version `2026-10-21` (the SDK's default `anthropic-version` header); Messages API |
| Claude Opus 5.5 | `claude-opus-5-5` | 117 (9) | 117 of 117 = 1.000 PASS | 234 of 234 | Decision: above zero on 100 of 117 (120 to 602), reported as 0 on 17. Screening: above zero on 62 of 117 (118 to 504), reported as 0 on 55 | 0 of 234 | `anthropic` 2.3.0; API version `2026-10-21` (the SDK's default `anthropic-version` header); Messages API |
| GPT-6 Astra | `gpt-6-astra` | 117 (9) | 117 of 117 = 1.000 PASS | 234 of 234 | Decision: above zero on 102 of 117 (35 to 234), reported as 0 on 15. Screening: above zero on 116 of 117 (67 to 223), reported as 0 on 1 | 0 of 234 | `openai` 3.37.0; no dated API version is sent; Chat Completions, path `/v1` |
| Grok 4.7 | `grok-4.7` | 117 (9) | 117 of 117 = 1.000 PASS | 234 of 234 | Decision: above zero on 117 of 117 (1,336 to 10,142). Screening: above zero on 117 of 117 (583 to 4,940) | 0 of 234 | `requests` 2.34.2, no provider SDK; no dated API version is sent; `https://api.x.ai/v1/chat/completions` |
| Gemini 4 Argon | `gemini-4-argon` | 117 (9) | 86 of 117 = 0.735 BELOW 0.80 | 174 of 204 — FAILED | Decision: above zero on 54 of 87 (43 to 2,019), field absent on 33. Screening: above zero on 30 of 117 (272 to 1,678), field absent on 87 | 0 of 204 | `google-genai` 2.33.0; API version `v1beta` (the SDK's default); `generateContent` |
| Claude Sonnet 4.6 | `claude-sonnet-4-6` | 117 (9) | 117 of 117 = 1.000 PASS | 234 of 234 | Decision: no count reported on 117 of 117. Screening: no count reported on 117 of 117 | 0 of 234 | `anthropic` 2.3.0; API version `2026-10-21` (the SDK's default `anthropic-version` header); Messages API |
| Claude Opus 4.6 | `claude-opus-4-6` | 117 (9) | 117 of 117 = 1.000 PASS | 234 of 234 | Decision: no count reported on 117 of 117. Screening: no count reported on 117 of 117 | 0 of 234 | `anthropic` 2.3.0; API version `2026-10-21` (the SDK's default `anthropic-version` header); Messages API |
| GPT-5.4 | `gpt-5.4-2026-03-05` | 117 (9) | 117 of 117 = 1.000 PASS | 234 of 234 | Decision: above zero on 0 of 117, reported as 0 on 117. Screening: above zero on 0 of 117, reported as 0 on 117 | 0 of 234 | `openai` 3.37.0; no dated API version is sent; Chat Completions, path `/v1` |
| Gemini 3.1 Pro | `gemini-3.1-pro-preview` | 117 (9) | 117 of 117 = 1.000 PASS | 234 of 234 | Decision: above zero on 117 of 117 (916 to 5,241). Screening: above zero on 117 of 117 (907 to 3,992) | 0 of 234 | `google-genai` 2.33.0; API version `v1beta` (the SDK's default); `generateContent` |
| Grok 4.20 Reasoning | `grok-4.20-0309-reasoning` | 117 (9) | 117 of 117 = 1.000 PASS | 234 of 234 | Decision: above zero on 117 of 117 (1,809 to 7,902). Screening: above zero on 117 of 117 (1,249 to 4,289) | 0 of 234 | `requests` 2.34.2, no provider SDK; no dated API version is sent; `https://api.x.ai/v1/chat/completions` |
| DeepSeek v4-pro | `deepseek-v4-pro` | 117 (9) | 117 of 117 = 1.000 PASS | 234 of 234 | Decision: above zero on 117 of 117 (836 to 7,396). Screening: above zero on 117 of 117 (593 to 6,188) | 0 of 234 | `requests` 2.34.2, no provider SDK; no dated API version is sent; `https://api.deepseek.com/v1/chat/completions` |

**How each column is counted**

1. Completeness is the registered definition: `api_success` over records.
2. Both calls of each record are counted, on the name the provider returned and never on the configured identifier. Calls that returned no name are left out: one, Argon's 503 below.
3. Counts are as the provider reported them. "Reported as 0" and "field absent" are different and are kept apart. Anthropic reports no count for the two 4.6 models.
4. A budget stop is a finish reason of `max_tokens`, `length` or `MAX_TOKENS`. Every call that returned a response ended on `end_turn`, `stop` or `STOP`.

## 2. Cell text, one entry per arm

- **Claude Sonnet 5.5.** Verified on 117 production records, 9 sessions, 2026-12-07 through the 15:30 ET tick of 2026-12-17. (1) Completeness 1.000 (117 of 117). (2) The response named `claude-sonnet-5-5` on 234 of 234 calls. (3) Reasoning tokens: decision calls, above zero on 46 of 117 (162 to 519), reported as 0 on 71; screening calls, above zero on 0 of 117, reported as 0 on 117. (4) Budget stops: 0 of 234 calls.
- **Claude Opus 5.5.** Verified on 117 production records, 9 sessions, 2026-12-07 through the 15:30 ET tick of 2026-12-17. (1) Completeness 1.000 (117 of 117). (2) The response named `claude-opus-5-5` on 234 of 234 calls. (3) Reasoning tokens: decision calls, above zero on 100 of 117 (120 to 602), reported as 0 on 17; screening calls, above zero on 62 of 117 (118 to 504), reported as 0 on 55. (4) Budget stops: 0 of 234 calls.
- **GPT-6 Astra.** Verified on 117 production records, 9 sessions, 2026-12-07 through the 15:30 ET tick of 2026-12-17. (1) Completeness 1.000 (117 of 117). (2) The response named `gpt-6-astra` on 234 of 234 calls. (3) Reasoning tokens: decision calls, above zero on 102 of 117 (35 to 234), reported as 0 on 15; screening calls, above zero on 116 of 117 (67 to 223), reported as 0 on 1. (4) Budget stops: 0 of 234 calls.
- **Grok 4.7.** Verified on 117 production records, 9 sessions, 2026-12-07 through the 15:30 ET tick of 2026-12-17. (1) Completeness 1.000 (117 of 117). (2) The response named `grok-4.7` on 234 of 234 calls. (3) Reasoning tokens: decision calls, above zero on 117 of 117 (1,336 to 10,142); screening calls, above zero on 117 of 117 (583 to 4,940). (4) Budget stops: 0 of 234 calls.
- **Gemini 4 Argon.** Items 1 and 2 are not met. 117 production records, 9 sessions, 2026-12-07 through the 15:30 ET tick of 2026-12-17. (1) Completeness 0.735 (86 of 117), below 0.80; 0.989 (86 of 87) through the 13:30 ET tick of 2026-12-15, and 0 of 30 from the 14:00 ET tick. (2) Failed from 14:00 ET on 2026-12-15, when the provider routed the identifier to `gemini-4-carbon`: the response named `gemini-4-argon` on 173 of 173 calls before that tick, and on 174 of 204 over the whole window. Every record from that tick is an `IDENTITY_MISMATCH`, and the arm abstained. (3) Reasoning tokens before the event: decision calls, above zero on 53 of 86 (43 to 568), field absent on 33; screening calls, above zero on 1 of 87 (272), field absent on 86. Where the field is absent, total minus prompt minus answer tokens is 0 on 119 of 119 calls. (4) Budget stops: 0 of 204 calls.
- **Claude Sonnet 4.6.** Verified on 117 production records, 9 sessions, 2026-12-07 through the 15:30 ET tick of 2026-12-17. (1) Completeness 1.000 (117 of 117). (2) The response named `claude-sonnet-4-6` on 234 of 234 calls. (3) Reasoning tokens: decision calls, no count reported on 117 of 117; screening calls, no count reported on 117 of 117. (4) Budget stops: 0 of 234 calls.
- **Claude Opus 4.6.** Verified on 117 production records, 9 sessions, 2026-12-07 through the 15:30 ET tick of 2026-12-17. (1) Completeness 1.000 (117 of 117). (2) The response named `claude-opus-4-6` on 234 of 234 calls. (3) Reasoning tokens: decision calls, no count reported on 117 of 117; screening calls, no count reported on 117 of 117. (4) Budget stops: 0 of 234 calls.
- **GPT-5.4.** Verified on 117 production records, 9 sessions, 2026-12-07 through the 15:30 ET tick of 2026-12-17. (1) Completeness 1.000 (117 of 117). (2) The response named `gpt-5.4-2026-03-05` on 234 of 234 calls. (3) Reasoning tokens: decision calls, above zero on 0 of 117, reported as 0 on 117; screening calls, above zero on 0 of 117, reported as 0 on 117. (4) Budget stops: 0 of 234 calls.
- **Gemini 3.1 Pro.** Verified on 117 production records, 9 sessions, 2026-12-07 through the 15:30 ET tick of 2026-12-17. (1) Completeness 1.000 (117 of 117). (2) The response named `gemini-3.1-pro-preview` on 234 of 234 calls. (3) Reasoning tokens: decision calls, above zero on 117 of 117 (916 to 5,241); screening calls, above zero on 117 of 117 (907 to 3,992). (4) Budget stops: 0 of 234 calls.
- **Grok 4.20 Reasoning.** Verified on 117 production records, 9 sessions, 2026-12-07 through the 15:30 ET tick of 2026-12-17. (1) Completeness 1.000 (117 of 117). (2) The response named `grok-4.20-0309-reasoning` on 234 of 234 calls. (3) Reasoning tokens: decision calls, above zero on 117 of 117 (1,809 to 7,902); screening calls, above zero on 117 of 117 (1,249 to 4,289). (4) Budget stops: 0 of 234 calls.
- **DeepSeek v4-pro.** Verified on 117 production records, 9 sessions, 2026-12-07 through the 15:30 ET tick of 2026-12-17. (1) Completeness 1.000 (117 of 117). (2) The response named `deepseek-v4-pro` on 234 of 234 calls. (3) Reasoning tokens: decision calls, above zero on 117 of 117 (836 to 7,396); screening calls, above zero on 117 of 117 (593 to 6,188). (4) Budget stops: 0 of 234 calls.

## 3. What Research should check before pasting

1. **Argon fails completeness as well as identity** over the whole window: 86 of 117. Of its 31 failed records, 30 are the identity mismatches from 2026-12-15 14:00 ET, and one is a provider error (`503 UNAVAILABLE`, cycle `20261207T143312Z`).
2. **Reasoning is on, but several calls report 0 reasoning tokens.** `cohort_refresh_ruling.md` §7 item 3 asks that reasoning tokens be "present on those records, where the provider reports a count". A count is present on every record of Sonnet 5.5, Opus 5.5 and Astra, but it is 0 on many of them, and on every Sonnet 5.5 screening call. Whether a reported 0 meets item 3 is Research's reading to make.
3. **Numbering.** H-OPS-148 numbers the items completeness, identity, reasoning, budget. §7 of `cohort_refresh_ruling.md` has the request fields as its item 1. They are in section 4 below, so both lists are covered.

## 4. Request fields, read from the adapters

Read at `6e1686cb8`. `src/adapters/` last changed on 2026-12-05 (`ecdc67ed7`), before the window opened, and `requirements.txt` did not change in the window, so one configuration governs every record above.

| Model | Reasoning field sent | Output cap sent | Sampling parameter sent |
|---|---|---|---|
| Claude Sonnet 5.5 | `thinking: adaptive`, `output_config.effort: high` | 20,480 tokens (thinking and answer) | none |
| Claude Opus 5.5 | `thinking: adaptive`, `output_config.effort: medium` | 20,480 tokens (thinking and answer) | none |
| GPT-6 Astra | `reasoning_effort: medium` | 20,480 tokens (reasoning and answer) | none |
| Grok 4.7 | `reasoning_effort: high` | 16,384 tokens (the answer only) | none |
| Gemini 4 Argon | `thinking_level: MEDIUM` | 20,480 tokens (thinking and answer) | none |
| Claude Sonnet 4.6 | none | 16,384 tokens (the answer) | none |
| Claude Opus 4.6 | none | 16,384 tokens (the answer) | none |
| GPT-5.4 | none | 16,384 tokens (reasoning and answer) | none |
| Gemini 3.1 Pro | none | 16,384 tokens (thinking and answer) | none |
| Grok 4.20 Reasoning | none | 16,384 tokens | none |
| DeepSeek v4-pro | `reasoning_effort: high`, `thinking: enabled` | 16,384 tokens (reasoning and answer) | none |

All arms: 300-second timeout per call, cut to the time left before the tick deadline of 810 seconds; no client retries. Grok 4.20's adapter does not state whether its reasoning counts against the cap, so the table leaves that blank. The library versions are the pins in `requirements.txt`. The two API versions (`2026-10-21`, `v1beta`) are the defaults read from those installed package versions; the adapters set neither.
