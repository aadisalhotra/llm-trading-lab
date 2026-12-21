# H-RES-126 — Go-Live Rulings: Fees, the Completeness Cause Field, the Barrier Disclosure, (V), and Gross or Net Returns

- **Status:** Research's rulings of 2026-12-20 on H-RES-126, issued after the OSF filing of the same day and before any Phase B data exist. §1 to §4 answer the hub's four questions. §5 is a ruling Research owed at the freeze and did not give. It is given now, before 2027-01-04, and goes to the amendment log. Zero markers.
- **Basis:**
  - `fee_modelling_principles_2026-12-10.md`;
  - `docs/registrations/account_level_fee_allocation.md`, with its amendment of 2026-11-14;
  - `docs/ops/go_no_go_list.md` item 5;
  - `slot_identity_guard_ruling_2026-11-21.md` and `h_res_24_rulings_2026-11-30.md` §3;
  - `h_res_110_assembly_entries_and_barrier_ledger_wording_2026-12-17.md` §2;
  - `docs/registrations/tick_admission_guards_ruling.md` §1 and §3;
  - the deposit at C `0533e72ad`.

## 1. Go/No-Go item 5: the stand-in meets it at 01-04, on five conditions

**Why the stand-in is acceptable.**
1. **The allocation rule was fixed before any Phase B fee exists.** REG goes by each book's sell proceeds that day and CAT by its executed fills; an order-attached fee goes to the book that placed the order; the principles, §2, set the bases. Applying that rule later, by replay from the posted record, is not a judgment made after costs are observed.
2. **No decision depends on it.** An unmodelled fee overstates a book's cash by cents against $2,000. The account's reserve covers it at the venue, so no order is refused and no decision changes.

**One correction to the framing.** The fee model is not an order-path build. It changes the books' cash, not orders (principles §6.2). It lands on any evening outside market hours, so it is not a holiday emergency.

**The conditions:**
1. **Capture every night, from 2027-01-04.** The live account's fee activities of every type are read only and committed to the repository each trading night as raw records, together with that day's fills and their book tags. The venue's own retention is not relied on. Without the capture there is no stand-in, because the registered allocation could not be replayed to the cent.
2. **A by-hand reconciliation each trading night.** It records:
   - the posted fees, by type;
   - their allocation under the registered rule;
   - the level-2 drift, split into fees, cent rounding and baseline.

   The record is logged and never written into the books. Any residual those three terms do not explain, above $0.01, goes to the hub the same night. The persistent-drift alert of §6.3 is met by this report: under the stand-in the drift persists by design.
3. **The live baseline is read back at the open of 2027-01-04.** The account's cash is checked against the five books plus the $500 reserve, to the cent. Any difference is restated by a ledger entry that day (principles §4), and is never left to the tolerance.
4. **A deadline, set now as a planned book-keeping regime event.** The fee model lands outside market hours, governing from the open of **2027-02-01** at the latest. That date is chosen so that one month's change falls on a month boundary, and so the cumulative drift stays well inside the tolerance.
   - **If the nightly drift reaches $0.50 sooner,** the hub decides that night whether to land it early.
   - **The tolerance stays at $1.00.** A G-BOOK event at $1.00 halts every venue book, which is a confirmatory-record failure. It is not an acceptable way to discover that the stand-in has run out.
5. **When the model lands, its replay from 2027-01-04** meets principles §6.1: each book within one cent, and the account exact. Net returns for January are then computed by that replay (§5).

## 2. The completeness row's cause field: a closed set

The writer is `slot_watch`, which checks at :20 and :50 ET. It does not depend on the end-of-day pass. A row is written for a scheduled slot that has no decision record. A book with any record for the slot is not missing, including `TIMEOUT`, `DRAWDOWN_HALT` and other abstentions.

**Each row carries:**
- `cause`, from the set below;
- the evidence the cause was read from: `run_id` or null, `run_status`, `run_conclusion`, `failed_step` or null, `observed_utc`.

**The causes, in order of precedence.** The first that holds is written.

| `cause` | When |
|---|---|
| `calendar_unavailable` | the calendar failed closed and the slot carries `TICK_SKIPPED` |
| `fail_stop_active` | the trading workflow is disabled by the fail-stop |
| `no_run_created` | no workflow run exists for the slot: the chain broke and no backup fired |
| `run_queued` | a run exists and had not started by the check |
| `started_late` | the run started outside the start window and the slot guard refused it |
| `run_cancelled` | the run was cancelled, for example by the concurrency group |
| `run_failed_before_decision` | the run started and failed before any book was called, for example at checkout or install. `failed_step` names the step |
| `arm_record_missing` | the run completed, but one or more arms have no record of any kind. The row lists them. This is a logging defect |
| `undetermined` | none of the above can be read from the evidence |

**Rules:**
1. **The set is closed.** A cause outside it goes to Research before it is written; it is never coined in code.
2. **Rows are append-only.** If a later check finds a more specific cause, for example `run_queued` at :20 and then `started_late`, it writes a new row that references the first. It never edits the first.
3. **`undetermined` is resolved** by a ledger annotation within one session.

**The 15:30 slot of 2026-12-18** maps to `run_failed_before_decision`, with `failed_step` at checkout. Its record stays as annotated, with no row edited.

## 3. The barrier: disclosure wording

It goes in December's report, the go-live record and the paper's limitations, and is updated with the count through 2026-12-31 at the Go/No-Go:

> The cross-book barrier, which serializes opposite-side orders on one ticker within a cycle, never engaged on live venue traffic before Phase B. In the venue-validation period no order-sending cycle contained opposite-side orders on the same ticker: 0 of 147 cycles in November 2026 and 0 of 38 from 7 to 18 December 2026 (11 December cycles had more than one book trading the same ticker, always on the same side). No `BARRIER_DELAYED` record and no post-barrier wash rejection occurred; with no contended cycle, those zeros carry no information about the barrier. Its behaviour under contention rests on code review, four unit tests and a five-book `CycleBarrier` measurement of 2026-11-08, not on live evidence. Phase B reports the count of contended cycles each month, and the first contended cycle is recorded in the integrity ledger with its outcome.

## 4. (V): not a Go/No-Go gate, but not a free choice either

1. **The decision is already registered.** `tick_admission_guards_ruling.md` §3 item 3 fixes the flip criteria:
   - (a) every expected verdict was emitted;
   - (b) there were zero unexplained shadow withholds;
   - (c) the positive controls, demonstrations (iii) and (iv), have passed.

   Demonstration (vii) also states that "the first enforcing crossing is the first live tick". So Tuesday's decision applies those three criteria to the shadow record. It does not weigh enforcement against shadow afresh.
   - **If all three hold,** (V) enforces from the first tick of 2027-01-04. The flip is a configuration change, recorded in the ledger.
   - **If any fails,** (V) stays in shadow. Go-live rests on the fail-stop, as the registration's revert rule allows. That is disclosed, and (V) enforces only from a later registered boundary, the start of a month, recorded as that month's change.
2. **Why it is not a gate.** The registered gates are A (guards fail closed) and B (P1 and P2 hold), and the registration expressly allows go-live on the fail-stop. Going live without (V), though, leaves one hazard seen by nothing else: §1, route four, after the save. A book raises after its orders inside a run that commits normally, and its orders have no decision row. The consequence is a lost decision record, not money at risk. The disclosure says so.
3. **The flag.** The sweep found `shadow` and `enforced` hard-coded, with no flag (B4). For the flip to be the registered "configuration change", the flag must first land.
   - It is on the order path: (V) withholds orders. So it is staged-and-halt and outside market hours, with a test that shadow is the default.
   - If the flag cannot land before 2027-01-04, (V) stays in shadow under item 1's second branch, whatever its record shows.

## 5. Gross or net returns: owed at the freeze, ruled now

The fee principles, §5.2, said the deposit text would state whether the estimands use returns gross or net of venue fees, and that if it was silent, Research would rule at the freeze, before Phase B data exist. The deposited texts are silent. The account-level fee allocation speaks of "per-book net returns" for fee allocation only, and no estimand names a basis. Research did not rule at the freeze. That was an omission. It is ruled now, still before any Phase B data exist, and is recorded as a dated entry in the amendment log of `docs/PRE_REGISTRATION.md` §5, with this reason.

1. **Return-based estimands and reported performance use returns net of venue fees.** That covers RQ4's returns, Sharpe and deflated Sharpe, and the comparisons with SPY. The fees are the posted fees allocated under the registered rule, and are computed by replay from the nightly capture (§1).
   - Why net: the book's value at the venue is the quantity that exists. A model that trades more pays more, and that is part of its behaviour.
   - Gross returns are reported beside every net figure.
   - API costs never enter a return; they are reported on the cost line.
   - SPY's total return carries no fees, and the comparison says so.
2. **RQ5's drawdown depth DD is computed from the total value recorded at each tick,** which is what the book held and the model was shown. It is not restated by the later replay. The difference is cents against a $2,000 book.
3. **The paper books carry no venue fees** (principles §5.3). Where they share a figure with venue books, the basis is stated.
4. **On OSF:** whether and how the amendment-log entry is attached to the registration before 2027-01-04 is the hub's and the PI's to arrange. Research's view is that it should be, before the first Phase B tick.
