# H-RES-151 — A Four-Book Go: Idle Cash, the Registered Base, and Where the Google Outcome Is Recorded

- **Status:** Research's ruling of 2026-12-24 on H-RES-151. §3 is a dated correction to `h_res_130_osf_update_plan_2026-12-20.md` (`6b777a54…`) §1, which is not edited. Zero markers.
- **Basis:** the deposit at C `0533e72ad`; `review/cutover-2026-12-28` at `a3d451c31`, whose settings and reconciliation code Research ran for both lineups.

## 1. The plan is accepted

If the Google arm is excluded, the account stays at $10,500.00. The excluded book's $2,000 is idle cash: owned by no book, never available to one, outside every return, and reported apart from the $500 reserve. The registered base is 4 × $2,000 = $8,000. No arm's inputs, capital or limits change, so no comparison is affected.

## 2. The cutover code does not support it yet

In live mode the code takes unallocated cash to be the $500 reserve and nothing else (`config_loader.reconciliation_params`). With a four-book Go record on the cutover branch:

| Lineup | Registered base | Reserve | Cash the code expects | Account | Difference |
|---|--:|--:|--:|--:|--:|
| Five books | $10,000 | $500 | $10,500.00 | $10,500.00 | $0.00 |
| Four books | $8,000 | $500 | $8,500.00 | $10,500.00 | **$2,000.00** |

The tolerance is $1.00. A four-book launch would therefore fail level-2 reconciliation on the first tick and halt every book. If (V) enforces, its quantity test would withhold them all first.

**Required, in the cutover lane of 2026-12-28.** `src/config_loader.py` is in the (V) rerun record, so this cannot wait until after 12-29.

1. **A separate idle-cash term,** added to the reserve in the expected cash. It never enters the reserve, the registered base, a book's cash or a return.
2. **Its amount is stated in the Go record, not inferred.** It must equal $2,000 for each book left out, or $0 if the account was not funded for that book. Anything else is refused.
3. **Tests, on the four-book lineup:**
   - the baseline read-back shows a difference of $0.00;
   - reconciliation is clean and (V) proceeds;
   - an idle amount that does not match the account halts;
   - the registered base is $8,000.

**After go-live,** the idle cash stays where it is unless the account's owner withdraws it. A withdrawal is made outside market hours, with a ledger entry and the term changed the same evening.

**Interest, for either lineup.** Research found no registered rule for interest on account cash. A credit above $1.00 would halt every book. Operations confirms before 2027-01-04 whether the live account can earn any, and reports the answer to Research.

## 3. The Google outcome needs a §5 row, under either result

H-RES-130 §1 put the Google arm's outcome in Part B of the OSF update, as a recorded outcome and not an amendment. PRE §3.10 says more: the outcome "is recorded in the ledger and the amendment log before the first confirmatory tick". That is a row in §5, whether the arm enters on its fallback or is excluded.

- **The outcome moves to Part A,** as a §5 row, with its ledger entry. Part B keeps (V)'s state and the rerun rule of H-RES-141.
- **It is still not described as a change of rule.** The row says that the registered fallback rule was applied, and with what result.
- **If the arm is excluded, the same row states the capital change.** The deposited Phases table says "five books; $10,000 registered base", which would no longer be true. The row gives:
  - four books and a registered base of $8,000;
  - $2,000 of idle cash, held outside the study;
  - the number of trials for deflated Sharpe, 6 instead of 7, as §3.3 already provides;
  - the cohort-reduction estimator, as registered.
- **Landing.** The row can be written only after the Go/No-Go. It is a documents-only commit, last in order, outside the 12-29 freeze and before 09:00 ET on 2027-01-04. Research sends both versions with the OSF draft by 2026-12-30, and the pinned script for the version that applies on the day of the decision.

## 4. The AAPL sentiment rows

Research confirms them on main. The six rows of 2026-11-23 are one tick, the 14:30 ET slot, across all six books. Every model was shown the same 0.00, so the identical-inputs rule held. They are pilot rows, and a ledger entry is enough. The prompt's price frame was not affected, so the daily-frame gate is not either.
