# H-RES-146 — The Vendor Restored the Bars: the §5 Row Updated, and 12-22 Stays on the Vendor

- **Status:** Research's ruling of 2026-12-24 on H-RES-146. §2 replaces the unlanded row of `h_res_145_evening_cache_ruling_2026-12-23.md` (`87ad0ace…`) §2. That file is not edited. Zero markers.

## 1. 2026-12-22 stays on the vendor's bars

Confirmed. The rule that a session keeps its SIP bars applies only to a session that was filled, and none has been. The vendor is the primary source, and it now supplies the session.

**What Research checked,** in `data/market/daily/2026-12-24.json` on main at `d23be313c`, because the row Yahoo returned on 12-23 held the wrong day's open, high, low and volume:

- 30 sessions, 2026-11-11 to 2026-12-23, for 80 symbols.
- The 12-22 and 12-23 bars are distinct: one of 400 field values is equal, an open.
- SPY's 12-22 close, 728.70, is the benchmark value the books recorded that evening.

**Still needed:** Operations' comparison with SIP covered closes. It is extended to open, high, low and volume for 12-22 and 12-23, all 80 symbols, and recorded. A price field more than 0.25% from SIP comes to Research.

**The daily-frame gate:** one fallback session, 2026-12-23, 13 slots. A second still fails it. Today's first tick ran on the daily frame.

## 2. The rule is kept, and its row updated

The rule is still wanted. The outage lasted one session this time, and nothing showed in advance that it would. The rationale changes to say what happened. The change cell is the same, word for word. The row is dated 2026-12-24, because it now records events of that day. `amendment_2026-12-24_fill_edits.py` replaces every earlier fill script.

If any session is filled before this row lands, its last sentence on that point is no longer true and the row comes back to Research.

> | 2026-12-24 | Market-data window: a completed session that the primary vendor has not supplied by the first tick of a trading day may be filled in the 30-session daily frame from the venue's consolidated (SIP) daily bars, for all symbols or none, split-adjusted and not dividend-adjusted, for at most three sessions in one window. A filled session keeps its SIP bars while it is in the window, whatever the vendor later supplies. The filled frame passes the same validity check, and each fill is recorded in the day's cache, on the decision rows and in the ledger. A filled tick that passes the window check is a daily-frame tick; RQ1 is also reported without filled ticks. When a fill is not possible the tick uses the intraday fallback, whose treatment by research question is unchanged (`docs/registrations/market_data_window_ruling.md` §7). | Pre-tick, before any Phase B data exist. On 2026-12-23 the primary vendor lacked the 2026-12-22 bar for all 80 symbols, and all 13 ticks ran on the intraday fallback. The vendor restored the bar overnight, and the first tick of 2026-12-24 ran on the vendor's own daily bars. No session had been filled when this row was written. The rule is registered because such a gap, unfilled, would keep every tick on the fallback for as long as the session stayed in the 30-session window, and those ticks are excluded from RQ1. SIP is already the registered fallback for closing valuation. The acceptance test's thresholds were fixed before the author of the ruling had seen any comparison of the sources; the operator had by then compared 5 of the test's 29 sessions. The test passed on all 2,320 symbol-sessions, with a largest close difference of 0.022% (`h_res_142_missing_daily_bar_ruling_2026-12-23.md` §3.1, as corrected by `h_res_144_daily_fill_build_ruling_2026-12-23.md`, `h_res_145_evening_cache_ruling_2026-12-23.md` and `h_res_146_vendor_restored_ruling_2026-12-24.md`). No estimand, test, threshold or family membership changes. |

## 3. What this leaves in place

- **The standing build** lands on 2026-12-27 as planned, with its fill step idle until a session is missing.
- **The evening cache job** runs as ruled, with no filled session to carry.
- **The nightly check** that each valuation used that day's bar continues.
