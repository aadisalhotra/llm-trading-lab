# Grok's Cap and Argon's Unknown Reasoning Counts

- **Status:** Research's rulings of 2026-11-27 on H-RES-19. **Both follow the results:** Research had read the demonstration records and the calibration tables before writing them. They settle the two open conditions of `calibration_outcomes_record_2026-11-26.md` (`c2128549…`) and are folded into it and into the configuration verification at the December freeze. Zero markers.
- **Basis:** `docs/ops/grok_cap_demo_2026-11-26/` at `db69d1b7b`; `cb_argon_calls.jsonl` (`0afe85f7…`); the calibration tool at `37852027`; `3e6eb6c7`.

## 1. Grok's reasoning is outside its cap: shown

**The records.** On three trading inputs with `max_tokens` 1,024:

| Call | Reasoning | Visible | Total | Finish |
|---|--:|--:|--:|---|
| 1 | 2,309 | 501 | 2,810 | stop |
| 2 | 7,444 | 1,024 | 8,468 | length |
| 3 | 6,924 | 1,024 | 7,948 | length |

The third input's first attempt failed to connect and was run again. The earlier probe, with `max_tokens` 64, ended `stop` with 9,432 reasoning tokens.

**Ruled shown, on the question the criterion was meant to answer.** The question was whether reasoning counts against `max_tokens`. On every call the total output exceeded `max_tokens` several times over, which is impossible if reasoning shares the cap. The two calls that stopped on length are the clearest evidence: the visible answer stopped at exactly 1,024 while reasoning ran past 6,900. `max_tokens` binds the visible answer and nothing else.

**The criterion was Research's error.** "Every call ends normally" was a proxy that assumed answers shorter than 1,024 tokens. The calibration tables, which Research had already recomputed, show visible answers of up to 1,288. No re-run is specified: a higher `max_tokens` would test the same inference with less force.

**Outcome.** Grok's cap is 16,384, and that is its answer budget, as for every arm. Grok's reasoning is not limited by any cap. The decision deadline bounds it in time. The configuration cell cites both records.

## 2. Argon's 242 calls whose reasoning count cannot be recovered

**The hub's reading is confirmed as the conservative choice, with one correction to its logic.** It does not change the outcome.

1. **The bound in §2.1 of the rulings file does not hold for Argon.** The tool computes Argon's total as `candidates_token_count + thoughts_token_count`. Where the thoughts field was missing it was written as 0, so the recorded total is the visible count alone. It cannot bound reasoning that was never reported. The bound was written for a provider whose output count includes reasoning, as Anthropic's does.
2. **Taking it anyway changes nothing.** The largest recorded total among the 242 calls is 1,086. That makes R = 1,086, against 858 from the 187 calls that reported reasoning. Twice either rounds up below the floor. **Argon's allowance stays at 4,096 and its cap at 20,480.**
3. **What actually protects the arm:**
   - The 4,096 floor, nearly five times the largest reasoning count observed.
   - The recomputation at the close of 2026-12-04 over the shakedown's calls, logged by the fixed adapter, which can only raise the cap.
   - The ladder's guard, under which one budget stop in a validated session reopens the rung.
4. **To settle the question from now on,** the Gemini adapter records `usage_metadata.total_token_count` and the prompt count on every call. Reasoning is then recoverable from those two figures and the candidates count, whether or not the thoughts field is present. The 12-04 recomputation uses that figure where the field is absent.
5. **What the record states.** 187 calls reported reasoning. On 242 the count is unknown, 193 of them screening calls. The configuration table's "reasoned on" figure for Argon is given as at least 162 of 390 omitted calls.

## 3. The comparison figures

Opus 1.006 [0.948, 1.068] and Grok 0.918 [0.851, 0.992] agree with Research's recomputation to the third decimal, apart from rounding in Grok's lower bound (Research: 0.850). The reported zeros, Sonnet 325, Opus 125, Astra 94 and Grok 0, are counts over all 429 calls. They agree with Research's counts over the 390 omitted calls (295, 117, 77, 0) once the 39 sent calls are added.

## 4. Where calibration ran

The demonstration's connection failure reads "WinError 10051: A socket operation was attempted to an unreachable network". Calibration ran on a Windows machine, the PI's computer. Calibration's connection-failure rates, Grok's 11% among them, are evidence about that machine's network and not about the production runner. The shakedown measures the runner.
