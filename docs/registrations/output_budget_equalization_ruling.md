# Output Budgets Were Not Equal — Equalization Before Phase B, Truncation Handling, and the Pilot Disclosure

- **Artifact:** `docs/registrations/output_budget_equalization_ruling.md` — governing text once the hub ratifies it. Routes via the hub; nothing here pushes without sign-off. Zero markers.
- **Ruled:** 2026-11-19 (Research), on the hub's finding of 2026-11-18.
- **Rev. 2, 2026-11-19.** Replaces `d30a747c…` (12,704 B). Two changes from the hub's review: the comparison median in §0 is 6, not 5; and the hub has ruled that raw response text is retained for every call from the boundary (§3, §5). Nothing else changes.
- **Rev. 3, 2026-11-20.** Replaces `05d53670…` (13,614 B). One sentence added to §4: Operations' reproduction of the with-exclusion figures from `compute_rq1`.
- **Basis:** code and decision logs at origin `294857a`. Every count below was recomputed by Research from `data/trades/`; where it differs from the hub's dispatch the difference is stated.

## 0. The finding, and how far it goes

**Registered:** Tier 1, T1.4 says output budgets are "equalized at 16384". Research wrote that sentence on 2026-11-14 and never checked it against the adapters.

**As run:** `anthropic_adapter.py:51`, `openai_adapter.py:57` and `xai_adapter.py:49` send 4096. `gemini_adapter.py:44` and `deepseek_adapter.py:62` send 16384. Four of the five confirmatory arms are at a quarter of the budget of the fifth.

**It binds, and it has bound since June.** A response that ends on the budget has `output_tokens` equal to it. That test agrees with `api_finish_reason` on every record where both exist: all 35 `max_tokens` records since the field was first written on 2026-09-10 carry 4096, and the seven further Sonnet records at 4096 since 2026-09-01 all predate the field. Applied to the whole record, successful responses only:

| Month | Claude Sonnet | Claude Opus | GPT-5.4 | Grok 4.20 |
|---|--:|--:|--:|--:|
| April, May | 0 | 0 | 0 | 0 |
| June | 3 of 269 | 3 of 269 | 0 | 0 |
| July | 36 of 283 | 2 of 283 | 0 | 0 |
| August | 25 of 257 | 1 of 257 | 0 | 0 |
| September | 19 of 272 | 1 of 272 | 0 | 0 |
| October | 18 of 284 | 2 of 284 | 0 | 0 |
| November, to the 18th | 2 of 165 | 0 of 165 | 0 | 0 |
| **Total** | **103** | **9** | **0** | **0** |

The hub's dispatch counted 35, from September, where the finish reason exists. The pilot total is **112**, and July alone is 12.7% of Sonnet's successful responses.

**Every one was recorded as a success.** The response schema puts `decisions` fourth of five keys (`src/prompt_builder.py:529–551`). All 32 Sonnet records with a `max_tokens` finish lack the fifth key and carry the first two, so the cut fell inside the decision list each time. `_parse_response` (`src/adapters/base.py:425`) passes the text to `repair_json` (`:119`), which closes the brackets, and the comment at `:452–453` says that when the repaired text parses "we recover silently". The pipeline then acted on the rows before the cut. The rows after it were never seen. The raw text is kept only when a call fails (`src/logging/decision_log.py:183`), so they cannot be recovered.

**These are the model's largest ticks.** Sonnet's 32 records with a `max_tokens` finish carry a median of 14 parsed decision rows, against 6 on its 611 records with an `end_turn` finish. (The first issue said 5. Its comparison set included 78 records with no finish reason recorded, seven of which were themselves cut.)

**It is close to binding in the live configuration.** Since the venue cutover on 2026-11-06 no response has been cut, but Sonnet's longest is 3,982 tokens and Opus's 4,011, against 4096. Books that start near-empty at $2,000 grow toward the position limit over a year, and the response grows with them.

**Grok.** Its visible output peaks at 1,277 tokens, and visible plus reasoning tokens reach 12,286 on one record with a `stop` finish, so its reasoning does not count against the budget. (The dispatch gave 9,546; the conclusion is the same.)

## 1. Ruled — equalize before the first confirmatory tick

**The four budgets are raised to 16384 before 2026-12-01.** Disclosure alone is not enough, for three reasons.

1. **The design's first rule is identical constraints.** T1.4 exists because that rule was broken once for Gemini. Leaving it broken for four arms, knowingly, would register a design that contradicts its own methods section.
2. **A cut response is a corrupted decision.** The pipeline executes the first part of a rebalance and drops the rest, and the record says the call succeeded. Carrying that into the confirmatory year for the arm that writes the most would bias every decision-level series for that arm in a direction nobody can sign.
3. **It will bind.** The headroom in the live configuration is 3%.

**The registered test of effective equality, from the boundary:** no arm's response ends on its budget. A nominal 16384 is a means to that. A response that does end on its budget is handled under §3.

## 2. Class — not executor-class; a model-call configuration boundary

**The hub's reading is confirmed.** The registered boundary (`ghost_position_ruling.md` §①) makes executor-class "any change that alters the venue order a given decision-and-state would produce". The budget changes which decision the model returns. It does not change what order a given decision produces. No S1 count is consumed.

**It is still a configuration change inside the validation month, and that needs an answer.** On 2026-11-14 Research ruled that forcing reasoning on for three arms was inadmissible before 2026-12-01 because it was a configuration change. This one is admitted, and the two differ in kind:

- Forcing reasoning on would change every call and depart from the registered rule (provider-standard effort). Raising the budget changes nothing on a call that ends naturally and restores a registered rule that the code never implemented.
- The same reasoning admitted the full-quantity exit fix on 2026-11-10: a late-found defect is better validated for a few sessions than frozen into the confirmatory year.

**Conditions, fixed before any result.**

1. **Diff scope.** Three constants in three adapter files, and their comments. Nothing else in the same commit. The logging items of §3 land as their own commit.
2. **Boundary.** Lands after a close. One ledger entry, `operational_events["2026-11"]` → `output_budget_equalization`, with the pre-boundary budgets, the commit, the first effective cycle, and this ruling's hash. It is a regime boundary for the four arms' decision-level series, like the Gemini entry of July.
3. **"No effect on a call that ends naturally" is checked, not assumed.** For each of the four arms, Operations reports the finish-reason shares and the distribution of output tokens below 4096 for the sessions after the boundary against the venue sessions before it. The figures go on the Go/No-Go sheet. A visible shift is the hub's to weigh.
4. **The timeout now sits below the budget, and that is accepted.** Sonnet writes about 45 tokens a second on natural endings (median 45.4; cut responses took 73 to 92 seconds for 4096 tokens). At that rate the 300-second call timeout is reached near 13,600 tokens, before 16384. A response that long fails as a timeout, which is a visible failure in place of a silent cut. The timeout is a registered constant and is not raised with this change.
5. **Induced demonstrations, off the validation record.** (a) A response longer than 4096 output tokens returns with a natural finish and parses without repair, for each of the three adapters. (b) A test call with a deliberately small budget ends on it, sets both flags of §3 and raises the alert. (c) Each provider accepts a non-streaming request at 16384; Research has not verified this for the Anthropic client and it is to confirm.
6. **Review trigger.** Any response ending on its budget after the boundary, or a timeout on a call whose partial output exceeded 4096 tokens, goes to the hub before Go/No-Go. Reverting would be a second boundary and is the hub's decision.

**Cost of the change, stated.** Longer responses are slower, so Sonnet's orders on its largest ticks are placed later; decision-to-fill staleness for the four arms is reported before and after. Cost per decision rises on those ticks. With the boundary on 2026-11-20 after the close, five sessions remain before the first confirmatory tick (23, 24, 25, 27 and 30 November; the 27th is a half day).

## 3. A response that ends on its budget — record, alert, and analysis

**Record (logging class; alters no order; no S1 cost).** Each decision row carries two fields:

- `decision_truncated`: true when the provider's finish reason is a budget stop (`max_tokens`, `length` or `MAX_TOKENS`).
- `json_repaired`: true when `repair_json` changed the text that was parsed.

**Alert.** A WARN on any successful call with either flag, with the arm and the cycle. After the boundary the expected count of budget stops is zero, so each one is an incident to look at, not noise.

**Raw text (hub ruling, 2026-11-19).** The raw response text is retained on the decision row for every call from the boundary, successful or not. It is retained in full: the failure path's existing limit of 20,000 characters (`src/logging/decision_log.py:184`) must not apply to it, because a response at the new budget can run to several times that length and the longest responses are the ones this ruling is about. With this in place before June, the 112 cut records would have been recoverable.

**Analysis, registered.**

1. **A truncated record is not an estimable decision record.** The model's decision list is incomplete. It is excluded from RQ1 (the model is not in the cohort at that tick, in the sense of `rq1_cohort_reduction_and_decision_domain.md` §1) and from RQ6's samples. This matters more under the carried-holdings domain: a SELL lost to the cut, on a ticker the model holds, would be read as a HOLD.
2. **Its executions are real.** They stay in every execution-replay population: book conservation, RQ2, RQ3's closed trades, RQ5's weights. The parsed rows' stated confidences are complete rows and stay in RQ3.
3. **The completeness gate's predicate is unchanged.** A truncated success still counts as a response received. Completeness is reported with and without truncated records, so the reader can see what the gate did not measure.
4. **A repaired, untruncated record** is flagged and kept. The repair fixed syntax and lost no content.

## 4. Pilot disclosure

**Disclosed:** 112 pilot responses were cut at the budget between 2026-06-02 and 2026-11-04 (table in §0), identified by `output_tokens` equal to the budget, and by `api_finish_reason` from 2026-09-10.

**What is and is not affected.** The books are true: the pipeline executed what it parsed, and performance figures are what happened. What is missing is what two models intended beyond the cut, on their largest ticks.

**Decision-level pilot figures are recomputed with these records excluded (an output-version event).** RQ1's published June and July figures and any decision count for the two Claude arms are recomputed before the next data layer builds, and dual-published where they move. Whether they move is not asserted here. One figure Research has computed: on the v3 window (2026-08-03 to 10-22), excluding the cut records takes the excess on the domain as first registered from +0.019 to +0.014 (402 observations to 340) and leaves the carried-holdings excess at +0.017 (6,788 to 6,567). Operations reproduced both from `compute_rq1` on 2026-11-20 (300 permutations, seed 11): +0.0187 to +0.0149 on the domain as first registered, and +0.0164 to +0.0169 on the carried-holdings domain, on the same observation counts. The table in `rq1_cohort_reduction_and_decision_domain.md` §3 predates the exclusion.

**Why it started in June.** No response was cut in April or May. The first cuts follow the prompt revision of 2026-06-01 (v2), which added per-position reviews and three justification fields per decision to the response. That is an observation about timing, not a tested cause.

## 5. Registered statements this corrects

1. **Tier 1, T1.4** — five edits, in the companion splice: the claim of equalized budgets; the pointer to a budget column that the configuration table does not have (T1.4 now states the budgets itself, and no column is added); the statement that Gemini's peers were unconstrained; a paragraph recording this second instance; and the closing sentence that counted one violation.
2. **`PRE_REGISTRATION.md` §3.8** — "Raw model responses are retained" was true only for failed calls. Corrected to say so, and to state that every call's raw text is retained from the boundary.
3. **`PRE_REGISTRATION.md` §3.9** — gains the pilot disclosure of §4.
4. **`deposit_R1_addendum_reasoning_mode.md`** (not in the tree) is the source of the false sentence. It is superseded on that point by this ruling.

## Provenance

- 2026-07-27: Research ruled the Gemini budget raise and the effective-budget principle. The other four adapters were not checked against it.
- 2026-09: the adapter-retention audit began recording finish reasons, and noted in `anthropic_adapter.py` that under a 4096-token cap truncation "is a live risk, not a theoretical one". No ruling followed.
- 2026-11-14: Research wrote that output budgets were "equalized at 16384" in the reasoning-mode addendum, without reading the adapters. The sentence entered Tier 1 with the consolidated splice of 2026-11-17.
- 2026-11-18: the hub found the budgets unequal, the cap binding, and the silent repair, while verifying the pre-read. Research recomputed the record back to April and found 112 cut responses from June.
- 2026-11-19: ruled as above.
- 2026-11-19 (rev. 2): the hub's check gave 6 for the comparison median; Research's 5 came from a contaminated comparison set and is corrected. The hub ruled raw-text retention for every call from the boundary.
- 2026-11-20 (rev. 3): Operations' reproduction recorded.
