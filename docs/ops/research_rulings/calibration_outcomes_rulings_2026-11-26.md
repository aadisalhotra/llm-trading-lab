# Calibration Results — the Ten Re-run Pairs, Two Questions of Measurement, and the Recomputation

- **Status:** Research's rulings of 2026-11-26 on H-RES-17. **They follow the results.** Research has seen the hub's summary of them: each arm's R, the slowest call, the five send/omit ratios with their intervals, and the counts of calls without reasoning. Research has not seen the per-call tables, which are not yet on origin, and nobody has computed the send/omit test without the ten pairs. The outcomes are recorded in a second file once Research has recomputed them from the tables, before the open of 2026-12-07. Zero markers.
- **Basis:** `scripts/calibration/calibrate_refreshed_arms.py` on `review/adapters-claude-5-5-2026-11-21` at `37852027`; the rulings in `docs/ops/research_rulings/`.

## 1. The ten pairs not run back to back

**They count. Grok's outcome stands on the issued rules.**

1. **Two rules met, and both were followed.** A call that failed to connect is a provider failure and is run again once after the batch (`calibration_contingencies_ruling_2026-11-21.md` §4.1 item 2). The send and omit calls of a pair run back to back (`calibration_increments_ruling_2026-11-23.md` §1.1). Neither rule said what happens when one call of a pair has to be run again. The gap is Research's.
2. **The purpose of the back-to-back rule is met.** The rule exists so that a change at the provider between nights does not read as a difference between settings. All ten pairs were completed within one night's increment, with gaps of 35 minutes to two hours.
3. **Each of the ten pairs consists of two valid calls.** The drop rule, "a pair in which either call failed is dropped" (`streaming_and_send_omit_ruling_2026-11-21.md` §2.3 item 6), concerns a pair without a valid call. A failed connection attempt is not data about the arm, and the call that replaced it is.
4. **The decision does not depend on the alternative.** It is made before anyone has computed the test without the ten pairs. Once the decision is recorded, Operations computes that alternative and reports it beside the outcome; it decides nothing. Without the nine Grok pairs, Grok would have 30, exactly the minimum.
5. **Little rests on it.** A send/omit outcome decides only whether the default level is sent or omitted. The arm runs at its provider's default either way.
6. **For later runs,** the RQ6 harness among them: a pair one of whose calls has to be run again is re-run as a pair, back to back, and the first valid call of the broken pair is set aside and reported.

## 2. Two questions of measurement

**2.1 A reasoning count that is absent is not zero.** The tool reads Claude's reasoning from `output_tokens_details.thinking_tokens` on the stream's final event. It treats an absent value as zero when it computes R. The per-call record keeps the raw value, so the two cases can be told apart.

1. On the tables, Research counts, for each arm, the calls whose reasoning field is absent and the calls on which it is zero.
2. **For a call whose field is absent,** its reasoning is bounded by its total output, and that bound enters R. For an arm whose cap includes reasoning, the bound is safe: the cap must cover the total in any case.
3. Calls on which the provider reports zero stay at zero.

Sonnet shows no reasoning on 295 of 429 calls, Opus on 117 and Argon on 228. If those are reported zeros, it is adaptive reasoning choosing not to reason, and the configuration table says so: reasoning enabled at the provider's default, used on so many of 429 calibration calls. "Reasoning on" means enabled, not used, and the paper's description of RQ3 has to read it that way.

**2.2 Grok's reasoning is outside its cap, which has to be shown, not assumed.** The tool records that xAI reports reasoning outside `completion_tokens` and that it "does not count against `max_tokens`". On that basis the cap stays at 16,384. That is right only if true. Calibration cannot show it: no Grok call reached a visible length at which the difference would show.

1. **The demonstration, before 2026-12-07:** a few off-cycle calls to `grok-4.7` on calibration inputs with `max_tokens` well below the reasoning they produce, say 1,024. Shown if every call ends normally with reasoning above `max_tokens`. These are induced tests and enter nothing.
2. **If it is shown,** the cap is 16,384 and the answer budget is 16,384, as for every arm.
3. **If it is not shown,** reasoning shares the cap, and the allowance rule applies to R = 10,462. The allowance is 24,576, the cap 40,960, at rung 1, since xAI states no limit.
4. **A related point.** Since xAI's documentation and its served behaviour have already diverged once (`xai_probe_followup_ruling_2026-11-22.md` §5), the cell for this arm cites the demonstration, not the documentation.

## 3. What Research recomputes from the tables

For each arm:

1. **Validity:** all 429 calls valid; every response named the configured model; at least 100 valid trading calls covering all 13 tick positions.
2. **R,** with §2.1 applied.
3. **The allowance, the cap and the ladder's rung.** For Argon the limit is 32,768.
4. **The slowest valid call,** and the timeout derived from it: the highest latency plus 40%, rounded up to 30 seconds, not below 300 and not above D.
5. **The send/omit interval** on total output, with the ten pairs counted. The interval between the two calls of each pair is also reported.
6. **Every response's finish class.** None ended on its budget or at the bound.

The hub's figures are checked against each, and every difference is reported. The outcome file records, per arm, the effort sent or omitted, the cap, the timeout, the rung and the send/omit result, with the tables' hashes.

## 4. One reading for the record

Grok's interval, 0.873 to 0.994, excludes 1. Sending `high` gives about 7% less output than omitting it, distinguishably. It is inside the equivalence margins, so under the rule the level is sent. A difference that can be detected but lies within the margins is what an equivalence test permits, and the outcome file states it.
