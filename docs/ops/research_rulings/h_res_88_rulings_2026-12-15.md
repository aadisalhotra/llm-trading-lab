# H-RES-88 — The Halt's Four Points, and the News Coverage of the Inputs

- **Status:** Research's rulings of 2026-12-15 on H-RES-88. They are issued before the halt fix (`32c3bb9bd`) lands. None of the halt's rules has ever triggered: the deepest loss from inception on any row in any phase is −5.3%, and the deepest fall from a peak is −8.9%. So nothing ruled here is chosen against an outcome. §5 rules on disclosure for the freeze splice. Zero markers.
- **Basis:** H-RES-88 as relayed. Also `docs/prereg/tier2_novel_sections.md` T2.3 (the drawdown halt is a liquidation: "decision series censor at the halt; the flatten is administrative"); `prompts/v2.txt`, `v3.txt` and `v4.txt` ("Trading halts if the portfolio draws down 30% from its peak value"); the definition of DD in `docs/PRE_REGISTRATION.md` ("from its running peak"); and `drawdown_halt_defect_ruling_2026-12-15.md`. All are read by Research at `main` `97238773121b…`.

## 1. The definition: from the running peak

**The registration states the halt's base in one place: the frozen prompt.** v4, which governs the whole confirmatory window, tells every model that "Trading halts if the portfolio draws down 30% from its peak value". v2 and v3 say the same. The pre-registration measures drawdown from the running peak throughout. No registered text says "from inception". **The code is wrong, and the registered rule is peak.**

1. **The rule:** the running peak of the book's total value, cash included, taken over every valuation the halt check uses (each cycle and each end-of-day pass). It starts at the epoch's inception value. The halt triggers when total value is at or below 70% of that peak.
2. **The ledger entry for the defect adds:**
   > Before the fix, the code measured the halt from the epoch's inception value, not from the running peak the prompts state.

   It also states that the halt never triggered under either definition: −5.3% from inception at the worst, and −8.9% from a peak.
3. **The prompts are unchanged.** They already say what the code will now do.

## 2. End of day: the trigger is recorded at the close, and the flatten happens at the next tick for every book

**Under T2.3 the halt is a liquidation,** an administrative flatten after which decision series are censored. A venue refuses sales after the close, so a halt that triggers at the end-of-day pass cannot flatten until the next session. Marking the book halted at the close in a way that skips its next stop sweep without flattening would leave its positions unprotected. Operations is right about that.

1. **The end-of-day pass evaluates the halt.** If the book is at or below its line, the trigger is recorded on the end-of-day row with the valuation and the peak, and an alert is raised.
2. **A trigger is not re-evaluated.** At the next tick's first cycle, before anything else and before the call, the book is flattened administratively and halted. An overnight recovery above the line does not undo a trigger that has already happened. Otherwise the rule would depend on whether the halt fell at the close or during the day.
3. **The same rule applies to every book, venue and paper alike:** trigger at the close, flatten at the next tick. The draft's choice to halt paper books at the close is not adopted. One rule for every book keeps the arms' treatment identical, and the paper books are not confirmatory.
4. **Intraday:** the check runs after the stop sweep and before the call. A trigger flattens and halts the book in that cycle.
5. **Demonstration 4 of `drawdown_halt_defect_ruling_2026-12-15.md` §1.4 is replaced:**
   > A book at or below its line at the end-of-day pass has its trigger recorded and alerted, and is flattened and halted at the next tick's first cycle before the call, even if its valuation has recovered overnight.

   Add one more:
   > Between the trigger and the flatten, nothing else acts on the book.

## 3. `DRAWDOWN_HALT`: registered in the freeze splice

The administrative row classes extend only by registration, and the splice is being written now. It registers `DRAWDOWN_HALT` as follows:
- **When it is written:** in the cycle the flatten executes.
- **What it records:** the trigger's valuation, peak and source (an intraday cycle or the end-of-day pass), and the flatten's orders by order id.
- **What it is not:** it is not a decision.

Under T2.3 it censors the book's decision series from that cycle, and its trades enter no behavioural metric. The fix lane emits the class only after the splice that registers it has landed. It cannot be emitted before, because nothing triggers before then.

## 4. STOP UNPROTECTED: the same lane, and the whole class at once

**It is the same defect at the same site:** an early return on a failed call that skips risk handling after the call. Fixing the alarm in a separate lane would mean touching the same return twice. **It joins this lane.**

1. **Operations lists every check or alarm placed after the early return** that a failed call skips, not only these two. Every item on that list is fixed in this lane, so the class is closed once.
2. **Its demonstration:** on a failed call, a stop whose sale does not close at the venue raises STOP UNPROTECTED, exactly as on a successful call.
3. **The rule that the lane lands alone still holds.** "Alone" means no unrelated change shares the lane.

## 5. The news coverage of the inputs: disclose it, do not change it, and monitor it

**The hub's view is adopted.** Changing the news fetch now would make Phase B's inputs differ from the validation month's, after the frame was frozen. Every arm receives the same news in every cycle, so no cross-arm comparison is uneven.

1. **Disclosure in the freeze splice,** in the data-inputs section of `docs/PRE_REGISTRATION.md` and in `docs/METHODOLOGY.md`:
   - **The mechanism:** the provider's rate limit stops the per-symbol news fetch at the 60th symbol.
   - **The consequence:** in December, 137 of 140 cycles carried news for 59 of the 79 names.
   - **The 20 names that almost never receive news,** listed in full: AMT, APD, BRK-B, CCI, CPER, D, DUK, EQIX, FCX, GLD, LIN, LMT, NEE, NEM, PLD, SHW, SLV, SO, UPS, USO.
   - **The statement:** every arm received the same news at every cycle, and the coverage is a property of the input, not of any arm.
2. **The pilot's disclosures carry a coverage table by month,** from April to December. Its source is the per-cycle record. It shows the mixed coverage of April to June and the stable set from July.
3. **The set is an input property, and it can move.** It depends on the fetch order, the provider's limit and the provider's resets. A change in the number of names covered, or in which names, is an input-regime event:
   - the daily report carries each session's coverage count and any change in the set;
   - any change is reported to the hub the same day.

   Phase B's record is then read against a known input.
4. **No analysis is added now.** Behaviour on names with news against names without is an obvious exploratory split, and it stays exploratory. Adding it to a confirmatory family after seeing this would be choosing after the fact.
5. **The fetch time is recorded too.** The news fetch, not the market-data fetch, was the 167 seconds at 12-15 13:00: 79 serial requests and two server resets. The Go/No-Go record names the news fetch as the second source of overhead tail, beside the market-data fetch of 12-08. It is not changed in the validation month.

## 6. Noted

1. **The snapshot passes all three gates.**
   - **Completeness:** 140 of 140, or 0.979 counting the three missed slots of 12-03 that affected every arm.
   - **Book integrity:** the book replays to zero.
   - **Identity:** `gemini-3.1-pro-preview` on both legs of every row.
   - **Budget stops:** none, and the largest decision output used 42% of the cap.

   The Google slot's fallback is healthy. The gate outcome itself is recorded at the Go/No-Go.
2. **The 13:00 tick:** the 8.1 seconds was S with no orders or stops, so removing it was right. V of 0.8 seconds stays in. The totals of 270.6 counted and 202.6 measured stand.
