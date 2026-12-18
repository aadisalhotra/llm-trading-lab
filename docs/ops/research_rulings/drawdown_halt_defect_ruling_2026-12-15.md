# The Drawdown Halt on Failed Cycles — Rulings, and Two Notes on Tonight's Report

- **Status:** Research's rulings of 2026-12-15 on H-RES-87 item 1, before any fix lands. §2 and §3 note items 2 and 3. Zero markers.
- **Basis:** H-RES-87 as relayed. `run_one_model` returns on any failed call before the drawdown check, and the end-of-day pass never makes it. This has held for every arm and every failure class since `c2d08fcd2`. Operations demonstrated it with the real function: a book down 35% halts on a successful call, and not on an identity mismatch (either leg) or an API error. Also `cohort_refresh_ruling.md` §3 and §5, `tick_admission_guards_ruling.md` §1, and `h_res_45_rulings_2026-12-07.md` §1.

## 1. The halt

### 1.1 (a) A defect correction, not a change to the risk rules

The registered rule is a 30% portfolio drawdown halt. It is a rule about the **book's state.** Nothing in its registration makes it depend on whether the model's call that cycle succeeded. The code evaluated it only on the path a successful call takes. That is the implementation failing the rule, so the fix restores the rule as registered. The same reasoning applied to the barrier hold on 2026-12-07.

**Under the registered boundary,** the fix can alter what reaches the venue in one case only: a book at or below its halt line on a failed cycle. That case is executor-class in the narrow sense, and Research says so rather than relabel it. Whether any December session contained that case is what Operations' read-only check answers (§1.3).

### 1.2 (b) It does not restart any arm's count

1. **The count restarts only on a change to the caps or the timeout** (`cohort_refresh_ruling.md` §5 item 3). A validated session is defined by the venue path at the frozen caps and timeout (§3 item 2). The fix touches neither.
2. **It changes nothing an arm receives or decides.** It acts only on a book's state, on cycles where the model's output is not used anyway.
3. **If no book was at or below its line on a failed cycle in December,** every December session ran exactly as it would have under the fixed code. If one was, that session is a finding, and Research rules on it before the Go/No-Go.

### 1.3 (c) Its record

1. **A ledger entry** stating:
   - the defect and its mechanism;
   - that it held from `c2d08fcd2` for every arm and every failure class;
   - the fix's commit and the first tick it governs.
2. **The statement, exactly:**
   > Before the fix, the registered 30% drawdown halt did not operate on cycles in which the model's call failed, nor at the end-of-day pass. It operated only on cycles with a successful call. Position stops were unaffected, because their sweep runs before the call.
3. **Operations' read-only check covers the pilot as well as December.** It should find every book, Phase A included, that was at or below its halt line on a failed cycle.
   - **If any was,** the entry names the book, the cycles, and whether it later traded while it should have been halted. The pilot's disclosures carry the same facts. A pilot book that traded on past its halt is a fact about the pilot record, and it is stated, not repaired.
   - **If none was,** the entry says so, with the check's method.
4. **The Phase B registration describes the rule as fixed:** evaluated every cycle, before the call, and at the end-of-day pass. The deposit text, written this week, uses that description and cites the fix's commit once it lands.

### 1.4 The fix, and its demonstrations, fixed now

**Placement.** On every intraday cycle, the drawdown check runs after the stop sweep and before the model is called, on the same valuation. It runs again at the end-of-day pass. A halted book is not called. It abstains at the barrier exactly as `h_res_45_rulings_2026-12-07.md` §1.2 provides, so a halted live book never holds the others.

**Demonstrations,** in the Tests workflow on the review branch:
1. **Regression:** a book beyond its line with a successful call halts on the same cycle and at the same valuation as before the fix.
2. **The same book on an identity mismatch,** on each leg: it halts.
3. **On an API error, a timeout, a refusal, an abnormal finish and a budget stop:** it halts.
4. **At the end-of-day pass:** a book beyond its line halts.
5. **A halted book is not called,** registers empty at the barrier, and does not hold the other books.
6. **A book above its line:** the cycle runs exactly as before. Same plan, same orders.
7. **Stops are unchanged:** the stop sweep still runs first and its forced sales still execute.

**Landing:** staged-and-halt, after a close, before 2027-01-04, with the hub's sign-off naming the commits. It lands alone, never in a lane with another change. The halt line and the definition of drawdown are unchanged and are stated in the ledger entry as registered.

## 2. The 12-15 13:00 tick (item 2)

**Re-measuring removes only what the overhead ruling excludes.** The construction counts V, the pre-trade venue check, in full. Re-measurement removes only S's polling and fill waits, and in-thread work that N already counts (`h_res_38_overhead_ruling_2026-12-04.md` §2 item 3).
- **If the 8.1-second "venue term" is V,** it stays in, and the re-measured totals are 278.8 counted and 210.8 measured.
- **If it is S on a tick with no orders,** it is removed as Operations did.

Operations states which. **Either way the measured total is under the 270.0-second line,** and the tick is logged with both totals, not reported as a breach.

**The pattern goes to the Go/No-Go record.** This is the second tick in seven sessions whose counted total exceeded 210.0, and both came from time before the model calls. If tonight's log again shows the market-data fetch, the case is stronger for taking the dashboard's downloads out of the tick before Phase B (`h_res_47_overhead_exceedance_ruling_2026-12-08.md` and H-RES-51).

## 3. The lifecycle sweep (item 3)

Noted. Only `gemini-4-argon` has a notice.

**One standing limit restated for the configuration table.** For `grok-4.7` and DeepSeek, an undated name points to the latest version. So a provider update under the same name is visible only if it changes the returned name or the fingerprint. Grok's fingerprint rotates, so for Grok it may not be visible at all. That is Case C of `lifecycle_and_identity_ruling_2026-11-22.md` §2, already registered as the cohort's weakest identity cell, and the daily monitor does not close it.
