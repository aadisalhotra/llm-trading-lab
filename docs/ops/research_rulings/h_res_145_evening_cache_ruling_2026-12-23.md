# H-RES-145 — Building the Next Session's Cache the Evening Before, and a More Exact §5 Row

- **Status:** Research's ruling of 2026-12-23 on H-RES-145. §1 replaces `h_res_144_daily_fill_build_ruling_2026-12-23.md` (`f3c923fe…`) §1 condition 3. §2 replaces the row in its §5, which has not landed. That file is not edited. Zero markers.

## 1. The evening build is allowed, with a manual build as backup

The nightly job may build and commit the next NYSE session's cache on the evening before. It serves the purpose better than a build before the open: a failure shows hours earlier, and the vendor's newest bar is captured while it is there. Yahoo served 2026-12-22's closes that evening and had lost the bar by the next morning. Conditions:

1. **It runs after the day's end-of-day pass,** with the build's own code, validity check and 0.1% guard.
2. **It fills only a session that is already filled.** Through February that is 2026-12-22. If a session is newly missing that evening, the job writes no cache and alerts. The vendor is tried again the next morning by hand, and only then is the session filled. The registered rule fills a session the vendor "has not supplied by the first tick", and an evening is too early to say that.
3. **The backup has a time.** If no valid cache for the next session is on main by 22:00 ET, a person builds it with the same code, on main before 09:00 ET. The job's trigger is not relied on alone.
4. **It covers the sessions of 2026-12-28 to 12-31.** The build lands on 2026-12-27, so 12-28's cache is built after that landing.
5. **From 2027-01-04 it may stay as the normal route,** with the first-tick build used when no cache is present. Choose one arrangement before then and keep it.

## 2. The §5 row, corrected before landing

The row said the acceptance test "was fixed before the sources' comparison was seen". Research had seen none, but Operations had compared 5 of the test's 29 sessions (2026-12-15 to 12-21) before the ruling reached it. The row now says so. Nothing else in it changes. `amendment_2026-12-23_fill_edits_rev3.py` replaces rev2, which is not to be used.

> | 2026-12-23 | Market-data window: a completed session that the primary vendor has not supplied by the first tick of a trading day may be filled in the 30-session daily frame from the venue's consolidated (SIP) daily bars, for all symbols or none, split-adjusted and not dividend-adjusted, for at most three sessions in one window. A filled session keeps its SIP bars while it is in the window, whatever the vendor later supplies. The filled frame passes the same validity check, and each fill is recorded in the day's cache, on the decision rows and in the ledger. A filled tick that passes the window check is a daily-frame tick; RQ1 is also reported without filled ticks. When a fill is not possible the tick uses the intraday fallback, whose treatment by research question is unchanged (`docs/registrations/market_data_window_ruling.md` §7). | Pre-tick, before any Phase B data exist. The primary vendor lacked the 2026-12-22 bar for all 80 symbols on 2026-12-23; unfilled, it would put every tick on the fallback through 2027-02-05 and remove 24 Phase B sessions from RQ1. SIP is already the registered fallback for closing valuation. The acceptance test's thresholds were fixed before the author of the ruling had seen any comparison of the sources; the operator had by then compared 5 of the test's 29 sessions (`h_res_142_missing_daily_bar_ruling_2026-12-23.md` §3.1, as corrected by `h_res_144_daily_fill_build_ruling_2026-12-23.md` and `h_res_145_evening_cache_ruling_2026-12-23.md`). No estimand, test, threshold or family membership changes. |
