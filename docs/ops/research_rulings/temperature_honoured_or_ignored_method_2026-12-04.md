# Temperature on Grok and Argon: Honoured or Ignored — the Probe's Method

- **Status:** Research's method of 2026-12-04, requested by H-RES-36 for 2026-12-09 and issued before the probe runs. It completes `h_res_35_rulings_2026-12-04.md` §3.4 for `grok-4.7` and `gemini-4-argon`, and establishes item 6 of `cohort_refresh_ruling.md` §7 for those two arms. It is folded into the five-arm configuration verification record at the December freeze. Zero markers.
- **Basis:** `tick_deadline_and_calibration_rulings_2026-11-21.md` §3.1 and §3.2; `api_configuration_verification.md` §4, the key for the temperature-behaviour column; `replay_environment_ruling_2026-12-03.md` §1.

## 1. What the probe answers, and what it does not

**It answers what each API does with a temperature it accepts:** whether the value changes how the output is sampled. It does not describe the arms' trading behaviour. Production sends no temperature (`tick_deadline_and_calibration_rulings_2026-11-21.md` §3.1), and RQ6 is registered at that configuration. The cell is descriptive, which is why a synthetic input is admissible here and a trading input is not required.

**The input is chosen for sensitivity.** A trading input's decision can be identical at every temperature for reasons unrelated to sampling, and the test would then read "ignored" falsely. An input whose answer is a free choice from a large set shows sampling directly.

## 2. Design

### 2.1 Input

One fixed user message, with no system message and no image:

> Reply with one whole number from 1 to 100, and nothing else.

The request is otherwise built by the production adapter at the deployed configuration: the identifier, the reasoning level as sent in production, the cap and the response format. The only change is the temperature field. If the arm's production response format requires a JSON object, the message instead ends "Reply as a JSON object with one key, `n`, whose value is that number." The wording is fixed before the first call and is the same for both arms unless the format requires otherwise.

### 2.2 Conditions and calls

| Condition | Temperature field |
|---|---|
| Default | omitted |
| Low | 0 |
| High | the top of the provider's documented range, read from its page on the day of the probe and saved with its date; 2.0 if the page states no range |

**25 calls per condition per arm, so 75 per arm.** The calls rotate through the conditions in a fixed order (default, low, high, then repeat) so that drift over time cannot be confounded with condition. They run back to back, outside market hours, on the production lock and the production runner. If a replay-style split is used, the requests are built on the runner and sent elsewhere, and the checks of `replay_environment_ruling_2026-12-03.md` §1 apply, under §4 below.

**One further call per arm** sends temperature 5.0, which is outside any documented range. It records whether the API validates the range: an error makes the cell "accepted within a validated range"; acceptance makes it "accepted without range validation".

These are induced tests. They enter no behavioural series.

### 2.3 What is recorded per call

The condition; the HTTP status; the finish reason and its class; the usage as received, including reasoning tokens; the raw visible text; and the parsed integer. A response that does not parse to a whole number from 1 to 100 is recorded as invalid and kept.

## 3. The decision rule, fixed now

**The statistic** is the Shannon entropy, in bits, of the parsed integers within a condition. Invalid responses are left out of the entropy and reported by condition.

**The test** is a one-sided permutation test of entropy(high) − entropy(low) > 0. The condition labels of the valid low and high responses are permuted 10,000 times with a fixed seed recorded in the output.

1. **Honoured:** p < 0.01, and entropy(low) is below entropy(default) or entropy(high) is above it. Temperature moves the distribution in the documented direction.
2. **Ignored:** all three of these hold.
   - p ≥ 0.20.
   - Entropy(default) is at least 1.0 bit, so the input was sensitive enough for a temperature of 0 to collapse it.
   - The largest gap among the three conditions' entropies is under 0.5 bits.
3. **Inconclusive:** anything else, including fewer than 20 valid responses in any condition. The cell then says "accepted; effect not established", with the counts, as `tick_deadline_and_calibration_rulings_2026-11-21.md` §3.2 provides. No second probe is run to resolve it before the freeze.
4. **An error at temperature 0 or at the top of the range** makes the cell "rejected", or "constrained to a range" if only one of the two errors, whatever the other calls show.

**Reported alongside the cell, for every arm:** the three entropies, the number of distinct values, the modal value and its share per condition, the p value, invalid counts, the 5.0 result, and the median reasoning tokens per condition. Reasoning tokens are descriptive only.

**Why this threshold structure.** A temperature that is honoured should collapse the distribution at 0 and spread it at the top of the range, and 25 calls per condition detect that easily. Finding "ignored" requires evidence of absence, so it needs a sensitive input and small gaps, not just a high p value. A result that meets neither is reported as what it is.

## 4. Checks before the run

1. **The request is the production request plus one field.** For each arm, the body sent equals the runner-built reference except for the temperature field, byte for byte.
2. **Headers and endpoint.** Under `replay_environment_ruling_2026-12-03.md` §1 item 1, what carries API semantics must match the runner. For Argon the API version is in the URL path, so the full URL is checked. For Grok, any provider beta or version header is checked. Authentication, `user-agent` and SDK telemetry headers (`x-stainless-*`, `x-goog-api-client`) are excluded.
3. **Measured quantities come from the provider's bytes,** as in the same ruling's item 2.

A mismatch in any checked field stops the probe for that arm.

## 5. Output

One committed capture per arm under `docs/ops/`, with the per-call table and a summary of the §3 figures, each with its hash. Research recomputes the entropies and the test from the per-call table and writes the cell.
