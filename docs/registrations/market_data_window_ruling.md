# The Market Data the Models See — Session-Only Through the Pilot, Daily History Restored Before Phase B

- **Artifact:** `docs/registrations/market_data_window_ruling.md` — governing text. Routes via the hub; nothing here pushes without sign-off. Zero markers.
- **Ruled:** 2026-11-20 (Research), following the hub's ruling on the chart that day. Ratified by the hub on 2026-11-21 with two corrections, and overtaken the same day by the hub's decision to restore daily history.
- **Rev. 2, 2026-11-21.** Replaces `e44f7fe1…` (6,119 B). The first issue said the chart's overlay was a running mean; no overlay was drawn (§1). "Whole record" is replaced by a dated record (§2). The first issue's ruling that the configuration is disclosed and unchanged is superseded by the hub's decision (§4). §5 to §8 are new: the class of the restoration, the validation gate, fallback ticks, and what the pilot's estimates are worth after it.
- **Basis:** code at origin `1abb146d`; full commit history; decision logs on origin through 2026-11-20.

## 1. What a trading tick was given, from 2026-04-09 to the daily-history boundary

On every intraday tick the pipeline fetched each ticker's bars for the current session only (`src/pipeline.py:1159`; `src/data/market_data.py:212`, `period="1d"`). On 30-minute bars that frame holds one bar at the first tick of the day and up to thirteen by the close. Both things a model is shown were built from it.

**The text block** (`src/prompt_builder.py:166–183`) heads its columns `1D%`, `5D%`, `30D%`, `30D_HI`, `30D_LO` and `AVG_VOL`. What it computed:

| Column as labelled | What the number was |
|---|---|
| `1D%` | change from the previous 30-minute bar |
| `5D%` | change over five 30-minute bars; zero until the sixth bar of the session |
| `30D%` | change since the session's first bar |
| `30D_HI`, `30D_LO` | the session's high and low so far |
| `AVG_VOL` | mean volume per 30-minute bar this session |

**The chart**, sent to five arms, drew the same bars (`src/charts/chart_images.py:65` trims to 30, which never bound). The prompt says each panel shows "the last 30 trading bars" with "a 20-period SMA overlay" (`src/prompt_builder.py:816–817`). It was at most thirteen bars, and no overlay was drawn: the code draws it only when there are at least 20 bars (`chart_images.py:96`; the window is set at `:44`).

**No model was given any price history from before the day's open.** What each knew of earlier days came from its own holdings and cost basis, its memory of its own decisions, and the news.

## 2. The record, dated

| When (ET) | Commit | What changed |
|---|---|---|
| 2026-04-08 21:36 | `c2d08fcd` | Initial commit. The column headings are written for a daily fetch of 30 bars (`data.lookback_days: 30`). |
| 2026-04-09 06:39, 06:43 | `8ee4b66b`, `cd53b8d1` | The intraday fetch is added and trading ticks are moved to it, on 15-minute bars. `cd53b8d1` also adds the chart and its sentence. The headings are not changed. |
| 2026-04-10 19:11 | `d2e862ca` | The end-of-day pass stops trading. |
| 2026-04-14 16:41 | `e28a40a4` | Bars and cadence move from 15 to 30 minutes, from the 2026-04-15 session. |
| 2026-10-30 21:46 | `050121a5` | The golden fixture is written. It renders the prompt from 30 business-day bars (`src/logging/prompt_golden_fixture.py:102`). |

Three things follow.

1. **Every trading tick inside a session since 2026-04-09 was session-only.** On the four sessions of 15-minute bars (2026-04-09 to 2026-04-14) a session held up to 26 bars, and the overlay appeared from the twentieth. From 2026-04-15 it never appeared. This rests on the code path at each commit. No decision row records the window, so it cannot be confirmed row by row.
2. **Calls on a daily frame exist, all outside a session and all on 2026-04-09 and 2026-04-10.** Three end-of-day passes: 2026-04-09 23:29 UTC (6 rows, inputs hash `04df3b72…`), 2026-04-10 21:23 and 23:09 UTC (12 rows, `562f8539…`). And five trial runs before the first open: 25 rows at 02:43, 03:04, 03:10, 03:28 and 11:05 UTC on 2026-04-09 (`07c7dcc1…`).
3. **The trial runs belong to the record and to no estimand.** They are committed rows and are not removed. They fall in the launch window of 2026-04-09 to 2026-04-22, which is registered as non-estimable. Any execution they produced stays in the books' history like every other execution of that window. The clean pilot window, from 2026-04-23, is session-only on 30-minute bars.

Research dated this from history. It agrees with Operations' dating as the hub relayed it and adds the 15-minute detail. Operations' answer governs where the two differ.

## 3. What the session-only frame means for the pilot

1. **The labels were false at every tick.** A model that read `30D%` as a thirty-day return was reading the move since that morning's open.
2. **What a model saw depended on the tick.** At the first tick there was one bar, so all three change columns read 0.00 for every ticker and the chart was one candle per panel.
3. **The models noticed.** A text search of Claude Sonnet's November reasoning finds it remarking on the all-zero data on 9 of its 14 first-tick records, for example on 2026-11-03: "All tickers show 0% 1D/5D/30D changes in the data, suggesting we're at the start of a new session with yesterday's close as reference." The inference is wrong; the reference was the same bar. The search counts mentions and classifies nothing. It found two for Opus, one for GPT and none for the other three.
4. **Every arm was given the same text.** The pilot's cross-model comparisons are comparisons under identical inputs.
5. **RQ1.** Pilot agreement at the first tick is agreement among models that had each been shown zeros for every ticker.
6. **RQ4 and any reading of momentum or reversal.** The factor regressions measure what the portfolios did and stand as measurements. A reading that a model "responded to" a 30-day move is not available for the pilot.

## 4. The hub's decision of 2026-11-21, recorded

Daily history is restored to the frame behind the prompt. No prompt string changes. The decision that Phase B would run with the labels as deployed is withdrawn. The hub's build rulings:

1. **Frame.** For each ticker, the 30 most recent completed daily bars and the current session's bar to date: 31 bars. `30D_HI`, `30D_LO` and `AVG_VOL` are over all 31.
2. **The screening call** is given the same frame.
3. **Hashes.** `data_inputs_hash` hashes the prompt frame. A new `execution_frame_hash` hashes the intraday frame that execution reads.
4. **Fallback.** If the daily frame cannot be assembled, the whole tick uses the intraday frame, for every ticker and every arm, and its rows carry `prompt_frame: "intraday_fallback"`.
5. **Boundary.** Ledger entry `daily_history_restoration`.

With a 31-bar frame the existing code computes every column as its heading says, without a change to the prompt builder: `1D%` against the previous session's close, `5D%` against the close five sessions back, `30D%` against the close thirty back.

## 5. Ruling (a) — a restoration of the specified input, and a boundary

**It is a restoration.** The evidence, and how far each piece goes:

1. **The column headings** name days and were written for a daily fetch of 30 bars. This is the strongest item.
2. **The swap was an oversight.** The intraday fetch returns the daily fetch's shape so that consumers need not branch: "they always read the latest Close from the last row" (`market_data.py:196–199`, in the April commit). That is true of the price. Nothing in that commit or after it considers the windows the text block computes.
3. **The chart sentence is weaker evidence than it looks.** It was written in the commit that moved trading ticks to intraday bars, and it says "bars", not days. It was true on the end-of-day pass only. It shows what the prompt promises. It does not show an April design for a daily chart.
4. **The golden fixture** dates from 2026-10-30. It shows what the prompt builder was understood to take seven months later, and it explains why the rendered-prompt check never caught the defect: the fixture does not go through the fetch.

**It restores a specified input, not a registered one.** No registered text stated the window before 2026-11-20. Research searched the five deposit documents on origin for a lookback, a 30-day window, daily bars or price history and found none. The first registered statement of the window is the one in this deposit.

**It is not the April frame bar for bar.** The April fetch kept 30 rows, so `30D%` spanned 29 sessions. The hub's 31 make the headings exact.

**Class.**

1. **Not a new treatment.** No research question, estimator, threshold or decision rule changes. The prompt strings and the prompt version are unchanged, and the golden hash must not move.
2. **Not executor-class, on one condition.** The change alters what a model is told. It does not alter the order a given decision produces, provided execution, valuation, stops and the price-validity guard read the intraday frame exactly as now. If the change alters the frame those read, it is executor-class, and no executor-class budget remains.
3. **An input-frame boundary, with the standing of a prompt-regime boundary.** It changes the numbers in every row of every call for every arm, and no tick inside a session has run on it. Every behavioural series of every arm is segmented at it. The confirmatory window lies wholly after it.

**Consistency with earlier rulings.** On 2026-11-14 Research ruled that forcing reasoning on was inadmissible before 2026-12-01 because it changed every call inside the validation month. This changes every call too. The difference is that the status quo was sound then and is not now. There are three options, and none leaves both the calls and the truth of the prompt alone: keep the labels and tell every model something false at every tick of the confirmatory year; correct the labels, which is a prompt change to every call; or restore the data. The 15-session rule (S1) and the cohort pin of 2026-11-08 protect the live path and the identity, completeness and schema clocks. Model, adapter, request shape and venue path are unchanged, so those clocks do not reset, if isolation holds.

**What the classification does not cover.** Behaviour on the restored frame has no validation behind it and will have at most a few sessions. And November now carries the venue cutover, the output-budget change and this one, against the project's rule of one major change a month. That is accepted knowingly; its cost is stated in §6.

## 6. Ruling (b) — the validation gate

**Before it lands. Demonstrations, off the validation record.**

1. **Golden hash unchanged.**
2. **Isolation replay.** Over at least one completed past session, at all thirteen tick positions, the new code run on the recorded decisions produces the same price map, the same stop evaluations and the same orders as the record.
3. **Truth replay.** Over the same session, every column for every ticker equals an independent computation from daily closes under the definitions of §4. `CLOSE` equals the execution frame's last price. The first tick's `1D%` is not zero across the board. The chart shows 30 bars and the overlay.
4. **Record.** Within a tick, every arm's rows for the screening and the trading call share one `data_inputs_hash`. Each row carries `execution_frame_hash`, `prompt_frame`, and the window: bar interval, bar count, and the first and last bar dates.
5. **Induced fallback.** Daily history withheld for one ticker puts the whole tick on the intraday frame for every ticker and arm, flags every row and raises an alert.
6. **Calendar.** The replay includes a session that follows a weekend or a holiday, and the last completed bar is the previous NYSE session.

**Live, read at the Go/No-Go.**

1. **Window check.** Every decision row from the boundary passes it for every ticker: 31 bars, and the last completed bar is the previous NYSE session. Friday 2026-11-27 follows a closure and closes early, and Monday 2026-11-30 follows both. The week tests the calendar logic on its own.
2. **Fallback ticks: none, or each explained** by a cause outside the pipeline, with the provider's response as evidence. A fallback caused by the pipeline's own code is a defect, and the gate is not met until it is fixed and the demonstrations are repeated. Fallback ticks in two or more sessions mean the path is not reliable enough to register.
3. **The standing gates hold** over these ticks for every venue book: completeness and parse. Time from fetch to last decision is reported before and after, because the tick now assembles a second frame for the 79-symbol universe.
4. **Minimum: three full regular sessions** on the daily frame, completed before the Go/No-Go is taken.

**Landing.** Sunday night gives Monday, Tuesday, Wednesday, Friday's half session and Monday: about 59 ticks per book if the Go/No-Go follows Monday's close, about 46 if it does not. The last admissible landing is before Tuesday 2026-11-24's open, and then only if the Go/No-Go follows Monday 2026-11-30's close. It does not land with a demonstration outstanding in order to make a date.

**The cost of sharing Monday's first cycle with the budget change.** Condition 3 of `output_budget_equalization_ruling.md` §2 compares output-token distributions before and after the budget boundary to check that a naturally ending call is unaffected. If both changes take effect at the same cycle, that comparison cannot separate them. It is still reported, as a joint check. What remains specific to the budget is the flags: `decision_truncated` and the finish reasons. Landing after Monday's close would give the budget change one session alone and cost the restoration one session. Research's view is that the restoration needs the session more.

**If the gate is not met at the Go/No-Go,** the restoration is withdrawn, which is a boundary of its own, and the confirmatory phase begins on the session-only frame, disclosed as in §1 to §3. That is the only configuration with a validated record. The amendment log records which frame the confirmatory phase runs on, before its first tick. The alternative, moving the Phase B date, is the hub's.

**What the gate buys and what it does not.** It can show that the pipeline delivers what the headings say and that nothing breaks. It cannot show how the models behave on information they have not been given before. The confirmatory phase begins on an input frame with no pilot behind it.

## 7. Fallback ticks, and what counts as a daily-frame tick

1. **Classification follows the record, not the flag.** A tick from the boundary on is a daily-frame tick if every decision row carries the daily frame and passes the window check of §6. Any other tick is a fallback tick, whether or not the pipeline flagged it.
2. **A fallback tick trades.** Every arm receives the same inputs within it, so the identical-inputs rule holds.
3. **RQ1:** the tick is excluded for every arm. A fallback at the first tick would bring back agreement among models shown zeros. If any occur, RQ1 is also reported with them included.
4. **RQ6:** a fallback tick is not in the eligible pool. The pool is limited to the input frame registered for the confirmatory phase.
5. **Executions are real.** They stay in every execution-replay population: book conservation, RQ2, RQ3's closed trades, RQ4, RQ5.
6. **RQ3:** confidences stated on a fallback tick stay, flagged, and calibration is reported with and without them.
7. **Completeness:** the predicate is unchanged, because a response was received. The month's fallback count is reported beside it.
8. **Reporting.** Every fallback tick is listed in the month's data-integrity section with its cause. Three or more in a calendar month go to the hub as an incident.
9. **A mixed frame** inside one prompt is excluded by the hub's all-or-nothing rule. If one occurs, the tick is not estimable for any decision-level question.

## 8. The pilot's estimates after the restoration

1. **Every pilot behavioural figure was produced on the session-only frame.** That is stated wherever one is reported.
2. **No pilot magnitude is carried forward** as an expected confirmatory effect size or as an input to power. The pre-registration says the pilot gives power estimates. That describes the pilot's purpose and stands; an estimate of power drawn from the pilot is an estimate for a different input frame.
3. **Nothing registered is recomputed.** Research searched the deposit documents for power and effect size and found only those general statements. It found no sample size, threshold or stopping rule computed from a pilot magnitude.
4. **RQ1's prediction stays** and is tested on the live data. The pilot's excess agreement of about +0.015 to +0.019 is not the expected confirmatory value. The direction of any difference is not predicted: shared multi-day signals could raise agreement, and the end of the all-zero first tick could move it either way.
5. **What the pilot still validates:** the pipeline, the definitions and the estimators, on real data. Pilot-to-live differences were already not attributable, because capital and venue also differ.

## 9. Residual gaps between the labels and the restored frame

The column headings become exact. Four smaller points remain and are stated here as part of the definitions.

1. **The overlay** is computed on the 30 bars shown, with no minimum (`chart_images.py:97`). Its first 19 points average fewer than 20 bars. It is a 20-period mean from the twentieth bar.
2. **The chart panel's title** gives the change across the 30 bars shown, which is 29 sessions. The text's `30D%` for the same ticker spans 30. The two numbers differ.
3. **`AVG_VOL`** includes the current session's partial volume, so it understates mean daily volume, most at the first tick (by up to one part in 31).
4. **Adjustment.** The existing daily fetch takes the provider's close unadjusted by the library (`market_data.py:57`, `auto_adjust=False`). Research understands that close to be adjusted for splits and not for dividends, so the changes are price changes and an ex-dividend drop shows as a move. Both points, and that a split is re-based in the history on its ex-date, are to be shown from the replay and are not assumed.

## 10. Registered texts this changes

In the companion splice: the information-set paragraph of `docs/METHODOLOGY.md`; in `docs/PRE_REGISTRATION.md`, the market-data paragraph of §3.9, the eligible pool in RQ6's Parameters, and two rows of the amendment log. The texts name the boundary by its ledger entry and state no date for it. `rq6_harness_and_call_input_retention_ruling.md` and `api_configuration_verification.md` are re-issued for tense. The chart image's size was measured on the session-only frame; Operations re-measures it on the daily frame.

## Provenance

- 2026-04-08 to 2026-04-14: as dated in §2.
- 2026-11-19: Research described the chart as 30 bars and the text block as 1-day, 5-day and 30-day figures, reading the labels.
- 2026-11-20: Operations rendered a production chart and found thirteen bars. The hub traced it to the one-session fetch and ruled disclosure without change. Research read the text block against the same fetch and found its columns computed on the same bars.
- 2026-11-21: the hub corrected Research's statement about the overlay and asked for the record to be dated. Operations dated it; Research dated it independently from full history. The hub decided to restore daily history, made the build rulings of §4 and withdrew the decision to run Phase B with the labels as deployed. Research ruled §5 to §9.
