# R-4 Notes — Gate A Staging Rulings, the Repair Registration, Cancellation, and the EOD Stop in Gate 4

- **Artifact:** `docs/registrations/r4_notes_gate_a_and_repair.md` — governing text for the items below, until the next revision of `tick_admission_guards_ruling.md` absorbs §1. Zero markers.
- **Recorded:** 2026-11-17 (Research). §1 records rulings the hub made on Operations' Gate A staging; §2 registers the hub's time-to-repair ruling of 2026-11-16 with the repair constraints Research set.
- **Rev. 2, 2026-11-18.** Adds §3 (the hub's cancellation ruling), §4 (the hub's ruling on an end-of-day stop the closed market refuses, confirmed by Research with the changes it needs to take effect) and §5. §1 and §2 are unchanged except one line number. Replaces `4ac20ce6…` (4,820 B). Quotes checked at origin `294857a`.

## 1. Gate A staging — hub rulings, recorded

These refine `tick_admission_guards_ruling.md` rev. 4 §3 ("Precise blocking conditions" and the fail-stop). None changes its class ruling or its four conditions.

1. **A non-UTF-8 row blocks.** The spacing guard blocks on a row that is not valid UTF-8. The decision logs are ASCII-only (`json.dumps` default), so such a byte can only be corruption; it is not a torn write, and rev. 4's allowance for one torn final row with other books readable does not cover it.
2. **All present logs empty blocks.** The files are append-only, so an empty file is damage. A missing file still proceeds — absent remains normal, as demonstration (v) requires.
3. **The fail-stop reads GitHub's run record first.** It answers "clear" only when the "Run pipeline" step provably never started; anything else falls through to the venue. This prevents false disables when GitHub cancels a queued run (16 since 2026-11-02). It adds a second source and never overrides a venue answer of "orders found". Rev. 4 required the determination to come from the venue and to disable when it cannot be made; that stands, with one case carved out — a run whose order-submitting step never began cannot have submitted an order.
4. **One record per withheld tick.** A withheld tick is recorded once, under its `TICK_WITHHELD_*` cause, never also as a generic missed cycle. G-COMPLETE counts it once.
5. **Replay (condition 2), as reported by Operations:** 63 ticks since 2026-11-11 and 178 since 2026-10-29, zero differences.

**Research note on ruling 3.** The carve-out is sound only in one direction, and the ruling keeps it that way: the run record can clear, never convict, and an unrecognised or missing step record falls through to the venue. If the step is ever renamed in the workflow, the check degrades to the venue path, not to "clear".

## 2. Repair — registered constraints

A withhold under `tick_admission_guards_ruling.md` clears only when a person repairs the book. The repair is an administrative act on the record, so its limits are registered.

1. **By order id, never by balance.** The repair appends the specific venue executions to the book, attributed by order id. It never sets a book's cash or holdings to the broker's balances. The reconciliation handler already carries the rule ("Never adjusts a book's own cash or holdings to match the broker.", `src/execution/reconciliation.py:369`), and in a shared account matching balances misattributes across books.
2. **No decision row is written or reconstructed.** The book-tick stays `DECISION_RECORD_LOST`. Classification follows what happened.
3. **The repair is ledgered, and the ledgered record is what accounts for the `cycle_id`** under P1's primary test. Nothing else readmits the book.
4. **Target (hub ruling, 2026-11-16): repaired before the next session's open.**
5. **If the target is exceeded: no manual trades.** A discretionary trade breaks the zero-intervention design and, in a shared account, cannot be attributed to one book. The book stays withheld.
6. **Unprotected time is a disclosed exposure** — on the Go/No-Go sheet and in the Phase B disclosures.

**Two additions by Research, proposed 2026-11-16 and not objected to; the hub ratifies or strikes them at landing.**

- **The estimator for unprotected time.** Per book and per withhold: regular-session hours during which the book's positions went without stop evaluation, in excess of the normal 30-minute cadence. Reported with it: the number of positions whose price crossed their stop level during the interval, and for each, the loss beyond the stop level at the first evaluation after readmission. That last figure is an annotation — what a protected book would have realised — and reclassifies nothing.
- **A prolonged withhold needs no new rule.** Withheld ticks are G-COMPLETE misses; a withhold that outlasts the target flows into the existing completeness gate and the estimability taxonomy.

## 3. Repair — cancellation (hub ruling 2026-11-18, recorded)

> A person may cancel, never place, an open order the committed record does not account for. The cancel is ledgered by order id; if it filled first, the fill is adopted by order id. A cancel prevents a fill and is not a discretionary trade.

**How it sits with §2.** Constraint 5 stands: no manual trades. Cancelling is the one venue action a repair may take. It moves the venue toward the committed record; placing an order would move it away.

**Precisions by Research, for the hub to ratify or strike at landing.**

1. **Cancel on discovery, and cancel all of them.** The person cancels every unaccounted open order found, as soon as it is found. Choosing which to cancel, or waiting to see where the price goes, would be discretion, and the ruling's last sentence would stop being true. The ledger records, per order id, the discovery time, the cancel request time and the venue's terminal state.
2. **Partial fills.** If part of the order filled before the cancel took effect, the filled quantity is adopted by order id and the remainder is cancelled. One ledger record carries both.
3. **Adoption follows §2.** An adopted fill is appended to the book named in the order's client id (`{book}-{cycle_id}-{seq:02d}-a{attempt}`, `src/execution/broker.py:181`). No decision row is written. If no committed row covers the cycle, the book-tick is `DECISION_RECORD_LOST`. An open order whose id names no book goes to the orphan line (`ghost_position_ruling.md` §③) and is never assigned to a book by judgment.
4. **The cancel is complete when the venue reports a terminal state** for the order id. The book stays withheld until then.
5. **What the ruling does not cover: an open order the committed record does account for.** Cancelling a model's own live order is an intervention. One case needs a ruling. An order that outlives the run that placed it (case C in `eod_stop_record_and_evaluation_ruling.md` §4, or a deadline cancel that failed) is accounted for by its row, and it breaches the registered invariant that no order outlives its run. Research's reading: cancelling it completes an action the pipeline was registered to take, so the same permission covers it and it is ledgered the same way.

## 4. An end-of-day stop the closed market refuses, in Gate 4 — confirmed

**Hub ruling (2026-11-18):** `EOD_STOP_NOT_EXECUTABLE` is a legitimate market rejection (market closed), in G-EXEC's success taxonomy. **Research confirms.**

**Basis.** The registered predicate already says it: "Legitimate market rejections are execution-successful — the linkage worked; they are logged as execution-constraint events per the registered censoring principle." (`docs/prereg/tier2_novel_sections.md`, Gate 4). The order was submitted and reached a terminal state. A closed market is a market constraint of the same kind as a halt.

**As the code and the row form stand, the ruling would not take effect.** Read at `294857a`:

1. **The scorer would never see the row.** `score_cycles` skips every record whose `api_success` is not truthy and counts it as `excluded_no_decision` (`src/analytics/execution_metrics.py:148`). The administrative row carries `api_success: null` by `eod_stop_record_and_evaluation_ruling.md` §1. An end-of-day stop would therefore be left out of Gate 4 whether it succeeded or failed. An order left open past the run (case C) would not count against the gate.
2. **The outcome would be stamped as the opposite.** The venue forced-close path sets `stop_unprotected=True` on any placement that did not move the book (`src/execution/executor.py:1083`) and logs STOP UNPROTECTED. The classifier tests that flag first (`execution_metrics.py:72`), so a refused end-of-day order would score `fail:stop_unprotected`.
3. **The registered rate is over decision cycles.** An end-of-day pass is not one.

**Registered with the confirmation.**

1. **Unit.** An end-of-day pass whose stop sweep intended at least one order is scored as one execution cycle of that book. A pass with no trigger writes no row and is not a cycle. The scorer admits administrative rows by `record_class`, ahead of the `api_success` test, and counts them separately (`administrative_cycles`, by outcome), so the rate can be read with and without them. The base rate is zero, so no figure moves.
2. **A terminal state comes before the tag.** The tag explains a terminal non-fill and never stands in for one. An order that is not in a terminal state fails as `unresolved_status` whatever tag it carries. That is case C.
3. **Where the tag is valid.** Only on a row with `admin_class: EOD_POSITION_STOP`, and only when the row carries the venue's own evidence that the market was closed (its rejection reason, or its clock). The same tag on an intraday row is unclassified and fails.
4. **The record.** A refused or deadline-cancelled end-of-day stop carries `constraint: "EOD_STOP_NOT_EXECUTABLE"` and `stop_unprotected: false`. No STOP UNPROTECTED alert is raised; a WARN is. `stop_unprotected` keeps its in-session meaning.
5. **By case** (`eod_stop_record_and_evaluation_ruling.md` §4). A, rejected: success, as a market rejection. B, accepted for the open and cancelled at our 300 s deadline: success under the terminal-state rule that already scores an intraday deadline cancel as resolved; it is not a market rejection. C, left open: failure. D, filled after hours: an ordinary fill. In every case the end-of-day reconciliation must be clean, as for any cycle.
6. **A Gate 4 success is not a risk success.** The gate says the linkage worked. The position still went without protection from the close to the next session's first admitted tick. Disclosed per book: the count of such events, and for each, the loss beyond the stop level at the next evaluation. This is the same annotation as the unprotected-time estimator in §2, and it reclassifies nothing.
7. **Two records this touches.** `ghost_position_ruling.md` §⑧ says STOP UNPROTECTED fires only for an actionable position whose forced exit failed; the fifth issue of that file narrows the sentence to in-session failures. The Grok event of 2026-11-12 was an in-session stop on dust before §⑧ landed, and stays as scored.

**Registered text, one sentence appended to the Gate 4 entry** (anchor in the companion splice file; whether it joins the deposit batch is the hub's call):

> **Amendment 2026-11-18.** An end-of-day pass whose position-stop sweep intended an order is scored as an execution cycle of that book; an end-of-day stop order that the closed market rejects is a legitimate market rejection, tagged `EOD_STOP_NOT_EXECUTABLE`, and an order left open past the run that placed it is a failure — `docs/registrations/r4_notes_gate_a_and_repair.md` §4.

**Class.** The scorer is analysis code. The stamp changes a record field and an alert level and alters no order. Book-record class; no S1 cost.

**Conditional until computed.** Which of A to D the venue does is Thursday's after-close test on the test account. The by-case scoring above is fixed for each case before the answer.

## 5. One count, recorded

The Anthropic credit-balance error in the record is one call, not three: the other two lines were alert records carrying the same request id (hub, 2026-11-18). The count of 1 in `rossi_review_rulings.md` §2.4 stands.

## Provenance

- 2026-11-16: hub ruled the time-to-repair target, the no-manual-trades rule and the disclosure; Research set the by-order-id and no-reconstruction constraints and proposed the estimator.
- 2026-11-17: hub ruled the five Gate A staging items and asked for them to be recorded; recorded here with the repair registration.
- 2026-11-18: hub ruled that a person may cancel, never place, an unaccounted open order, and that an end-of-day stop the closed market refuses is a legitimate market rejection in Gate 4's success taxonomy. Research recorded the first with five precisions and confirmed the second, after reading the scorer and the forced-close path at `294857a` and finding that neither would produce that outcome as built.
