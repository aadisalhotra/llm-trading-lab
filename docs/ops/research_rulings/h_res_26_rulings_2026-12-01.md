# H-RES-26 — A Correction to the Grok Reading, the Identity Check for the Fallbacks, and Shakedown Reasoning

- **Status:** Research's return of 2026-12-01 on H-RES-26. §1 is a dated correction note to `h_res_24_rulings_2026-11-30.md` (`6a1bdf6b…`), which stays as delivered. §2 is the ruling requested for Thursday 2026-12-03, noon. §3 answers whether the shakedown's reasoning rates bear on the 2026-12-04 recomputation. Zero markers.
- **Basis:** November decision logs on `main`; `fingerprint_rotation_ruling_2026-11-22.md`; `xai_probe_followup_ruling_2026-11-22.md` §2; `calibration_contingencies_ruling_2026-11-21.md` §2 and §4.4.

## 1. Correction note to H-RES-24 §5 (2026-12-01)

**The error.** Item 4 of §5 says Grok's fingerprint "was `fp_81c6f9bb90` throughout both segments". It was not. On 2026-11-06 and 2026-11-09 it was `fp_00c95f2c6b` (26 rows), and from 2026-11-10 it was `fp_81c6f9bb90`. The first segment straddles that change. Research had the run history in hand from 2026-11-22 and did not check the segment against it.

**The reading, re-run with the first segment starting after the change.** Segments: 2026-11-10 to 2026-11-13 (4 sessions) against 2026-11-16 to 2026-11-20 (5 sessions). Means of daily means over decision rows.

| Arm | Reasoning tokens | Output tokens | Latency | Tokens per second | Decisions listed per response |
|---|---|---|---|---|---|
| Grok 4.20 | 4,834 → 5,675 (×1.17) | 545 → 676 (×1.24) | 68.3 → 61.5 s (×0.90) | 86 → 105 (×1.22) | 0.9 → 1.5 (×1.72) |
| Gemini 3.1 | 2,658 → 2,910 (×1.09) | 396 → 533 (×1.34) | 28.0 → 27.0 s (×0.96) | 115 → 127 (×1.10) | 0.6 → 1.0 (×1.58) |

**Whether it changes the reading.** The conclusion stands, and it is stronger, not weaker. On the clean segment Grok's growth in output is smaller than Gemini's: 24% against 34%. Both arms list more decisions per response by a similar factor. The pattern is common to the reasoning arms and tied to what they were deciding, so Grok does not stand out from the cross-section. Its throughput rose 22% while latency fell, which is still compatible with an ordinary serving change.

**Every other statement of §5 stands.** It is descriptive and not event evidence. With xAI's fingerprint classified as rotating, the transition was never an event boundary. The segment is corrected so that the reading does not straddle a recorded change at all.

## 2. Ruling: the identity check extends to the fallback arms

**Yes. `IDENTITY_MISMATCH` applies to the five snapshots and to DeepSeek from the first tick of their new series after the handover.** H-RES-24 §5's statement becomes true from that tick. Until then it was not true of the code.

1. **Why.** A fallback may go live on real capital beside four refreshed arms. It is validated in December under the rules it would trade under. That is the reasoning that put the snapshots under the finish-reason rule and the deadline (`calibration_contingencies_ruling_2026-11-21.md` §2). The identity check is the remaining rule of that kind, and the one that matters most for the arm whose provider redirects retired identifiers silently.
2. **The accepted names, by exact match.** Each arm's list is the configured identifier together with any other string its responses return. That is measured over its rows from 2026-12-01 to the close of 2026-12-04 and fixed before the series starts. November's record gives the expectation. On all 1,479 successful decision rows of the six arms, the returned name equals the configured identifier. Gemini's raw version field is either absent or the same identifier.
3. **Everything else is as for the refreshed arms** (`xai_probe_followup_ruling_2026-11-22.md` §2). A name not on the list is a failed decision: not parsed, not executed, not retried, and reported the same day. A name is added only by the hub's ruling.
4. **DeepSeek** comes under it too, so that every arm in a tick is under one set of failure classes.

## 3. Shakedown reasoning rates and the 2026-12-04 recomputation

**They do not bear on the recomputation's outcome.** The allowance is twice the largest reasoning count observed, with a floor of 4,096. Fewer or smaller counts in the shakedown cannot lower it, and a correction can only raise it (`calibration_contingencies_ruling_2026-11-21.md` §4.4). All four arms whose reasoning shares the cap are on the floor already.

**They do bear on the request, and that is checked before 2026-12-07.** Calibration validated a request shape. The caps, the timeout and the send/omit outcomes are properties of that shape. If production sends something different, they do not carry over.

1. **The check:** for one retained calibration input per Claude arm, the request body that the production adapter builds is compared byte for byte with the one the calibration tool sent, model, thinking and effort fields included. Any difference is a defect, fixed before the open of 2026-12-07. The approved diagnostic of the raw content blocks is complementary: it shows what came back, and the comparison shows what was sent.
2. **A likely explanation that does not need a defect.** The refreshed arms started fresh, empty books on 2026-12-01. Calibration's inputs carried the snapshots' books, with holdings to review. An adaptive model deciding on an empty book has less to deliberate. This is a hypothesis. The comparison and the diagnostic decide it, and the rate on later shakedown days, as the books fill, is informative.
3. **Opus's screening leg** is less easily explained that way if the screening input does not depend on the book. The comparison covers that leg too.
4. **For the record.** Reasoning rates in production are reported per arm, per leg and per month. Calibration's "reasoned on" figures describe calibration and are not carried forward as production rates. RQ3's description uses the production rates.
