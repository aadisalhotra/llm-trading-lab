# H-RES-142 — The Missing 2026-12-22 Daily Bar: Validated Sessions, Fallback Ticks, and a Second Source

- **Status:** Research's ruling of 2026-12-23 on H-RES-142. §1 and §2 apply registered rules. §3 is a new rule, set before Research has seen Operations' source comparison, and needs a row in the pre-registration's §5 (given in §5 below). Zero markers.
- **Basis:**
  - `docs/registrations/market_data_window_ruling.md` ("the window ruling"), §4 item 4, §6 and §7, incorporated by PRE §3.11;
  - `docs/registrations/price_validity_and_source_ruling.md` §2;
  - `docs/registrations/cohort_refresh_ruling.md` §3 and §4; `h_res_24_rulings_2026-11-30.md` §3.2;
  - `src/data/prompt_frame.py` and the decision rows on main at `9dfeb86a3`.
- **Facts read by Research.** From 2026-11-23 to 2026-12-22 every decision row is on the daily frame. On 2026-12-23, ten slots from 09:30 to 14:00 ET, 110 rows, are on the fallback. The recorded reason is 80 symbols ending at 2026-12-21.

## 1. Today's session

1. **It counts as a validated session for the target arms** once at least 11 of its 13 slots have run. The test is that slots ran on the venue path at the frozen caps and timeout. The fallback is part of the registered configuration, and every arm received the same inputs.
2. **It counts toward the fallbacks' December gates.** The completeness predicate is unchanged on a fallback tick (window ruling §7 item 7). Book integrity and identity do not depend on the frame.

## 2. The daily frame's own gate is open, and tomorrow decides it

The window ruling §6 sets live conditions for the daily frame, "read at the Go/No-Go", and PRE's row of 2026-11-21 repeats that the restoration is conditional on them. Research finds no record that they have been read. Condition 2 says:

> Fallback ticks: none, or each explained by a cause outside the pipeline, with the provider's response as evidence. … Fallback ticks in two or more sessions mean the path is not reliable enough to register.

- **Today is the first session.** Its cause is outside the pipeline. Operations keeps the provider's response as evidence.
- **A second session with any fallback tick before the Go/No-Go fails the gate as written.** The registered consequence is that Phase B begins on the session-only frame. The missing bar is in tomorrow's window too, so without a repair before the open of 2026-12-24 that is what happens.
- **Research does not relax the threshold after the event.** If a second session occurs, it comes to Research as a proposed amendment, before 2027-01-04, with this history stated.
- **A session on a repaired frame that passes the window check is not a fallback session.** The condition measures whether the path delivers the frame.

## 3. Filling a missing completed session from a second source

**Yes, from the venue's consolidated (SIP) daily bars, and from no other source.** They are already the registered fallback for closing valuation. Bars aggregated from Yahoo's intraday data are not used: they are not a daily bar with an official close, and they come from the vendor that failed.

### 3.1 Acceptance test, fixed now

Over the sessions both sources have in the current window (2026-11-10 to 2026-12-21), for all 80 symbols:

- **Close:** within 0.05% in at least 99% of symbol-sessions, and none beyond 0.25%.
- **High and low:** each within 0.25% in at least 95% of symbol-sessions.
- **Volume:** reported, not a gate. One bar of 31 that is 25% off moves `AVG_VOL` by under 1%.

If it fails, there is no fill, and it comes back to Research. The thresholds are not adjusted to the result.

### 3.2 Rules

1. **The vendor first.** The fill runs before the open, only after the vendor has been retried that morning and still lacks the session.
2. **One session, one source.** The filled session comes from SIP for all 80 symbols, even if the vendor has some of them. All or nothing: any gap leaves the tick on the fallback.
3. **Completed sessions only,** never the current day's partial bar.
4. **The same basis as the vendor's close:** adjusted for splits and not for dividends. If a symbol splits while the filled session is in the window, its bar is requested again on the new basis.
5. **At most three filled sessions in one window.** Beyond that the fallback applies and it goes to the hub as an incident.
6. **The filled frame passes the existing validity check unchanged.**
7. **If the vendor later supplies the session, later days' frames use the vendor's bar.** A day's frame never changes once built; its committed cache is the record. No published series is involved, so the no-swap rule for valuation rows is not engaged.
8. **The record.** The day's cache file and every decision row name the filled sessions and their source. Each fill has a ledger entry and is listed in the month's data-integrity section.

### 3.3 How filled ticks are analysed

A filled tick that passes the window check (31 bars, the last completed bar being the previous session) is a **daily-frame tick** under the window ruling §7 item 1. It is in RQ1 and in RQ6's eligible pool. RQ1 is also reported without filled ticks.

### 3.4 For the open of 2026-12-24

The pipeline reads a valid committed cache before it fetches, so tomorrow needs no code change:

1. The acceptance test passes tonight and is recorded.
2. Operations builds `data/market/daily/2026-12-24.json` with the pipeline's own writer and validity check: 2026-12-22 from SIP, every other session from the vendor. If the vendor lacks 2026-12-23 as well, that session comes from SIP too.
3. The file's `source` field names the filled session. Tomorrow's rows cannot carry the new field, so the ledger entry carries it.
4. It lands outside market hours on the hub's sign-off, before 09:30 ET. If the vendor's bar is back in the morning, the file is not needed.

The standing build follows, with the row field and an induced-failure test showing that a failed fill still falls back. It lands before the 12-29 cutoff, preferably before the open of 2026-12-28. `src/data/prompt_frame.py` is not among the files the (V) rerun loads, so editing it does not by itself void that rerun.

## 4. Fallback ticks in Phase B, by RQ (registered; window ruling §7)

| RQ | Fallback ticks |
|---|---|
| RQ1 | Excluded for every arm; also reported with them included |
| RQ2 | Kept: executions are real |
| RQ3 | Kept. Closed trades stay; confidences stated on a fallback tick are flagged, and calibration is reported with and without them |
| RQ4 | Kept |
| RQ5 | Kept |
| RQ6 | Not in the eligible pool |
| Completeness | Unchanged; the month's fallback count is reported beside it |

Every fallback tick is listed in the month's data-integrity section with its cause. Three or more in a calendar month are an incident to the hub, which December has passed. These rules are deposited, so they need no row.

**The cost of doing nothing.** Without a fill, 2026-12-22 stays in the window through 2027-02-05. That would take 24 Phase B sessions, about a tenth of the confirmatory window, out of RQ1.

## 5. The §5 row

The deposit names no second source for the model-facing frame, and the fill changes what the models are shown. It is registered before the first tick and goes in Part A of the OSF update. It lands after the fee row, by `amendment_2026-12-23_fill_edits.py`, once the acceptance test has passed. If the test fails, it does not land.

> | 2026-12-23 | Market-data window: a completed session that the primary vendor has not supplied by the morning of a trading day may be filled in the 30-session daily frame from the venue's consolidated (SIP) daily bars, for all symbols or none, split-adjusted and not dividend-adjusted, for at most three sessions in one window. The filled frame passes the same validity check, and each fill is recorded in the day's cache, on the decision rows and in the ledger. A filled tick that passes the window check is a daily-frame tick; RQ1 is also reported without filled ticks. When a fill is not possible the tick uses the intraday fallback, whose treatment by research question is unchanged (`docs/registrations/market_data_window_ruling.md` §7). | Pre-tick, before any Phase B data exist. The primary vendor lacked the 2026-12-22 bar for all 80 symbols on 2026-12-23; unfilled, it would put every tick on the fallback through 2027-02-05 and remove 24 Phase B sessions from RQ1. SIP is already the registered fallback for closing valuation. The acceptance test was fixed before the sources' comparison was seen (`h_res_142_missing_daily_bar_ruling_2026-12-23.md` §3.1). No estimand, test, threshold or family membership changes. |

## 6. One check on last night's valuation

Every book's row for 2026-12-22 was written on the evening of 12-22 with a vendor price source and a benchmark of 728.70. The vendor therefore served closes for that date and lacks the bar now. The rows stand under the persisted-canonical rule. Operations compares them with the SIP closes and records any divergence as the registered descriptor. No row is edited.
