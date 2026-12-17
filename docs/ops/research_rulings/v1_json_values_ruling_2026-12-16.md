# `v1.json` at the Freeze — Values, Methods and the Six Part B Points

- **Status:** Research's ruling of 2026-12-16 on H-RES-96, against Operations' `v1json_field_list_2026-12-16.md` (198 fields, built at `main` `61c8c66f8` against `v1.json` `925a27411a1e…` and PRE `7a262ace…`). It fixes the value or the method for every field Operations flagged. The patch is made after the freeze splice lands, and Research checks the patched file field by field on Thursday, as ruled in `selection_bias_and_v1_json_bases_2026-12-14.md`. Zero markers.

## 1. The method for Part A: verbatim from the final prose

`v1.json` was never generated from the prose. Its Part A fields lag the prose because hand patches stopped at 2026-11-17. Research does not hand-write a second wording that could drift again. **Every Part A text field takes the text of its governing section in the final `docs/PRE_REGISTRATION.md`, after the freeze splice, verbatim.** Markdown emphasis and links are stripped; the wording is unchanged. Fields that are dates or numbers take the prose's literal.

**The values that do not depend on the splice are fixed now:**

| Field | Value |
|---|---|
| `planned_osf_deposit` | before the live phase begins on 2027-01-04 |
| `phases.paper.window` | 2026-04-09 to 2026-12-31 |
| `phases.live.window` | 2027-01-04 to 2028-01-03 |
| `experiment.benchmark` | SPY buy-and-hold — total return for Phase B, with distributions reinvested at the pay-date close; price-only for Phase A |
| `research_questions[4].phase_a_pilot_window.scope` | Phase A pilot/exploratory only; does not affect the Phase B confirmatory window (2027-01-04 to 2028-01-03). |
| `research_questions[4].data_window_required` | Phase A pilot: uniform window from 2026-04-23 (exploratory). Confirmatory: the full Phase B live window, 2027-01-04 to 2028-01-03. |

**The values taken verbatim from the final prose:**
- `research_questions[0].operationalization`, which carries the carried-holdings domain and its companion;
- `research_questions[4].headline_test.dependent_variable_definition`, which carries the splice's pre-trade sentence (`h_res_93_rulings_2026-12-15.md` §2);
- `research_questions[5].per_model_api_configuration.note`, from the pin-class paragraph;
- `methodological_commitments.locked_definitions.decision_unit`;
- `methodological_commitments.locked_definitions.identical_information_set`, which carries the chart-image asymmetry;
- `methodological_commitments.data_provenance.immutability`;
- `methodological_commitments.data_provenance.freeze`.

### 1.1 `experiment.models`: rebuilt to the prose's three groups

The list becomes eleven entries. Each entry has `key`, `display_name`, `provider`, `identifier`, `role` (one of "confirmatory arm", "registered fallback" or "exploratory"), and `fallback_for` on the fallbacks.

| key | display_name | provider | identifier | role | fallback_for |
|---|---|---|---|---|---|
| cb_sonnet | Claude Sonnet 5.5 | anthropic | claude-sonnet-5-5 | confirmatory arm | — |
| cb_opus | Claude Opus 5.5 | anthropic | claude-opus-5-5 | confirmatory arm | — |
| cb_astra | GPT-6 Astra | openai | gpt-6-astra | confirmatory arm | — |
| cb_grok | Grok 4.7 | xai | grok-4.7 | confirmatory arm | — |
| cb_argon | Gemini 4 Argon | google | gemini-4-argon | confirmatory arm | — |
| claude | Claude Sonnet 4.6 | anthropic | claude-sonnet-4-6 | registered fallback | cb_sonnet |
| claude_opus | Claude Opus 4.6 | anthropic | claude-opus-4-6 | registered fallback | cb_opus |
| gpt | GPT-5.4 | openai | gpt-5.4-2026-03-05 | registered fallback | cb_astra |
| grok | Grok 4.20 (Reasoning) | xai | grok-4.20-0309-reasoning | registered fallback | cb_grok |
| gemini | Gemini 3.1 Pro | google | gemini-3.1-pro-preview | registered fallback | cb_argon |
| deepseek | DeepSeek v4-pro | deepseek | deepseek-v4-pro | exploratory | — |

**`cb_argon` also carries `identity_event`,** copied verbatim from the final prose's Argon row. It covers the routing to `gemini-4-carbon` from 2026-12-15 and the failed identity gate. The entry does not record the gate outcome, which belongs to the Go/No-Go. The keys and identifiers are checked against `config/settings.json` at the patch's commit, and any difference comes to Research.

### 1.2 The RQ6 configuration table

1. **`columns`** takes the final prose table's header, including the client and API-version column the splice adds (`h_res_35_rulings_2026-12-04.md` §2).
2. **`rows`** takes the prose's eleven rows, cell for cell, verbatim.
3. **The pilot's as-run table,** which the splice moves to the pilot disclosures, gets its own field, `per_model_api_configuration_phase_a_as_run`, with the same columns as that table.

### 1.3 `amendments`: every row of the final amendment log

`amendments` carries every dated row of the final §5 log, verbatim, with each row's date, change and rationale. That is the 15 rows now and any the splice adds. It does not carry only the two it has today.

### 1.4 Prose with no field: three blocks added, the rest by reference

1. **`experiment.portfolio_rules`:** every registered risk and trading rule, with its value and its prose source, verbatim. It includes the 30% drawdown halt from the running peak and its administrative class, `DRAWDOWN_HALT`. The rule-to-code trace on the Go/No-Go list cites this block, so code, prose and the machine-readable copy are checked against one list.
2. **`experiment.news_coverage`:** the 60-request cutoff, the 19 names, BRK-B and its cause, and the neutral +0.00 presentation, from the final news text.
3. **`research_questions[5].parameters.eligible_pool`:** the prose's eligible-pool sentence, verbatim.
4. **The other §3.9 to §3.11 additions** are not mirrored. A field `disclosures_ref` names the sections. The deposit manifest carries the incorporated registrations' hashes.

## 2. Part B: the six disagreements

| Point | Ruling |
|---|---|
| (a) RQ5 status | `Testing`, as the prose states (RQ5 entry, "Testing (pilot data accumulating; confirmatory on the live window)"). |
| (b) the pilot window's scope | **The field is right.** See §3. |
| (c) RQ6 `metric_primary` | Add the restriction verbatim: decision set D = {(ticker, action)}, action ∈ {BUY, SELL}, over the K′ successful calls; J = 1 if both sets are empty. |
| (d) RQ4 alternative | "profitability", as in the prose's H₁. The word "quality" stays in the prediction field, where the prose uses it ("large-cap growth/quality"). |
| (e) `data_provenance.logs` | Remove `data/determinism/*.jsonl`. The prose does not name it and it does not exist. The field lists only the paths §3.8 names. |
| (f) the title | "Pre-Registration — Autonomous LLM Trading Lab", as in the prose. |

**The 31 paraphrases.** They stand where they restate the prose without adding to it. Research checks each against the final prose on Thursday. Two are settled now:
- **B69,** RQ4's decision rule: its last sentence exists in the prose under RQ4's data window. It is moved to `data_window_required`, where the prose has it.
- **B120,** the regime-stratification note: "daily-std × √252" is content the prose does not state. If Operations confirms that `src/analytics/regime_classifier.py` annualises volatility exactly that way, the freeze splice adds it to §3.1 as a definition. The field then matches. That is a pre-data clarification of the implemented definition. If the code differs, the code's method goes into §3.1, and the difference comes to Research.

## 3. The Phase A pilot window: the prose already says "all RQs"

**Operations compared the field with RQ5's own line, which applies the rule to RQ5.** The governing rule is §3.9's "Uniform pilot-window rule", which states that "All RQ Phase A pilot analyses use a uniform series start across all six models", from 2026-04-23. RQ5's line is that rule applied to RQ5, not a narrower rule.

**So `v1.json`'s "Applied to all RQ Phase A pilot analyses" agrees with the governing prose.** Any pilot analysis outside RQ5 that used the 2026-04-23 start was right to.

The verdict for B96 is changed from MISMATCH to "match (§3.9)". No text changes.

## 4. `sharpe_reporting.n_trials`: 7, defined by rule

The prose's "6 models + SPY = 7" counts the strategies whose Sharpe is reported and compared in the window: the five confirmatory books, DeepSeek's exploratory book and SPY. A fallback that replaces its target is not an extra trial, because it replaces one. Counting DeepSeek deflates more, which is the conservative direction.

1. **The splice restates §3.3 as a rule:**
   > the number of trials is the number of model books whose Sharpe is reported in the confirmatory window, plus SPY: the confirmatory books as recorded in the final cohort before the first confirmatory tick, plus the exploratory book.

   With five confirmatory books that is 7. If the cohort is reduced to four under `cohort_refresh_ruling.md` §3 item 7, it is 6.
2. **`n_trials` and `n_trials_note` take that rule's value and text verbatim.** The value is fixed by the final cohort's ledger record, not chosen.

## 5. H-RES-97: noted

1. **The Argon row's lifecycle line gains Google's new statement:** "New projects cannot call gemini-4-argon". It also records that existing projects still route to Carbon, and that the Argon pricing section was removed, with the page's date and hash from lifecycle entry 2.
2. **RQ5 under the pre-trade rule:** two pilot observations change, β moves from −0.0020677 to −0.0020666 through 2026-11-30, and p stays 0.069. No published figure changes. The July gap goes to Research with Operations' Thursday report.
