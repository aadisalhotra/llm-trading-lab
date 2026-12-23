# H-RES-141 — Changes to the Venue Check's Code After Go-Live

- **Status:** Research's ruling of 2026-12-22 on H-RES-141. It applies only if (V) enforces from 2027-01-04. It extends `h_res_132_133_rulings_2026-12-20.md` §1.1 to the period after go-live. Zero markers.
- **Basis:** `docs/registrations/tick_admission_guards_ruling.md` §3 item 3 ("the same code saying *withhold*") and its Gate B paragraph; `src/` on main at `8aecd777c`; the harness at `c57e4afad`, read in full and run by Research in its in-memory mode, where (iii) and (iv) passed and 38 `src/` files were loaded.

## 1. The rule: rerun before landing, not after

A change to any `src/` file in the rerun record requires (iii) and (iv) to pass on the changed code **before it lands**. The harness tests any commit in a throwaway checkout, so nothing has to be on main first. There is then no untested interval, and (V) stays enforcing throughout.

1. **Prepare the candidate:** the review branch with current main merged in, after Tests and the hub's review.
2. **Run the harness on that commit** with `--venue test`, in market hours, on the separate test account. Both demonstrations pass, and the record is kept.
3. **Land it outside market hours.**
4. **Compare before the next pass of any kind, end-of-day included.** Every `src/` file in the record has the same blob hash on main as in the record. Ticks committed to main in between change data only, so they do not void the run.
5. **Ledger it:** the change, the tested commit, the landed commit and the record's hash.

If the comparison fails, the landing is reverted before the next pass, or §3 applies.

**The test is by file, over the whole recorded list.** Whether the check reaches a changed function is not argued case by case: a rerun costs minutes, and a wrong argument costs an unproven control. Changes to configuration values and data do not trigger the rule. Changes to a recorded file do, however small.

## 2. The two planned changes

### 2.1 A13

`src/portfolio/audit.py` is in the record because `src/portfolio/__init__.py` and `src/execution/reconciliation.py` import it. The check never calls it: `reconcile` does not use `book_fill_differences`, whose only path is the post-cycle aggregate check. Under §1 an edit to the file still needs a rerun first.

**It can avoid the rule entirely.** The rule table and the replay go in a new module that only the report builder imports, and `audit.py` and every other recorded file stay unedited. A13 then needs no rerun, does not touch the 12-29 to 01-04 freeze, and can land as soon as it is built and reviewed. This is the recommended route.

### 2.2 The fee model

The fee model changes the books' cash and the reserve line, which are inputs to `reconcile`'s cash test. That is code the check runs, so the rerun is required, with one addition. The demonstrations show the check can withhold. The fee model's likelier fault is the opposite one, a false withhold of every venue book. So before it lands:

- `reconcile` is run on the replayed books at every session close from 2027-01-04, and is clean at each;
- the harness's baseline control proceeds on the candidate commit.

If the harness needs a change to supply fee data or a reserve balance, it may change what the check reads and never a test function. Research reads that change before the run counts.

## 3. If a change cannot wait for a rerun

This covers only an urgent fix that must land before the market next opens.

1. **(V) goes to shadow by the flag in the same landing,** ledgered with the reason. An enforcing check that has not been shown to withhold would be claimed protection.
2. **Gate B's second branch must hold for as long as it is in shadow:** the fail-stop armed, and the nightly order-id set difference running after every close. If either is not in force, no tick runs.
3. **The harness runs on the landed commit in the next market session.**
4. **(V) enforces again from the first slot of the session after it passes.** That slot is the registered boundary for this case. It replaces the start-of-month boundary of H-RES-126 §4 here only.
5. **The interval is disclosed** in that month's report, with its first and last slot.

## 4. The record

This adds no record class and changes no estimand, so it needs no row in the pre-registration's §5. Research states it in Part B of the pre-tick OSF update, in the branch where (V) enforces, so that the rule is public before the first tick.
