# Calibration Outcomes, Recomputed — and Silent Retries in Two SDKs

- **Status:** Research's record of each refreshed arm's calibration outcome, recomputed from the committed tables on 2026-11-26, before the open of 2026-12-07. It is folded into `docs/registrations/cohort_refresh_ruling.md` §5 and the configuration verification at the December freeze. §5 is a finding that needs action before 2026-12-07. Zero markers.
- **Basis:** `docs/ops/calibration_2026-11-25/` on `review/adapters-claude-5-5-2026-11-21` at `23a28224`, tool commit `37852027`. Research's recomputation script is independent of the tool's.
- **Rulings applied:** `calibration_outcomes_rulings_2026-11-26.md` (`5cabeac8…`), ratified in H-RES-18. It ruled that the ten pairs count before Research saw the tables.

## 1. The tables

| Table | sha256 |
|---|---|
| `cb_sonnet_calls.jsonl` | `168de3b290fffff06b4fa6e13c28fc218ec35e204d109f9fda57bccc4dc46e56` |
| `cb_opus_calls.jsonl` | `6ee3a2a0c7d7347938b97467b5c48a0595362c64c1d38ed62f0b524d0ba33036` |
| `cb_astra_calls.jsonl` | `2a10544a3a12d10ce2a4538c345faf4e89bf9dab32d47cca5abcdde3597d4def` |
| `cb_grok_calls.jsonl` | `f609fce1b7c467fd4315d3aaa852f7a7232323590f478080836aa2184880fead` |
| `cb_argon_calls.jsonl` | `0afe85f7da8ac065fb1d7305638298f84635b4e012412a2468c724f5e445e85d` |
| `summary.json` | `5fabe3b687909886c756d25d2dc8951092be746e62083a7dd44cba54eb5e367e` |

Each matches the prefix in H-RES-17.

## 2. Validity, for every arm

1. **429 valid calls:** 195 trading and 195 screening calls with the level omitted, and 39 trading calls with it sent. Every response named the configured model and ended normally. No call reached the 960-second bound or ended on its budget.
2. **Every one of the 39 ticks and all 13 tick positions are covered.** Each input appears once per leg and setting.
3. **The send subset is the one the rule fixes,** tick by tick, for every arm.
4. **The reasoning field is present on every valid call of every arm.** Every zero is a zero the provider reported, so §2.1 of the rulings file has nothing to bound.

## 3. Outcomes

| Arm | R | Allowance | Cap | Rung | Slowest valid call | Send/omit, 39 pairs, ratio [90% CI] | Level | Reasoned on (omitted calls) |
|---|--:|--:|--:|--:|--:|---|---|---|
| `claude-sonnet-5-5` | 537 | 4,096 (floor) | 20,480 | 1 | 69.3 s | 1.029 [0.970, 1.092], shown | `high`, sent | 95 of 390 |
| `claude-opus-5-5` | 649 | 4,096 (floor) | 20,480 | 1 | 74.6 s | 1.007 [0.951, 1.067], shown | `medium`, sent | 273 of 390 |
| `gpt-6-astra` | 232 | 4,096 (floor) | 20,480 | 1 | 133.5 s | 0.983 [0.965, 1.002], shown | `medium`, sent (Route A; the test agrees) | 313 of 390 |
| `grok-4.7` | 10,462 | none: reasoning outside the cap, subject to §4 | 16,384 | not applicable | 172.5 s | 0.931 [0.873, 0.994], shown | `high`, sent | 390 of 390 |
| `gemini-4-argon` | 858 | 4,096 (floor) | 20,480 (limit 32,768) | 1 | 160.6 s | 0.948 [0.870, 1.034], shown | `MEDIUM`, sent | 162 of 390 |

**The timeout is 300 seconds,** cohort-wide. The slowest valid call was 172.5 seconds; plus 40% and rounded up to 30 seconds that is 270, below the 300-second floor. The cap at D does not bind.

**The largest total output was well inside every cap:** Sonnet 2,708, Opus 2,312, Astra 1,292, Argon 2,224. Grok's largest was 11,614, of which at most 1,288 was visible.

**The hub's figures are confirmed,** with one correction of labelling. The counts of calls without reasoning are out of the 390 omitted calls, not 429: Sonnet 295, Opus 117, Argon 228. Astra had 77, which H-RES-17 did not mention. Two shares are lopsided: Argon reasoned on 2 of its 195 screening calls and on 160 of its 195 trading calls, and Astra reasoned on every screening call.

**For the configuration table and the paper.** Reasoning is enabled at each provider's default on all five arms. How often it is used ranges from 24% of calls (Sonnet) to every call (Grok). "Reasoning on" in RQ3's description means enabled.

**The alternative, reported after the decision and deciding nothing.** Without Opus's re-run pair: 38 pairs, 1.006 [0.948, 1.068]. Without Grok's nine: 30 pairs, 0.918 [0.850, 0.992]. Both are still shown.

**Pair timing.** Monday's pairs were run before the back-to-back rule and are kept as run (`calibration_increments_ruling_2026-11-23.md` §1.3); their gaps are 69 to 7,350 seconds. From Tuesday every pair ran back to back, at most 104 seconds apart, in the alternating order the rule fixes, except the ten re-run pairs. Each of the 195 pairs, 39 per arm, was completed within a single night's increment.

**Grok's level, for the record:** detectably below 1, inside the margins, so sent.

## 4. Grok's cap

The existing probe (`docs/ops/adapter_probes_2026-11-21/grok-4.7_round2.json`, `dc4169c0f`) shows it on one synthetic call. With `max_tokens: 64` the response ended `stop`, with 9,432 reasoning tokens and 18 completion tokens. **The cap of 16,384 is recorded conditionally** on Operations' added calls at `max_tokens` 1,024 on calibration inputs, each ending normally with reasoning above 1,024. If any of them ends on length, the cap becomes 40,960 (allowance 24,576) by the rule already issued. The cell cites both records.

## 5. Finding: two SDKs retry automatically, against the registered policy

**The registered policy** is that HTTP, network and authentication errors are not retried (`src/adapters/base.py`, the retry policy; `api_call_timeout.md` §3). Only a parse failure is retried, once.

**What the code does.** The Anthropic and OpenAI adapters build their clients without `max_retries`:

- `anthropic.Anthropic(api_key=…, timeout=…)` at `anthropic_adapter.py:146` on the branch (`:28` on main).
- `OpenAI(api_key=…, timeout=…)` at `openai_adapter.py:73` on the branch (`:28` on main).

In the pinned versions (`anthropic==2.3.0`, `openai==3.37.0`) the default in both is `DEFAULT_MAX_RETRIES = 2`. Research read the retry conditions in the Anthropic package only. The Anthropic client retries on a connection error, on 408, 409 and 429, and on any status of 500 or above (`anthropic/_base_client.py`, `_should_retry`). The xAI and DeepSeek adapters use `requests` with no retry. Gemini's client retries only when `retry_options` is set (`google/genai/_api_client.py`, `retry_args`), and the adapter does not set it.

**The calibration record corroborates it.** Each of the 22 failed Claude attempts took a near-constant 64.5 to 66.5 seconds before "Connection error." That is consistent with three SDK attempts and their back-off. Their re-runs took a median of 11 to 15 seconds.

**Why it matters.**

1. **It breaks the identical-constraints rule.** The Claude and GPT arms get up to two free retries on overload, rate-limit and server errors. Grok, Gemini and DeepSeek get none. Completeness, the gate statistic, is then not measured alike across arms.
2. **It breaks the deadline's guarantee by construction.** The SDK applies its timeout to each attempt, so a call with retries can run to about three times its per-attempt bound unless the pipeline cancels it at D.
3. **A retry after the server has received the request** can be a second billed model call. That is the risk the policy names.

**Required before 2026-12-07.**

1. `max_retries=0` is set explicitly on the Anthropic and OpenAI clients. The Gemini adapter states `retry_options=None` explicitly, or an equivalent that disables retries.
2. A test per adapter: an induced connection error and an induced 5xx each produce exactly one request and a failed call of the right class.
3. The configuration table records that no automatic retry is enabled on any arm.

The fix changes nothing a model is sent. It is a pipeline defect under `calibration_contingencies_ruling_2026-11-21.md` §4.5. It applies to the snapshots and DeepSeek with the other transport fixes, at the handover at the latest.

**The pilot.** The Claude 4.6 and GPT-5.4 arms ran with these SDK defaults for the whole of Phase A. Their failure counts are understated relative to the no-retry rule, by an amount the record cannot recover: the SDK does not log its retries. Every cross-arm comparison of failure or completeness in the pilot carries the asymmetry, and the data-integrity disclosures say so. The pilot latencies of those two arms may include retry time. The registered 300-second constant was derived from successful latencies, so it is at worst conservative.

**Calibration is unaffected in its outcomes.** A retried valid call's latency includes the retry, which can only raise the timeout derivation. R does not depend on it.

## 6. Connection failures in calibration

| Arm | Failed attempts | Error | Duration |
|---|--:|---|---|
| `grok-4.7` | 53 of 482 (11%) | `NewConnectionError`, "Max retries exceeded" | 42.1 s each |
| `claude-sonnet-5-5` | 10 of 439 | "Connection error." | about 64.6 s |
| `claude-opus-5-5` | 12 of 441 | "Connection error." | about 64.6 s |

Each was run again and succeeded, at normal latency. In production a connection failure is a failed decision, and 11% would weigh on Grok's completeness gate. The production record of `grok-4.20` on the trading runner shows one failure in November, a read timeout. **The shakedown reports each arm's connection-failure rate on the production runner,** and Operations states where calibration ran. A rate like calibration's on the production runner goes to the hub before 2026-12-07.
