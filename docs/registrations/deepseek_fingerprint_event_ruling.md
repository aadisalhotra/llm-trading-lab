# DeepSeek's Fingerprint Changed on 2026-11-16 — Ruling Under the Control-Arm Rule

- **Artifact:** `docs/registrations/deepseek_fingerprint_event_ruling.md` — governing text. Routes via the hub; nothing here pushes without sign-off. Zero markers.
- **Ruled:** 2026-11-19 (Research), on the hub's dispatch. Operations inserts the ledger entry `deepseek_fingerprint_change_2026_11_16` on 2026-11-21 from its own read-only computation; this ruling's figures are Research's, from the decision logs on origin as of 2026-11-19 18:34Z, and are conditional on that entry reproducing them.
- **Rules applied:** `identity_monitoring_table_v3.md` §2, rule 1 (cross-model control arm) and rule 2 (the daily-mean estimator against a trailing 17-trading-day baseline).

## 1. What happened

| | Value | First record | Last record | Successful records |
|---|---|---|---|--:|
| Before | `a307abda487cd1b463329ccb945ce396` | 2026-09-10 | 2026-11-13 20:33Z | 584 |
| After | `d400d062347a13495558bb956f2a0a0c` | 2026-11-16 14:33Z | still current | 47 at the time of reading |

The change falls over a weekend. The echoed model id is `deepseek-v4-pro` on every record on both sides. The ledger's entry for the 2026-09-10 event had called this field "decisive if it moves" and recorded that it did not move.

## 2. The control-arm reading

Daily means, z-scored against each arm's own trailing 17 trading days (2026-10-21 to 2026-11-13), for the four sessions after the change:

| Metric | DeepSeek | Grok | Gemini | GPT | Sonnet | Opus |
|---|---|---|---|---|---|---|
| Reasoning tokens | −0.8, −0.5, −0.8, −0.4 | +0.9, +1.4, +1.8, +1.6 | +0.1, −0.3, 0.0, −0.3 | — | — | — |
| Output tokens | −0.8, −0.5, −0.8, −0.4 | +1.6, +2.0, +2.3, +3.1 | +0.4, −0.1, −0.2, +0.6 | −0.8, −1.2, +0.4, −0.1 | −1.2, +0.5, −0.1, +0.3 | −0.8, +0.1, +0.1, +0.1 |
| Latency | −0.8, −0.6, −0.9, −0.2 | −0.1, −0.7, +0.2, −0.3 | −0.1, −0.6, −0.3, −0.6 | −0.3, −0.2, +0.5, +0.3 | −1.2, +0.3, −0.1, +0.4 | −0.8, −0.1, −0.1, −0.1 |
| Tokens per second | 0.0, +0.6, +0.2, −0.5 | +1.6, +4.5, +2.9, +4.0 | +1.1, +1.3, +1.1, +2.7 | −1.1, −2.0, −0.2, −0.6 | −0.7, +1.6, 0.0, +0.5 | +1.1, +0.6, +0.8, −0.1 |

Tokens per second counts reasoning tokens for the two arms that report them separately. GPT and the Claude arms have no reasoning tokens to report.

**DeepSeek did not move.** On every metric and every day it is within one standard deviation of its own baseline. Its reasoning and output tokens are a little lower and its calls a little faster, by the same small amount on each.

**The arm that moved is Grok,** whose fingerprint did not change in the window (`fp_81c6f9bb90` since 2026-11-10). Its output tokens and throughput are one and a half to four and a half standard deviations above baseline.

**One limit on the baseline.** It straddles the venue cutover of 2026-11-05/06, when every book was re-incepted at $2,000. That widens each arm's baseline spread for output size. A post-cutover baseline has six sessions, too few for the registered estimator. The reading above is the registered one; it is not a sharp one.

## 3. Ruled

1. **It is a candidate identity event, recorded and not escalated.** A provider identity field changed on the pinned string. That is logged in the ledger with both values, the dates, the counts and this cross-section.
2. **The behavioural profile does not corroborate a substitution.** Under rule 1 a single arm's movement is evidence only if it stands out from the cohort's in the same window. DeepSeek's does not; it is the quietest arm in the table.
3. **The fingerprint alone decides nothing, in either direction.** The registered table rates it "candidate — undemonstrated" because it has never been observed across a known substitution. This event does not change that. xAI's fingerprint has taken nine values since 2026-09-10 with no announced model event, so a change in a fingerprint is compatible with an ordinary serving update. It is also compatible with a model change that left this profile alone. The record cannot tell these apart.
4. **No regime boundary is registered and DeepSeek's status is unchanged** (exploratory only). 2026-11-16 is carried as a flagged date on DeepSeek's exploratory series, so any analysis can be run with and without the records after it. That is an annotation and reclassifies nothing.
5. **The announcement channel is checked at the freeze.** Operations saves a dated copy of DeepSeek's changelog with the other lifecycle pages. If it announces a change to `deepseek-v4-pro` between 2026-11-13 and 2026-11-16, this ruling is re-opened with that as the event.
6. **"Decisive if it moves" is withdrawn as a description of this field.** The 2026-09-10 ledger entry used it. A field never tested against a substitution cannot be decisive. The ledger entry is not edited; the new entry says so.

## 4. Grok, noted and not ruled

Grok's movement in the same four sessions is the largest in the cohort and it is a confirmatory arm. Nothing here rules on it. It is stated because rule 1 says the cross-section must be looked at, and this is what it shows. It needs its own reading on a baseline that does not straddle the cutover.

## 5. Registered statements this corrects

`identity_monitoring_table_v3.md` §3, two rows, in the companion splice:

- **DeepSeek** — "Constant across all observations" is no longer true.
- **xAI** — the row gives one fingerprint value, `fp_d44b4eeb21`. There have been nine.

No statement about either fingerprint appears in `docs/PRE_REGISTRATION.md`, `docs/METHODOLOGY.md`, `docs/RQ5-RQ6-specification.md` or the two Tier texts.

## Provenance

- 2026-09-10: field retention began; DeepSeek's fingerprint was recorded as unchanged across that day's routing event and described as decisive if it moved.
- 2026-11-16: the value changed. Nobody was watching the field.
- 2026-11-19: Research found the change while computing fingerprint histories for the xAI redirect question. The hub classed it a candidate identity event and asked for this ruling.
