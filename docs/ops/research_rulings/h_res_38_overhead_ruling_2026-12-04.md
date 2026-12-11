# H-RES-38 — D at 810 Confirmed, and the December Overhead Check

- **Status:** Research's ruling of 2026-12-04 on H-RES-38. §1 applies `h_res_35_rulings_2026-12-04.md` §1.1 to the measurements Operations reported. §2 fixes how the check of `deadline_overhead_ruling_2026-11-22.md` §2.5 is run in the validation month, before any validated tick. It is folded into `tick_deadline_and_calibration_rulings_2026-11-21.md` §1 and `cohort_refresh_ruling.md` §5 at the December freeze. Zero markers.
- **Basis:** H-RES-38 as relayed. The source files are `venue_overhead.json` (sha256 beginning `3d573812`, ending `618c`) and `push_times.json` (beginning `1dd9cf0e`, ending `9dca`). Both come with the freeze material and have not yet been read by Research.

## 1. D stays at 810

**Under `h_res_35_rulings_2026-12-04.md` §1.1 item 3, D stays at 810.** The worst tick, `20261201T173408Z`, totals 209.973 seconds: O 122.826, plus V 0.206, plus S 11.941, plus the push at its bound of 75. That is under 210.0, and 1,020 − 209.973 = 810.027 rounds down to 810. The terms were added tick by tick, as the ruling requires. Neither V's maximum of 1.4 seconds nor S's maximum of 19.9 seconds was added to another tick's O.

**The margin is 0.027 seconds, and it rests on inputs that overstate.** S is an upper bound. It contains fill waits, which the fill bound already covers, and in-thread work that N already counts. On that tick the orders filled within 2 ms. The push is taken at 75 seconds, against a measured maximum of 5 seconds over all 50 shakedown pushes. D is therefore conservative, not marginal. The true overhead on the worst tick is at least 70 seconds below the figure. The thin margin is a property of the bounds, not of the grid.

**The push bound stays at 75 seconds.** The ruling replaces it only with a larger measured value, and none occurred.

**The tool's defect does not reach the maximum.** The 13 ticks of 11-06 that it omitted peak at 61.3 seconds, half of 122.8. The shakedown's 49 venue ticks agree with the calendar: 13 slots × 4 days, less the 3 missed on 12-03. So the bare-date defect did not truncate the shakedown's end. Research recomputes at the freeze from the corrected summary, not from `bcfc794a…`.

## 2. The overhead check in December

`deadline_overhead_ruling_2026-11-22.md` §2.5 sends to the hub any validated-session tick whose overhead exceeds the figure D was built on. With the bounds this tight, that check needs its terms fixed now. Otherwise the first tick with a slow fill would read as a breach.

1. **The threshold is 210.0 seconds.** That is the largest total at which D is 810, so a tick above it is one that would have lowered D.
2. **Each validated tick is computed by the same construction as §1:** O from the books off the barrier, plus V, plus S as the upper bound, plus the push at 75 seconds, or the measured push if it is longer. In December the books off the barrier are the snapshots and DeepSeek.
3. **A tick above 210.0 seconds is re-measured before it is reported.** S is split into its parts: the stop sweep and order submission, which count, and polling and fill waits, which do not. In-thread work N already holds is removed.
   - **If the re-measured total still exceeds 210.0 seconds,** the tick goes to the hub under the observed part of the check, as §2.5 provides.
   - **If it does not,** the tick is logged with both totals and is not reported as a breach.
4. **A measured push above 75 seconds goes to the hub on its own,** whatever the total.
5. **D is not changed in the validation month** (§2.5). What this check finds goes into the Go/No-Go record and into the registration's statement of how D was built.

The observed part of the grid check, that no tick is queued behind its predecessor or withheld because of it (`tick_deadline_and_calibration_rulings_2026-11-21.md` §1.4 item 2), is unchanged. It is the test that matters. This overhead check is its early warning.
