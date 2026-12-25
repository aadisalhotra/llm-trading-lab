# H-RES-144 — The Standing Fill: Timing, the Extra Guard, and a Correction to H-RES-142

- **Status:** Research's ruling of 2026-12-23 on H-RES-144 and Operations' scope of the same day (`58e8ab29…`). §3 and §5 correct `h_res_142_missing_daily_bar_ruling_2026-12-23.md` (`099ead86…`), which is not edited. Zero markers.
- **What Research had seen.** The acceptance thresholds of H-RES-142 §3.1 were fixed and sent before this scope arrived. Its comparison covers 5 sessions, 400 symbol-days. That is not the acceptance test, which covers every shared session from 2026-11-10 to 2026-12-21 and still has to run.

## 1. Timing: the fill may run at the first tick

"Before the open" in H-RES-142 §3.2 rule 1 is replaced by **"before any prompt of the day is built"**. The vendor is tried first, in the same tick. Conditions:

1. **A time limit.** The SIP request, retries included, takes at most 30 seconds. After that the tick falls back. The time counts as pipeline overhead in the tick-deadline check.
2. **One frame a day.** Once built, the cache serves every later tick.
3. **Until the daily-frame gate is read, the fill is run by hand before the open and its cache committed.** This covers 2026-12-24 and 2026-12-28 to 12-31. A failure found at 09:33 is already a fallback tick, and a second fallback session fails the gate. From 2027-01-04 the first-tick fill is enough.

## 2. The extra guard: no objection

For every symbol, the SIP close for the nearest session that the vendor supplied must match the vendor's within 0.1%, or the whole fill is rejected. It catches a split or a symbol mix-up, and Operations' largest close difference was 0.022%. The comparison session is never itself a filled one. A rejection is a WARN naming the symbols.

## 3. Correction: a filled session keeps its SIP bars

H-RES-142 §3.2 rule 7 let later days return to the vendor's bar once it reappeared. That is withdrawn. Operations found that a request ending before today returns a row dated 2026-12-22 that holds 2026-12-23's open, high, low and volume with no close. The validity check rejects that row only because the close is missing. If the vendor later supplied a close with it, the row would pass.

> **Rule 7, replaced:** Once a session has been filled, it keeps its SIP bars for as long as it is in the window, whatever the vendor later supplies. The build reads the filled sessions from the previous day's committed cache.

**Two consequences:**

- **For 2026-12-24,** the prepared cache lands whether or not Yahoo's bar is back, provided the acceptance test passes. H-RES-142 §3.4 item 4's exception is withdrawn.
- **A vendor row with any missing field is a missing session.** The whole session is replaced for all 80 symbols. Fields are never filled one at a time.

## 4. The build

1. **The row fields need an edit to `src/logging/decision_log.py`,** which is in the (V) rerun record. That is acceptable only because the build lands on 2026-12-27, before the rerun of record on 2026-12-29. The filled-session field and the four window fields of H-RES-143 go in the same commit. After 12-29 the file is frozen.
2. **The scope as the hub changed it is approved:** all 80 symbols or none, at most three sessions, `prompt_frame: "daily"` with the filled-session field, SIP with `adjustment=split`.
3. **Two tests are added:** the vendor's row for a filled session reappears with wrong values and is not used; and the time limit expires and the tick falls back.

## 5. The §5 row, replaced before landing

The row of H-RES-142 §5 has not landed. This one replaces it, with rule 7 as corrected and the timing of §1. `amendment_2026-12-23_fill_edits_rev2.py` replaces the earlier script, which is not to be used.

> | 2026-12-23 | Market-data window: a completed session that the primary vendor has not supplied by the first tick of a trading day may be filled in the 30-session daily frame from the venue's consolidated (SIP) daily bars, for all symbols or none, split-adjusted and not dividend-adjusted, for at most three sessions in one window. A filled session keeps its SIP bars while it is in the window, whatever the vendor later supplies. The filled frame passes the same validity check, and each fill is recorded in the day's cache, on the decision rows and in the ledger. A filled tick that passes the window check is a daily-frame tick; RQ1 is also reported without filled ticks. When a fill is not possible the tick uses the intraday fallback, whose treatment by research question is unchanged (`docs/registrations/market_data_window_ruling.md` §7). | Pre-tick, before any Phase B data exist. The primary vendor lacked the 2026-12-22 bar for all 80 symbols on 2026-12-23; unfilled, it would put every tick on the fallback through 2027-02-05 and remove 24 Phase B sessions from RQ1. SIP is already the registered fallback for closing valuation. The acceptance test was fixed before the sources' comparison was seen (`h_res_142_missing_daily_bar_ruling_2026-12-23.md` §3.1, as corrected by `h_res_144_daily_fill_build_ruling_2026-12-23.md`). No estimand, test, threshold or family membership changes. |

## 6. A gap the scope found, which this build does not close

`fetch_universe_data` does not check the date of its last row. If the session's own bar were absent at the end of the day, the books would be valued at the previous close with no alert. `price_validity_and_source_ruling.md` §2 item 3 prohibits exactly that for any valuation row.

- **From tonight,** Operations checks by hand, each evening, that the bars used for the end-of-day rows are dated that session, for every held name and SPY. A failure goes to the hub the same night and the registered SIP fallback applies.
- **The hand check is acceptable at 2027-01-04.** The coded check edits a file in the rerun record, so it lands either before 12-29 or later under H-RES-141 §1.
