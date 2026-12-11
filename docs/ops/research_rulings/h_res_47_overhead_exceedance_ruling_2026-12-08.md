# H-RES-47 — The 12-08 13:30 Overhead Exceedance

- **Status:** Research's ruling of 2026-12-08 on H-RES-47. It is issued after the exceedance is known. It changes no parameter and no estimator. It adds a cause check, a second reported figure and the registration's wording. It is folded into `tick_deadline_and_calibration_rulings_2026-11-21.md` §1, the Go/No-Go record, and the registration's statement of how D was built, at the December freeze. Zero markers.
- **Basis:** H-RES-47 as relayed: run 48131026625, cycle `20261208T183510Z`. Also `deadline_overhead_ruling_2026-11-22.md` §1 and §2.5, and `h_res_38_overhead_ruling_2026-12-04.md` §2.

## 1. What the tick shows

**On the registered construction, the tick exceeds the threshold:** 278.487 seconds re-measured, against 210.0. Operations reported it correctly under `h_res_38_overhead_ruling_2026-12-04.md` §2.3, and D stays at 810 under §2.5.

**On measured values it is at the threshold, not far over it.** With the push at its measured 7.0 seconds instead of the 75-second bound, the total is 202.1 + 1.39 + 0 + 7.0 = **210.49 seconds**. All of the 68.5-second excess comes from the push bound. Every other term is the measured value.

**What that means for the grid.** D's construction guarantees that a tick using every bound in full ends at least 60 seconds before the next slot: 810 + 720 + 210.0 = 1,740 seconds. On this tick's measured overhead, a worst case would have ended at 1,740.49 seconds, 59.5 seconds before the next slot. Even on the counted figure, the worst case would have run 8.5 seconds into the next slot, and the slot-identity guard's ten-minute start window absorbs that. In fact no bound was used: there were no venue orders and no stops. The job ended at 13:38:30 ET, and the next run was dispatched at 14:00:32 ET with nothing queued.

**So the construction held on this tick.** What the tick shows is that the shakedown's maximum, which D was built on, is not the tail of December's distribution. P and Q1 ran 1.8× and 2.4× their next highest values over the two sessions. A 4-day shakedown cannot be expected to sample a runner's worst hour.

## 2. What is wanted

1. **The cause, from the run's log.** The PI opens run 48131026625 and records each step's duration: checkout, Python set-up, dependency install, the market-data fetch, the model-free pre-model work, the decision-row writes, and commit and push.
   - **Why it matters.** "A slow runner or network" and "a slow market-data source" mean different things. The first is the platform's variance, which the margin exists for. The second is a dependency of the pipeline that could recur on volatile days, when overhead matters most.
   - **What gets recorded.** The record names whichever the log shows, and says "not determined" if the log does not separate them.
   - **When.** Within the month. The log is kept long enough for that, but the check should not wait for the freeze.
2. **Daily tracking.** Each daily summary carries the session's maximum P, N, Q1 and V, the maximum counted total and the maximum measured total, alongside the worst total Research asked for on 2026-12-04.
3. **A second reported figure, fixed now.** A validated tick whose **measured** total exceeds **270.0 seconds** goes to the hub on its own, whatever the counted total. At that point even the measured overhead leaves no margin: a tick using every bound would reach the next slot. Ticks between 210.0 and 270.0 measured are reported as now, under §2.3. This changes reporting only. It changes no parameter, and it does not alter what §2.5 says about D.
4. **D stays at 810, and it is not recomputed before Phase B on December's data.** The overhead ruling freezes D at the open of 2026-12-07. Lowering it now, after seeing an exceedance, would be a change made on the numbers. And the grid has not been at risk: the guarantee held on measured values, and the start window sits behind it. If December produces a measured total above 270.0 seconds, or ticks that queue or are withheld under the grid check's observed part, that goes to the Go/No-Go as a finding. Research then rules on it there, saying that the ruling follows the result.

## 3. The registration's statement

For the freeze, this text is added to the paragraph of `tick_deadline_and_calibration_rulings_2026-11-21.md` §1 that says how D was built:

> In the validation month, one tick (2026-12-08, 13:30 ET) exceeded the overhead D was built on: 278.5 seconds counted, with the log push at its 75-second bound, against 210.0, and 210.5 seconds measured. Its pre-model and commit terms were 1.8 and 2.4 times their next-highest values. No tick queued or was withheld, and D was not changed (`deadline_overhead_ruling_2026-11-22.md` §2.5).

After its second sentence, one of these is inserted, as §2 item 1 finds:

- "The run's log attributes the excess to the runner's set-up and network, not to the pipeline's own work."
- "The run's log attributes the excess to the market-data fetch."
- "The run's log does not separate the cause."

If December produces more such ticks, the text gives the count and the largest, not each one.
