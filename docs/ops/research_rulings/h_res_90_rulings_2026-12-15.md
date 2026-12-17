# H-RES-90 — The Final News Disclosure, the Halt Lane's Three Choices, and the Forced-Exit Filter

- **Status:** Research's rulings of 2026-12-15 on H-RES-90. §1 replaces the disclosure text of `news_coverage_disclosure_correction_2026-12-15.md` §2, which is not edited. §2 rules on the halt lane (`cc53d5f19`) before it lands. §3 rules on the forced-exit filter and adds one sweep before the freeze. Zero markers.

## 1. The news disclosure, final

**Operations' facts change it in two places.**
- **The spelling is confirmed:** Finnhub returns no items for `BRK-B` and 92 for `BRK.B` over the same seven days, and the venue already maps the symbol to `BRK.B`.
- **The decision prompt shows each arm only the news for its own shortlist.** "The same news enters every arm's input" was therefore too strong. The fetch is identical across arms. What each arm's decision prompt shows depends on that arm's shortlist.

**The text, for the freeze splice:**

> **News coverage.** Per-symbol news is fetched once per cycle, in the fixed order of `config/universe.json`, and the fetched set is identical across arms in every cycle: identical input hash and sentiment on all 648 cycles from 2026-10-05. The screening prompt carries all fetched news; each arm's decision prompt carries the news for the names on that arm's own shortlist. Coverage of the fetch is incomplete for two separate reasons.
> (1) The provider's rate limit refuses requests after the 60th. The 19 names after that point receive news only on cycles where the fetch runs slowly enough to pass the limit: LMT, UPS, LIN, APD, SHW, FCX, NEM, AMT, PLD, CCI, EQIX, NEE, DUK, SO, D, GLD, SLV, USO, CPER. In December, 137 of 140 cycles carried news for the same 59 names, one of them with a single-name difference in the set.
> (2) BRK-B has received no news on any tick on record, although it is 38th in the order. The request uses `BRK-B`; the provider lists the symbol as `BRK.B`. This is a defect in the input pipeline. It is not corrected, because correcting it would change the inputs after the frame was frozen and validated. BRK-B's prices and executions are unaffected; the venue path maps the symbol to `BRK.B`.
> Coverage is a property of the fetched input, identical across arms within every cycle. It is not a property of any arm. Analyses that condition on news are exploratory.

**The pilot's monthly table** has columns for ticks, cut off after 60, got past the cutoff, and other. It is the table H-RES-90 gives, from April to December. Its note says the "other" column for April to June records cycles with coverage patterns other than the cutoff, from the period before the order and universe settled.

**Still owed:** the sweep of `news_coverage_disclosure_correction_2026-12-15.md` §4 item 2 covers every per-symbol source. Sentiment is shown identical with the news. If the frame has any other per-symbol source, Operations reports its coverage before the splice lands. If it has none, Operations says so.

## 2. The halt lane: the three choices

1. **(a) Confirmed, with one condition: the book is not called while its flatten is pending.** T2.3 censors the decision series at the halt, and the trigger is the halt's moment.
   - From the trigger, the book is in a **halt-pending** state. The model is not called. The book abstains at the barrier. Its stop sweep keeps running. The flatten is retried every tick until it completes, and then the book is halted.
   - **A partial flatten keeps what it sold** and retries the rest.
   - **The rows of every pending tick** record the state and the retry.
2. **(b) Confirmed, under the fail-stop rule.** A person may cancel an unaccounted order and never places one. So a flatten that falls due while the book is halted by reconciliation:
   - is not placed by anyone;
   - raises a CRITICAL alert;
   - stays due.

   When a person has reconciled the book and trading resumes, the flatten executes automatically at the first tick, before the call. It is never carried out by hand.
3. **(c) Confirmed: one evaluation point per cycle,** after the stop sweep and before the call, plus the end-of-day pass. The ledger entry states the one behavioural consequence. A crossing caused by a cycle's own fills, which the removed post-execution check would have caught in the same cycle, is now caught at the next cycle's check or at the end-of-day pass. Within a cycle the frame's prices are fixed, so only fills move the valuation after the check.

**Also confirmed:**
- **The checks the failed call skipped are all fixed in the lane:** the drawdown check, STOP UNPROTECTED, the unclassified-skip alarm, the fill-overrun alarm, and forced exits in the daily trade count. None affected the record: 486 failed-call rows, and no forced exit.
- **The peak is kept in each book's state,** seeded from its own rows.

The lane lands after the splice that registers `DRAWDOWN_HALT`, as ratified.

## 3. The forced-exit filter

1. **Confirmed: it is a go-live blocker.** Under T2.3, forced exits are administrative and never enter a behavioural series. A filter that recognises only paper order ids lets venue stop exits, and later venue halt flattens, into RQ2 and RQ3. In Phase B that would contaminate confirmatory estimands.
2. **Every December venue-book figure computed so far,** and any November venue-epoch figure, is read as including venue stop exits counted as behavioural sells. They are pilot data, and they are recomputed after the fix before any report states them. **November's monthly layer is not built until the filter fix has landed.** The builder applies the fixed filter.
3. **The fix is its own lane,** after the halt lane and before 2027-01-04. Its demonstrations:
   - venue stop exits and venue halt flattens are recognised by their order ids;
   - every venue stop exit since 2026-11-06 is reclassified, and the count is stated;
   - a behavioural sell on the venue is still counted.
4. **The ledger records that the fix was ruled on 2026-11-17 and not built until** that lane's commit.

**One sweep before the freeze, because this is the second ruled step found unbuilt.** The first was the staging step for the deposit manifest. Operations lists every Research ruling since 2026-11-01 that required a build, each with its landing commit or "not built". Anything unbuilt that bears on the deposit or on go-live comes to the hub and Research before the freeze on 2026-12-20, not after.
