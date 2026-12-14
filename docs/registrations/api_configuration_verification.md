# Per-Model API Configuration — Verification Record for the RQ6 Table

- **Artifact:** `docs/registrations/api_configuration_verification.md` — governing text for the four configuration columns of the Per-Model API Configuration table. Routes via the hub; nothing here pushes without sign-off. Zero markers.
- **Verified:** 2026-11-19 (Research), on the hub's dispatch. This is the verification the registered texts call a hard pre-deposit dependency of RQ6.
- **Rev. 2, 2026-11-19.** Replaces `e968c4fe…` (7,451 B). The first issue filled the temperature-behavior column as "not exercised". That contradicted the RQ6 entry of the pre-registration, which records what Operations' O-2 verification found when it did send a temperature, outside production. The column now carries O-2's result (§4), §5 is corrected, and §2 records that five arms receive a chart image with each trading call. The other three columns are unchanged.
- **Rev. 3, 2026-11-20.** Replaces `aec1cb55…` (9,219 B). One paragraph of §2 changes: the chart is not 30 bars, and the text block was described by its labels. The cells and every count are unchanged.
- **Rev. 4, 2026-11-21.** Replaces `c63fd3da…` (9,825 B). Two paragraphs change. The chart paragraph of §2 is put in the past tense for the session-only frame, after the hub's decision to restore daily history. The last paragraph of §4 records that O-2 is now committed and that Research has read it against the cells. The cells and every count are unchanged.
- **Basis:** adapter code and decision logs at origin `294857a`. Counts are over successful model-call records dated 2026-11-02 to 2026-11-18. Nothing here rests on provider documentation except where it says so.

## 1. Method — what the record can and cannot establish

Three kinds of statement appear below, and each cell says which it is. **What each adapter sends**, read from the code. **What came back**, counted from the logs. And **what a provider does with a temperature**, which production cannot show because it never sends one: that comes from Operations' O-2 verification of 2026-11-14 (44 calls through the production adapters, outside the decision cycle).

**Production sends no temperature to any model.** `src/pipeline.py:277` builds each adapter with `get_adapter(cfg["provider"], cfg["model"])`, and `get_adapter` (`src/adapters/__init__.py:25`) defaults `temperature` to `None`. Each adapter adds the parameter only when it is not `None`.

## 2. What each adapter sends

| Arm | Request built at | Reasoning or thinking parameter | Temperature | Other generation fields |
|---|---|---|---|---|
| Claude Sonnet 4.6, Claude Opus 4.6 | `src/adapters/anthropic_adapter.py:49–55` | None. No `thinking` field | None (`:47–48` adds it only when set) | `max_tokens` |
| GPT-5.4 | `src/adapters/openai_adapter.py:50–58` | None | None (`:48–49`) | `response_format` JSON object; `max_completion_tokens` |
| Gemini 3.1 Pro | `src/adapters/gemini_adapter.py:29–50` | None. No `thinking_config` | `None`, omitted from the request | `response_mime_type` JSON; `max_output_tokens` |
| Grok 4.20 Reasoning | `src/adapters/xai_adapter.py:43–53` | None | None (`:52–53`) | `response_format` JSON object; `max_tokens` |
| DeepSeek v4-pro | `src/adapters/deepseek_adapter.py:56–65` | `reasoning_effort: "high"` and `thinking: {"type": "enabled"}` | None | `response_format` JSON object; `max_tokens` |

Output budgets are governed by `output_budget_equalization_ruling.md` and Tier 1, T1.4, not by this record.

**The chart image.** The trading call to five arms also carries one image: a composite candlestick chart of the tickers in that model's prompt, drawn from the frame behind the text block: until the daily-history boundary the current session's 30-minute bars, one at the first tick and up to thirteen by the close, and daily bars from it (`src/pipeline.py:379–397`; `src/charts/chart_images.py:124`). DeepSeek v4-pro is configured `vision_capable: false` (`config/settings.json:77`) and receives none. The text block is computed from the same bars, so the image shows a bar-by-bar path that the text does not state. Until the boundary the column headings and the prompt's sentence about the chart named longer windows than the data covered (`market_data_window_ruling.md`). No decision row records whether an image was sent. Handling and disclosure: `rq6_harness_and_call_input_retention_ruling.md`.

**One further asymmetry this table shows.** Four providers are asked for a JSON object by a request field. Anthropic's request carries no such field; the two Claude arms return JSON because the prompt asks for it. This is API-specific formatting under the design's own rule, and it is stated here so that it is on the record.

## 3. What came back

| Arm | Successful records | With reasoning tokens | How the record carries it |
|---|--:|--:|---|
| Claude Sonnet 4.6 | 165 | not recorded | `thoughts_tokens` is null on every record: Anthropic reports no reasoning-token count |
| Claude Opus 4.6 | 165 | not recorded | the same |
| GPT-5.4 | 165 | 0 | `thoughts_tokens` is 0 on every record |
| Gemini 3.1 Pro | 164 | 164 | positive on every record |
| Grok 4.20 Reasoning | 164 | 164 | positive on every record |
| DeepSeek v4-pro | 146 | 146 | positive on every record |

**The two Claude arms are "off" on different evidence from the others.** A zero for GPT is a measurement. For Claude there is no counter, so the null says nothing. The state rests on two facts:

1. The request does not ask for extended thinking (§2).
2. Anthropic's API counts thinking tokens as output tokens (the one statement in this section taken from the provider's documentation and not from the record), so hidden thinking would show as output tokens with no visible text behind them. Dividing the length of the five parsed response fields by `output_tokens` gives a median of 3.7 characters per token for Sonnet (lowest record 3.1) and 3.7 for Opus (lowest 3.3). For DeepSeek, whose output count does include its reasoning, the same ratio is 0.56. The Claude output counts are accounted for by visible text.

The second is supporting evidence, not a direct observation. An earlier statement by Research that the Claude arms showed "no reasoning tokens on 165 of 165 records" was wrong in form: the field is null, not zero.

## 4. The cells

The same text goes into all three copies of the table (`docs/PRE_REGISTRATION.md`, `docs/METHODOLOGY.md`, `docs/RQ5-RQ6-specification.md`).

| Arm | Thinking/reasoning mode | reasoning_effort (provider-standard) | Temperature behavior | Temperature value used |
|---|---|---|---|---|
| Claude Sonnet 4.6 | Off: no `thinking` parameter is sent. Not read from a counter; Anthropic reports no reasoning-token count | None sent (provider default) | Honoured when sent (O-2, 2026-11-14); none is sent in production | None sent (provider default) |
| Claude Opus 4.6 | the same | the same | the same | the same |
| GPT-5.4 | Off: zero reasoning tokens on 165 of 165 successful November records through 2026-11-18 | None sent (provider default) | Honoured when sent (O-2, 2026-11-14); none is sent in production | None sent (provider default) |
| Gemini 3.1 Pro | On: thinking tokens on 164 of 164 successful November records through 2026-11-18 | None sent: no `thinking_config` (provider default) | Honoured when sent (O-2, 2026-11-14); none is sent in production | None sent (provider default) |
| Grok 4.20 Reasoning | On: reasoning tokens on 164 of 164 successful November records through 2026-11-18 | the existing cell, with its count brought to the same date (164 of 164 through 2026-11-18) | Silently ignored when sent (O-2, 2026-11-14); none is sent in production | None sent (provider default) |

DeepSeek's row is unchanged. Its temperature cell ("Silently ignored") is a statement of DeepSeek's documentation, carried from the 2026-05-21 adapter, and is the one configuration cell that rests on a provider's document.

**The temperature-behavior column rests on O-2, which is committed.** Operations committed the O-2 report at `docs/ops/o2_2026-11-14/` (commit `cd447fdc`, 2026-11-20), with its probe script and raw output. Research read it against the cells on 2026-11-21. Its verdicts: honoured for Claude Sonnet 4.6 and Claude Opus 4.6, each marked not strictly deterministic (the temperature-0 pair matched in one run of two); honoured for GPT-5.4 on one valid pair and for Gemini 3.1 Pro in both runs; ignored for Grok 4.20 Reasoning in both runs. DeepSeek was not sent a temperature. The cells say the same. The hub's condition of 2026-11-19, that O-2 be committed and support the cells, is met.

## 5. What is not established, stated

1. **The names and levels of the provider defaults.** The pipeline sends no effort parameter to five arms. That GPT-5.4's default produces no reasoning, and that Gemini's and Grok's produce some, is observed. What each provider calls that default is not recorded here.
2. **The temperature column from this project's own record.** Production has never sent a temperature, so the logs cannot confirm O-2's finding. It stands on O-2 alone.
3. **Whether a default can move under a fixed identifier.** A provider could change a default without changing the id. The reasoning-token counts above are the signal for the three arms that have a counter. For the two Claude arms the characters-per-token ratio of §3 is the only one.

## Provenance

- 2026-05-21: the DeepSeek adapter set `reasoning_effort` and thinking explicitly; its row was verified then.
- 2026-11-14: Operations' O-2 established the GPT reasoning-token count and that xAI documents no default for this Grok id; Research ruled rule parity.
- 2026-11-19: the hub scheduled the remaining cells as a gate blocker. Research read the five adapters and counted the November record, and found that the Claude arms' state had been reported from a field that is always null.
- 2026-11-19 (rev. 2): Research found its "not exercised" cells contradicted the RQ6 entry's statement of O-2's temperature result, and corrected them. It also found, reading the call path for the prompt-retention ruling, that five arms receive a chart image and one does not.
- 2026-11-20 (rev. 3): the chart paragraph corrected to the one-session window, after Operations' render and the hub's trace.
- 2026-11-21 (rev. 4): O-2 found committed and read against the cells; the chart paragraph put in the past tense for the session-only frame.
