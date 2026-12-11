# H-RES-45 — The Barrier Hold on a Failed Call, the Overhead Reading, and the First Dashboard Build

- **Status:** Research's rulings and record of 2026-12-07 on H-RES-45. §1 is ruled after session 1's results are known. It turns on the code and the registered barrier text, not on any arm's outcome. §1.4 fixes demonstrations before the fix is reviewed. The barrier sections are folded into the venue-path registration, the configuration verification record and the ledger at the December freeze. §3 goes to the hub for the dashboard lane and the dry run. Zero markers.
- **Basis:** origin `main` at `25cbf0a7274d1ee594d7b17d9003be67086ee59c`, read by Research. That covers `src/pipeline.py` (`run_one_model`, the `HALTED` return at `:466–467`, the failed-call return at `:739`, `_run_model_threadsafe`, and the barrier set-up at `:1405–1416`) and `src/execution/barrier.py`. Also `docs/prereg/tier2_novel_sections.md` (the cross-book submission barrier, with the correction of 2026-11-08); `tick_admission_guards_ruling.md` §1; `h_res_24_rulings_2026-11-30.md` §3 and §4; `h_res_38_overhead_ruling_2026-12-04.md` §2; and `data/dashboard.json` at that commit (sha256 `5ea4ebe7d4b46a164bbfd8e146c73c5fc5eb8c5fde065327d0dc0e0d7f4729a1`).

## 1. The hold on a failed call: option (a), widened

### 1.1 What the code does

The barrier expects every enabled venue book (`expected_books`, `pipeline.py:1410–1411`). A book registers only inside `execute_decisions`. Three paths end a venue book's intraday cycle without reaching it:

1. **A failed decision** (`:739`). This covers every failure class that returns `API_FAIL`, including the 09:30 case.
2. **A halted book** (`:466–467`). The halt check runs before the stop sweep and before any call.
3. **An unhandled exception** in `run_one_model`, caught in `_run_model_threadsafe`.

On each of these the other venue books wait out the registration timeout before the plan is built. The barrier's docstring calls that wait a fail-safe for "a book that never registers (crashed before reaching execute_decisions)". **A book whose call failed, or which is halted, has not crashed.** It has nothing to submit, which is the case an empty plan already handles by registering at once.

### 1.2 Ruled: (a), on all three paths

**(b) is refused,** and the halt is the reason it cannot stand into Phase B. A live book that reaches the 30% drawdown halt stays halted. Under (b), every other live book's orders would then be held up to 300 seconds on every tick for the rest of the window. One arm's state would shape every other arm's fills for months. Even before a halt, (b) ties each arm's fill timing to the others' API failures. Neither is a design anyone registered.

**The fix:**

1. **On every path of §1.1,** a venue book in `expected_books` registers at once with an empty intent list, exactly as a book with an empty plan does. On the exception path the registration sits in a `finally` block, so a crash cannot hold the others either.
2. **Registration happens once per book per cycle.** A second call is a no-op and is logged, so a book that crashes after registering does not register twice.
3. **The registration timeout stays as the fail-safe** for a book that genuinely hangs. Any hold at it is tagged on every held book's rows, with the missing books named, and raises a `WARN`.
4. **The rotation.** Under the correction of 2026-11-08 the rotation runs over every registered book, so an empty registration joins it as an empty plan does today. On a failure tick, n is then the number of venue books, as on every ordinary tick, not one fewer. On contended tickers this can change which book submits first. That is the registered rule, applied the same way on failure ticks as on all others. The ledger entry says so.
5. **Nothing a model is sent changes,** and no order's ticker, side or quantity changes. Only when the plan is released changes, on ticks where a book would have failed to register.

### 1.3 Classification, and what it does to December

**It is executor-class under the registered boundary.** `tick_admission_guards_ruling.md` §1 lists the barrier among the edits on the path from a parsed decision to a submitted order. Research does not reclassify it. It is also a correction toward the registered behaviour. The registered barrier builds its plan when every book has registered, and the timeout exists for a crash.

**Session 1 still counts as a validated session.**

1. A validated session (`h_res_24_rulings_2026-11-30.md` §3.2) is defined on the arm's configuration frozen at the open of 2026-12-07: identifier, request, level, caps, timeout and D. The fix touches none of them.
2. The gates the month validates are completeness, identity, budget stops, the deadline and the grid. The fix changes none of their inputs.
3. On 12 of 13 ticks every book registered, so the code path executed was the same under both versions.
4. On the 09:30 tick the old path was the slower one, and the grid still held.

**Recorded as a regime event:** a ledger entry, `barrier_early_return_registration`, with the commit and the first tick it governs. The venue-path text of the deposit describes the fixed behaviour, and the configuration verification record cites the commit. **The 09:30 tick of 12-07 is disclosed:** four venue books were held 165.8 seconds behind Argon's failed call, with orders in at +328.8 seconds against about +163. The committed rows carry no tag, so the ledger entry supplies it. The rows are not edited.

### 1.4 Before sign-off: demonstrations, fixed now

These run in the Tests workflow on the review branch.

1. A failed call on one venue book: it registers empty at once, the plan is built without waiting, and no hold tag appears.
2. A halted venue book: the same.
3. An exception before `execute_decisions`: the same, by way of the `finally`.
4. A book that hangs and never returns: the others are released at the registration timeout, their rows carry the hold tag naming the book, and a `WARN` is raised.
5. A tick on which every book registers: the plan, including order and rotation, is identical before and after the fix. Synthetic inputs are acceptable, and recorded inputs from 12-07's 12 ordinary ticks are better.
6. A failed call on a book with a triggered stop: the stop sweep still runs before the call and its forced sale still executes. This is a regression check. `force_liquidate` is not gated by the barrier and must stay that way.
7. A second registration by the same book in one cycle is a no-op and is logged.

**Landing.** Staged-and-halt with the hub's sign-off naming the commits, outside market hours: tonight if it can be reviewed, otherwise the next evening. A session that runs before it lands runs the old path. It counts on the same reasoning as §1.3, and any hold in it is disclosed.

## 2. The overhead reading: confirmed

**The registration wait is barrier time, not overhead.** `deadline_overhead_ruling_2026-11-22.md` §1 excludes time spent waiting on the barrier, and D's formula budgets the barrier's registration and release bounds inside the 720 seconds of execution bounds. At 09:30 the barrier waited 165.8 seconds, within its 300-second registration bound. That is the case the construction exists for, and the grid held.

**The 09:30 tick is logged with both totals** under `h_res_38_overhead_ruling_2026-12-04.md` §2 item 3: 323.894 seconds on the first pass and 150.0 re-measured. It is not a breach.

**The day's maximum** is 196.554 seconds, at the 12:00 slot, 13.4 seconds under the 210.0 threshold. The longest push was 5.0 seconds.

Once §1's fix lands, failed calls stop producing this wait at all. A registration-timeout hold after that means a book hung, and it is reported with its tag.

## 3. The first dashboard build after the handover

Checked against the four points Research named on 2026-12-06 and against `h_res_24_rulings_2026-11-30.md` §4.4.

### 3.1 What passes

1. **The refreshed arms start their epoch on 12-07.** Each `cb_*` book incepts at $2,000 on 2026-12-07, its equity curve has one point on 12-07, and its intraday curve has 14 points from the 09:32 tick.
2. **The snapshots' venue series are not joined to their new books.** Each snapshot incepts at $2,000 on 2026-12-07 with one curve point. Nothing from the venue epoch that ended at the 12-04 marks is carried into it.
3. **DeepSeek runs from $100,000:** inception 2026-04-09, `gross_pnl_usd` 26,033.44, which equals 126,033.44 − 100,000. Its SPY series is anchored at the pinned 680.40.
4. **R3 has landed.** The cost tracker carries `epoch_start` and computes gross P&L from each book's own inception. SPY is given per epoch, each series with its own window and capital.

### 3.2 What fails §4.4

1. **The leaderboard is one ranked list across epochs and book sizes.** DeepSeek, eight months old on a $100,000 book, holds rank 1 above $2,000 books one day old. That breaks items 1 and 3. The snapshots' paper books are ranked in the same list as the refreshed venue books, labelled `core` and `expansion`, not "registered fallbacks". That breaks item 5.
2. **Closed epochs are absent,** not shown as closed with their endpoints (item 4). That covers the paper epoch to 2026-11-05 and the venue-validation epoch from 2026-11-06 to 2026-12-04.
3. **Three readers still pool across epochs** (R2's "other readers"):
   - `consensus_picks` averages `avg_pl_pct` over books incepted eight months apart. Its counts of current holders are a snapshot of holdings and are fine.
   - `agreement_returns` (4,790 trades) pools the whole history.
   - `confidence_calibration` gives each snapshot key a history from April: 637 trades for `claude`, against a book that is one day old.

### 3.3 Two further points

1. **The SPY line for the 12-07 epoch is anchored at the 12-07 close,** so on day one it reads $2,000 while the books carry a day's return. The code discloses this and keeps alpha at `None` for a re-incepted book, which is right. The fix is the one already made for 2026-04-09: pin each epoch's anchor at its first real tick. For 12-07 that is the 09:32 benchmark of 722.695 in the intraday record. The same is needed for 2027-01-04 before the live launch.
2. **DeepSeek's curve begins at the 04-09 close,** $109,040.69, after a launch-day move recorded in the raw rows. It does not begin at the $100,000 inception. The plotted curve therefore shows about +15.6% while the stated cumulative return is +26.0%. The curve should start with the inception point. This predates the handover.

### 3.4 Severity and timing

**No figure in the file is wrong in the way the 11-30 build was.** The defects are ranks and pooled readers across epochs. Pages stays paused, and §4.5 makes §4.4 compliance a condition of the dry run in the last week of December. But the JSON is public in the repository, and a reader of the raw file sees DeepSeek ranked against one-day books.

**Recommendation:** §3.2 and §3.3 land in one December evening lane after the barrier fix, never alongside it, and before the dry run. None of it touches the order path.

## 4. Noted

1. **Argon's 09:30 `503 UNAVAILABLE` is `API_ERROR`,** correctly. It is not `TIMEOUT`: the provider refused the call for capacity, and no deadline was reached. It is one missed decision in Argon's completeness, 12 of 13. The validated slot count is unaffected.
2. **The Anthropic boundary:** the install step was unchanged from 08-18 to the lock, and only downloads were cached. Once the 10-23 endpoint log shows 2.x, the series crossed the boundary once, and the disclosure text accepted on 2026-12-06 stands as written.
