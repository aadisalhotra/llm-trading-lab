# The Claude Replay on the Production Shape — Outcome, Recomputed

- **Status:** Research's record of the replay that `h_res_28_rulings_2026-12-02.md` §2.3 required, recomputed from the table on 2026-12-03. It is folded into `docs/registrations/cohort_refresh_ruling.md` §5 and the configuration verification at the December freeze. Zero markers.
- **Basis:**

| File | sha256 | Bytes |
|---|---|--:|
| `replay_calls.csv` (343 rows) | `f7d5ee2296e75e8813eabd4f89674e813bb765ab4d93eca6bbf19824d62ab2b0` | 115,231 |
| `raw_usage_hashes.txt` | `0ac2d1903ccebc24ca7c960b179dbbbf27d2d4ba2178948eebe9eabd1f848780` | 63,438 |
| `replay_summary.json` | `692158fbda7306758cca6599b10a28b5f19c8fe94287a3e799e3f2876d39b7b6` | 34,509 |

  All three hashes match H-RES-33. Research's computation is independent of Operations', and uses calibration's table for the comparison.

## 1. Validity

1. **Every call ran on the production lock:** SDK 2.3.0 on all 343 rows. `max_tokens` was 20,480 in set P and 128,000 in set U, as specified.
2. **Every valid call** named the configured model and ended `end_turn`. On every one, the counts parsed from the raw final event equal the adapter's.
3. **Every pair ran back to back,** at most 30 seconds apart, in the registered alternating order.
4. **The 71 failed calls** (32 Sonnet, 39 Opus) are all `API_ERROR` and lasted 21.0 to 21.1 seconds each. That is consistent with local connection timeouts that never reached the API. Broken pairs were re-run whole.
5. **Valid calls by set:** set P 39 sent and 39 omitted for each arm; set U 38 for each arm, with one input per arm excluded after two failures.

## 2. Outcome: both arms keep sending their level

| Arm | Valid pairs | Mean ratio | 90% interval | Outcome |
|---|--:|--:|---|---|
| `claude-sonnet-5-5` | 39 | 1.0254 | [0.9824, 1.0704] | shown: `high` sent |
| `claude-opus-5-5` | 39 | 1.0361 | [0.9722, 1.1042] | shown: `medium` sent |

These reproduce the hub's figures to four decimals.

## 3. The recomputation

**Every valid replay call enters the recomputation at the close of 2026-12-04,** including the valid first calls of broken pairs (18 Sonnet, 22 Opus). They are valid calls about the arm. They are set aside from the paired test only. Over all valid replay calls:

| Arm | Largest reasoning | Largest total output | Slowest call |
|---|--:|--:|--:|
| `claude-sonnet-5-5` | 503 | 2,107 | 29.7 s |
| `claude-opus-5-5` | 532 | 2,239 | 33.9 s |

**Nothing moves.** Both arms stay on the 4,096 floor with caps of 20,480, and the timeout stays at 300 seconds.

## 4. What the replay says about Sonnet's shakedown

Calls that reasoned, on the same 39 inputs:

| Arm | Calibration, sent | P, sent | P, omitted | U |
|---|---|---|---|---|
| Sonnet | 9 of 39 | 8 of 39 | 7 of 39 | 6 of 38 |
| Opus | 31 of 39 | 29 of 39 | 29 of 39 | 29 of 38 |

1. **The SDK and API version.** Calibration's sent calls against set U, input by input, are discordant three times for Sonnet, all three reasoning in calibration only (exact p = 0.25). For Opus the discordant inputs split three and one (p = 0.63). No difference is shown.
2. **The cap.** Set U against set P's sent calls are discordant twice for Sonnet, both reasoning at 20,480 only (p = 0.5). For Opus they split one and one. No difference is shown.
3. **The inputs.** At production's shape and on calibration's inputs, Sonnet reasoned on 8 of 39 calls. On the shakedown's inputs it reasoned on 1 of 26. **The shakedown's low rate goes with the inputs:** books started empty on 2026-12-01, against the snapshots' books in calibration. It does not go with the configuration.

**What this cannot show.** With about 40 inputs per comparison, the replay rules out large effects of the API version or the cap on how often Claude reasons, not small ones. The paper says so where it describes the cap as a constraint, not a treatment.

**For the record.** Calibration describes the production configuration, so the ledger entry for the calibration environment (`h_res_28_rulings_2026-12-02.md` §3.3) records this replay as the evidence that the difference in environment did not matter for the two Claude arms.
