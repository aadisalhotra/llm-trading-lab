# H-RES-24 — Skipped Ticks, the Dashboard Pause, Two Regime Records, and the Grok Reading

- **Status:** Research's return of 2026-11-30 on H-RES-24. §3 is the ruling requested for 2026-12-04. §4 answers the dashboard question. §5 is the Grok reading due 2026-11-30. All are folded into the registrations named in each section at the December freeze. Zero markers.
- **Basis:** origin `main` at `d071d86e` (2026-11-30); the merge `a68a78142` and the commits it carries; `docs/registrations/cutover_reinception_finding_2026-11-04.md`, `cutover_surface_sweep_2026-11-05.md` and `paper_epoch_retirement.md`; decision logs for November 2026.

## 1. Automatic retries switched off: a regime event for the pilot series

**Recorded.** From the first tick of 2026-12-01, no arm's SDK retries automatically. Anthropic and OpenAI have `max_retries=0` and Gemini has `retry_options=None`. This covers every arm, the snapshots included.

1. **It is a boundary in every pilot series of failures, timeouts, latency and completeness** for `claude-sonnet-4-6`, `claude-opus-4-6` and `gpt-5.4-2026-03-05`. Their failure counts may step up at it, because failures that the SDK used to absorb are now recorded. Analyses of those series are split at the boundary and never pooled across it.
2. **The other three pilot arms were never retried.** The boundary marks no change in their behaviour and is recorded for them only for completeness.
3. **The pilot disclosure's end date moves to the first tick of 2026-12-01,** not the handover as Research wrote on 2026-11-28.
4. **One ledger entry** records the commit (`5ef0b2a6d`, landed in `a68a78142`) and the first effective tick.

## 2. Gemini's reasoning counts

**The hub's three rules are confirmed:** split at 2026-12-01; never treat a pre-split None as zero; never pool across the split.

One addition. From 2026-12-01 the adapter records `total_token_count`, `prompt_token_count` and `candidates_token_count` on both legs (`0ddabed9b`). **Where the thoughts field is absent, reasoning is total minus prompt minus candidates.** If that comes to zero, the call is recorded as having reported zero; if it is positive, it is recorded as reasoning that the provider did not report as such. This is the recovery that `grok_cap_and_argon_reasoning_ruling_2026-11-27.md` §2.4 asked for. The 12-04 recomputation of Argon's allowance uses it.

## 3. Ruling: a slot skipped because the calendar cannot be read

**3.1 Which slots count.** Scheduled slots are fixed afterwards from the NYSE calendar of record, the pinned `pandas_market_calendars`, not from what the tick could read. A `TICK_SKIPPED` record on a slot that was not a session enters no denominator. It is logged and reported.

**3.2 A validated session** is a session in which the arm was on the venue path at the frozen configuration, and in which at least 80% of the scheduled slots ran: 11 of 13 on a full session, 6 of 7 on an early close. A slot has not run if it was skipped, missed or withheld for a cause common to the whole cohort. The threshold is the completeness gate's own.

1. **The requirement of 15 validated sessions counts only such sessions.** An outage of the pipeline reduces the count of validated sessions. It does not push an arm to its fallback, whose path is the same pipeline.
2. **The arm's own failures do not disqualify a session:** timeouts, deadline failures, refusals, abnormal finishes, identity mismatches. They count in the arm's completeness gate.

**3.3 The completeness gate** is computed over the arm's validated sessions. Within them a skipped slot is a missed decision for every arm, as a withheld or missed slot already is. Its cause is tagged `calendar_unavailable`.

**3.4 In the confirmatory window** every scheduled slot is in the denominator, with no exclusion by session. A skipped slot is a missed decision for every arm under the registered completeness metric. Position stops are not evaluated on a skipped slot, so the unprotected time is reported for each occurrence, as for a withheld tick.

**3.5 Reporting.** In December any `TICK_SKIPPED` goes to the hub the same day. It is diagnosed as a defect of the pipeline. Fixing the calendar changes no arm's configuration and so does not restart the count of 15. Each month's data-integrity section lists every occurrence.

**3.6 Sessions that fail the 80% rule** stay in the record as pilot data and are reported with their counts.

## 4. The dashboard pause: it should not lift at the open of 2026-12-07

**4.1 What the pause required.** Research's carve-out of 2026-11-04 held the dashboard's next refresh "until its rendering is confirmed epoch-aware (re-anchored curves, or an explicit epoch split in the display)" (`paper_epoch_retirement.md` ③). The surface sweep of 2026-11-05 put R2 and R3 behind it, and listed one presentation question for Research: the leaderboard mixes epochs.

**4.2 Status on `main` at `d071d86e`:**

| Item | Status | Evidence |
|---|---|---|
| R1, cumulative return and alpha | fixed | `9ad8a2d79`, `book_epoch()` |
| R2, equity curves and the other readers in `build_data.py` | **open** | `_equity_curve` (`src/dashboard/build_data.py:157`) plots each book's whole history with no epoch slicing |
| R3, SPY scale and the cost tracker | **open** | `build_data.py:1179–1180` passes the lab-wide capital to the SPY metrics; `:242` computes `gross_pnl_usd` against it |
| The leaderboard's mixed epochs | **not ruled** | ruled now, in §4.4 |

**4.3 Finding: R2 and R3 are already public.** The pause holds the Pages deploy. But `data/dashboard.json` is committed to the public repository by every end-of-day run, and the sweep's own §1 says so. The copy committed at 2026-11-30 22:07Z shows:

- **Equity curves** that run from about $100,000 in April to about $1,900 on 2026-11-30 for each of the five venue books. Read as returns, that is a 98% loss.
- **DeepSeek's `gross_pnl_usd` at $122,324.** It is measured against a $2,000 capital for a book incepted at $100,000. Its actual gain is about $24,300.

The file is unrendered, but it is public and it is wrong. The fixes are small now that `book_epoch()` exists: slice each curve to its book's epoch, and anchor the cost tracker and the SPY line to each epoch's inception value and window. **They should land with the handover,** which creates the next epoch boundary and needs the same handling anyway.

**4.4 Ruled: the leaderboard and curves under several epochs.**

1. **One table per epoch.** Ranks are computed within an epoch and never across epochs.
2. **The SPY row in each table** covers that table's window only.
3. **DeepSeek has its own section:** exploratory, paper, since 2026-04-09. It is never ranked against a venue book.
4. **A closed epoch is shown as closed,** with its recorded endpoint, and never as current. That covers the paper epoch to 2026-11-05 and the venue-validation epoch from 2026-11-06 to 2026-12-04.
5. **From 2026-12-07** the current table is the refreshed cohort's validation books. The snapshots' internal-paper books from 2026-12-07 are a separate table, labelled as registered fallbacks.
6. **From 2027-01-04** the current table is the live books, labelled confirmatory. Every table before it is labelled pilot.

**4.5 When the pause lifts.** On three conditions, all of which must hold:

1. R2 and R3 are fixed and epoch-aware across all four boundaries: 2026-11-06, 2026-12-04/07, and 2027-01-04 when it comes.
2. The display follows §4.4.
3. The hub has reviewed a dry-run build rendered from the state after the handover before anything is published.

**Recommendation: lift it with the live launch on 2027-01-04.** The dry run is done in the last week of December, on the state after the handover. The lift is not tied to 2026-12-07. December's single Operations lane is validation and the freeze. A dashboard showing books that are days old buys little. A further month's pause costs little after one month already. If R2, R3 and §4.4 land earlier and the dry run passes, the pause can lift at the end-of-day build after that review, and no sooner.

## 5. The Grok reading (due 2026-11-30)

**Descriptive. Not on the registered estimator and not event evidence** (`fingerprint_rotation_ruling_2026-11-22.md` §5). Each figure is a mean of daily means over the decision rows of each segment: 2026-11-06 to 2026-11-13 (6 sessions) and 2026-11-16 to 2026-11-20 (5 sessions).

| Arm | Reasoning tokens | Output tokens | Latency | Tokens per second | Decisions listed per response |
|---|---|---|---|---|---|
| Grok 4.20 | 4,228 → 5,675 (×1.34) | 496 → 676 (×1.36) | 61.4 → 61.5 s (×1.00) | 83 → 105 (×1.26) | 0.8 → 1.5 (×1.95) |
| Gemini 3.1 | 2,647 → 2,910 (×1.10) | 457 → 533 (×1.16) | 27.7 → 27.0 s (×0.97) | 116 → 127 (×1.10) | 1.0 → 1.0 |
| DeepSeek | 2,551 → 2,217 (×0.87) | 2,878 → 2,557 (×0.89) | 37.9 → 32.7 s (×0.86) | 152 → 154 (×1.01) | 0.2 → 0.0 |
| GPT-5.4 | — | 1,191 → 1,180 (×0.99) | 26.7 → 28.3 s (×1.06) | 44 → 42 (×0.94) | 4.5 → 4.0 |
| Sonnet 4.6 | — | 2,531 → 2,677 (×1.06) | 53.9 → 56.7 s (×1.05) | 46 → 47 (×1.01) | 8.3 → 7.8 |
| Opus 4.6 | — | 1,789 → 1,909 (×1.07) | 42.9 → 45.8 s (×1.07) | 41 → 42 (×1.00) | 6.4 → 6.2 |

**What it shows.**

1. **Grok's longer output coincides with its listing about twice as many decisions per response.** Its reasoning grew by about a third. Read on its own record, that is a model more active on its own book, not a different model.
2. **Its tokens per second rose with latency unchanged.** Gemini's throughput rose too, by less. Against Gemini that is a faster serving path, and it is compatible with an ordinary serving change.
3. **No other arm moved by more than about 15% on any metric.** DeepSeek, whose fingerprint changed on 2026-11-16, moved least on throughput.
4. **Grok's fingerprint was `fp_81c6f9bb90` throughout both segments.**

**What it cannot show.** Two segments of five and six sessions can show a step. They cannot show the absence of a change of model.

**For the Go/No-Go.** Nothing in this reading bears on `grok-4.20-0309-reasoning` as a registered fallback. Its identity in production rests on the model name in every response, under `IDENTITY_MISMATCH`, from the handover.
