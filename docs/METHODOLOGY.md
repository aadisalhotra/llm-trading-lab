# Methodology

## Research Question
Given identical information, identical constraints, and identical execution infrastructure, which frontier LLM makes the best investment decisions — and can any of them beat a passive benchmark or a non-AI control?

## Experimental Controls

**Identical inputs.** Every model receives the same market data, the same prompt content, the same portfolio constraints, and the same per-model portfolio state. The only differences across providers are API-format adjustments (message structure, system prompt handling).

**Identical rules.** Max 50 positions, max 20% per name, no options. $100k paper starting capital; $2,000 per book live. 50-trade daily cap. Universe is 79 assets across 12 sectors (75 large-cap U.S. equities plus 4 commodity ETFs: GLD, SLV, USO, CPER).

**Shorting and exposure limits.** Shorting was disabled through 2026-06-30 and enabled from 2026-07-01 — the v2 → v3 prompt boundary, applied to all six models at once (`regime_boundaries.shorting_activation` in `scripts/phase_a_integrity_ledger.json`). Under v3 the book is bounded at 100% long exposure, 20% gross short exposure, and a 120% gross ceiling (`config/settings.json` → `portfolio_rules.max_long_exposure_pct` 1.0, `max_gross_short_pct` 0.2, `max_gross_exposure_pct` 1.2). Long positions are never margin-financed (`allow_leverage: false`), but short proceeds add to gross exposure, so a book carrying shorts holds gross market exposure above its equity — up to 120%. That is bounded leverage, not the absence of leverage, and the earlier "no leverage" phrasing here overstated the constraint. The 20% short cap is enforced at fill, projected against decision-time equity, rather than maintained continuously between fills: a book filled just under the cap can cross it on an adverse mark with no order involved, which is a measurement artifact and not a breach.

**Identical execution.** All trades route through the same `executor.py`. Paper mode prices off real market quotes; live mode submits real orders to Alpaca.

## Acknowledged Variables (intentional, not bugs)

1. **Provider velocity.** If Anthropic ships an upgrade in August but OpenAI doesn't update until December, that asymmetry is a measured variable, not noise to control.
2. **Information set.** All six models receive the same market data and news payload (hash-logged per decision), and each its own portfolio state. Five of the six also receive, with each trading call, one chart image drawn from that call's market data. DeepSeek v4-pro is called through a text-only path and does not. From the boundary that the integrity ledger records as `daily_history_restoration`, that market data is, for each ticker, the 30 most recent completed daily bars and the current session's bar to date, and the text block's column headings (`1D%`, `5D%`, `30D%`, `30D_HI`, `30D_LO`) are computed over those windows, provided the validation gate of `docs/registrations/market_data_window_ruling.md` §6 is met; the pre-registration's amendment log records the outcome. From 2026-04-09 until that boundary it was the current session's intraday bars only: one bar at the first tick of the day and up to thirteen by the close, with no price history from before the open, under the same headings, so that the numbers were changes and extremes within the session. A tick on which the daily frame cannot be assembled is given the session-only frame for every model and is flagged. The image shows the frame's bars one by one, which the text does not state, so DeepSeek's information set is smaller in that respect; it is the exploratory arm, and the five confirmatory arms are treated identically. Whether an image was sent was not recorded per call before the output-budget boundary of November 2026 (`docs/registrations/rq6_harness_and_call_input_retention_ruling.md` §3). Grok 4.20's X Search is a separate, separately billed xAI tool that this pipeline does not enable; the adapter sends no search tools or parameters, and no X data has been ingested or analysed at any point. An earlier version of this document stated that Grok had live X/Twitter access baked into the model; that statement was a launch-era design assumption, never verified against the adapter or the API, and is corrected here.
3. **Reasoning style differences.** Each model's reasoning chain is captured in full and analyzed qualitatively in monthly reports.

## Phases

| Phase | Dates | Capital | Purpose |
|---|---|---|---|
| 1: Build | Pre-launch (completed) | $0 | Pipeline + dashboard |
| 2: Test | Pre-launch (completed) | $0 | Dry runs, validate guardrails |
| A: Paper (~9-month pilot) | Apr 9 – Dec 31, 2026 | $100k each | Validate viability (pilot); November = broker-paper venue validation; December = validation of the refreshed cohort |
| Paper Final Report | Late Dec 2026 | — | Go/no-go for live |
| B: Live (12-month confirmatory) | Jan 4, 2027 – Jan 3, 2028 | $2,000 per book, five books | Real capital |
| Capstone | Early 2028 | — | Final report |
| C: Scale | 2028+ | TBD | Optional |

## Model Evolution Policy

- **Core 5 are permanent.** Anthropic, OpenAI, Google, xAI, DeepSeek slots never close.
- **Model versions are pinned.** No automatic upgrade exists; the pipeline never changes a model identifier on its own. Any version change is a documented regime event with pre/post boundary capture and a ledger entry (the May 2026 DeepSeek repoint is the worked example); the Phase B cohort is pinned to the identifiers the registered refresh rule resolved at 2026-10-26 (T2.6; `docs/registrations/cohort_refresh_ruling.md`), with the Phase A snapshots as registered fallbacks, and is covered by the identity-monitoring registration.
- **Expansion cohort, never replacement.** New providers can join with their own portfolio but never displace a core 5 model. This preserves head-to-head continuity.

## Reasoning Configuration and Cross-Model Equivalence

For reasoning-capable models, the reasoning/thinking configuration is part of the pinned, documented model identity and is verified empirically. In the confirmatory cohort every arm reasons: none of the five identifiers can have reasoning disabled, and each runs at its provider's documented default level — effort `high` for Claude Sonnet 5.5 and Grok 4.7, `medium` for Claude Opus 5.5, `MEDIUM` for Gemini 4 Argon, and the provider default for GPT-6 Astra. The level is sent explicitly where the provider documents the default and that omitting it is equivalent; where no default is documented, nothing is sent. The levels are each provider's own and are not equal effort (`docs/registrations/cohort_refresh_ruling.md` §5). In the pilot cohort the deployed configuration was the provider default for five models — GPT-5.4, Gemini 3.1 Pro, Claude Sonnet 4.6, Claude Opus 4.6, and Grok 4.20 Reasoning were sent no reasoning-effort parameter — which left reasoning on for two and off for three. DeepSeek v4-pro is sent reasoning_effort=high in both phases; per DeepSeek's documentation, "high" is its default effort tier ("max" being an optional higher tier). Every model in both cohorts therefore runs at provider-standard reasoning effort.

There is no provider-independent unit of reasoning effort — each provider's effort/thinking settings are calibrated to its own scale, and one provider's default does not correspond to another's. The project therefore commits to a single explicit equivalence rule: **all reasoning-capable models in the cohort run at provider-standard (default) reasoning effort, not maximum.** The residual cross-provider non-equivalence this leaves is disclosed as a limitation. Any future move to maximum effort would be a separate, deliberate, cohort-wide change applied consistently to all reasoning models and logged. (This equivalence principle is one of the September methodology-lock items.)

## Pinned-Snapshot Guarantee — Scope and Caveat

The pinned snapshot fixes the model's **weights**: under a pinned snapshot identifier, the underlying parameters are not updated by the provider. For Anthropic's Claude 4.6-generation models the dateless generation ID is itself the canonical fixed snapshot and weights are never updated under an existing ID.

The pin does **not** guarantee that the surrounding serving infrastructure is fixed. Anthropic documents that the request router, safety classifiers, and sampling implementation can change under a fixed model ID and can occasionally produce minor behavioral drift. The pinned-snapshot methodology therefore controls model-weight identity, not the full serving stack. Residual longitudinal behavioral drift from serving-infrastructure changes is a known limitation affecting all RQs, plausibly present for all providers whether or not separately documented. RQ6 addresses the distinct question of run-to-run non-determinism.

## Per-Model API Configuration

The deployed configuration of each model is recorded in `PRE_REGISTRATION.md` (RQ6 API-configuration table), the canonical copy; this table reproduces it and is regenerated from it.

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

Key:

- Pin class — D = dated immutable snapshot id; C = the provider's canonical undated id, the most specific callable identifier (for the two Anthropic ids the provider documents that the undated id is itself a single fixed snapshot and not an alias, with no dated id beneath it — Anthropic, "Model IDs and versioning", retrieved 2026-11-18 — and for `deepseek-v4-pro` no dated snapshot id is confirmed beneath it); P = preview alias. The six Phase A identifiers are the ids sent and echoed on every November record (ledger `cohort_as_run_2026_10_26`). The five confirmatory identifiers are undated and each is class C.
- Configuration columns — for the pilot cohort and DeepSeek, recorded by the per-model API-configuration verification of 2026-11-19 (`docs/registrations/api_configuration_verification.md`): what each adapter sends, read from the code, and what the November record shows. Temperature behavior is one of: honored / silently ignored / constrained to a range / not exposed, as Operations' O-2 verification of 2026-11-14 found when a temperature was sent outside production. Production sends none, and RQ6 runs at the deployed configuration. The confirmatory rows state each provider's documentation as read on 2026-11-21; their evidence is the December 2026 verification, which replaces each marked cell before the freeze, and their temperature behavior may also be: rejected.

## API Non-Determinism (RQ6) — Deployed-Configuration Basis

RQ6 characterizes API non-determinism. Its original framing — repeated runs at temperature 0 — measures a sampling configuration the experiment never trades at. The deployed trading pipeline sends no temperature parameter to any of the six models: every model adapter omits it, so each model runs at its provider's default sampling configuration, and a provider default is not temperature 0. "Non-determinism at temperature 0" would therefore characterize an off-deployment configuration for the entire cohort.

Per-model temperature behavior is recorded as a disclosed fact in the Per-Model API Configuration table. For the pilot cohort it was verified empirically: four of the six models (GPT-5.4, Gemini 3.1 Pro, Claude Sonnet 4.6, Claude Opus 4.6) honor the temperature parameter, though determinism is not guaranteed even at temperature 0 (O-2: each Claude model's two temperature-0 answers differed in one of two runs); two (Grok 4.20 Reasoning, DeepSeek v4-pro) silently ignore it. For the confirmatory cohort it is established by the December 2026 verification. This per-model behavior is disclosed for completeness; it does not bear on the reframe, because the deployed pipeline sets no temperature parameter for any model — temperature 0 is off-deployment for the whole cohort regardless of which models would honor it.

RQ6 is therefore operationalized on the deployed configuration: each model's run-to-run non-determinism is characterized at the exact configuration it is traded at — provider-default sampling — recorded in the Per-Model API Configuration table. RQ6 is a characterization research question, not a null-hypothesis test, and is not a member of the Benjamini-Hochberg FDR family. Its full operationalization, metric, and inference are specified in the RQ6 entry of the pre-registration.

## Phase A Data Integrity

The Phase A shakedown period is designated **April 9 – April 22, 2026 inclusive**; the uniform Phase A pilot-analysis window opens with the first decision period of **April 23, 2026**. Basis, verified against the repository: the last shakedown-class stabilization commit is `cacd8058` (April 21, 2026 — the fix for the state-file routing defect that caused Claude Opus to write to Claude Sonnet's state file during ~April 9–22); April 22 – May 12 contains only intraday tick commits and no stabilization activity, and the commingling corruption clears from ~April 23 onward. All Phase A pilot analyses use this uniform post-shakedown start across all six models. The launch-window Sonnet/Opus commingling, the RQ5 reconstructed dependent variable, and the Gemini availability / per-RQ tick-position handling are detailed in `PRE_REGISTRATION.md` §3.9.

## Reporting

- **Daily**: dashboard auto-update
- **Weekly**: snapshot commit
- **Monthly**: full research report in `/reports`
- **Late Dec 2026**: Paper Trading Final Report (go/no-go for live)
- **Early 2028**: Capstone

## Compliance
Personal investment experiment. Not financial advice. All risk is the operator's own.
