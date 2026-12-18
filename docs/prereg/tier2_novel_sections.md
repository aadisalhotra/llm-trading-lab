# PRE-REGISTRATION — TIER 2 (Novel Sections)

**Status:** landed verbatim as delivered by Research via the PI relay, 2026-08-13;
second landing 2026-08-14 (Gate 4 — execution integrity; October-live ruling);
third landing 2026-08-17 (T2.x renumbering; amended prompt declaration; the RQ1/RQ2/RQ3/RQ5
entries; the venue rulings). No text was altered in any landing. Claims verifiable
today were checked against committed sources before landing; the verification record
is in this header. Fourth landing **2026-08-19** (DISPATCH 2): the amended
vendor-specificity clause, ①(e), landed verbatim; Research's corrected RQ2 and
RQ3 scoping texts, B(2), landed verbatim; the Phase B account-structure
registration, ①(g), landed verbatim with its CITE-FILL discharged to D-4; HALT 1
**CLEARED**; broker citations retargeted to item identifiers. **HALT 2 CLEARED** — the
output-version ledger entries landed in the C quarantine window (`2dcc28d9`),
and markers 9 and 11 now have committed targets. See *Verification record → 2026-08-17
landing*.

---

## Section numbering — `T2.x` namespace (collision RESOLVED 2026-08-17)

The 2026-08-13 landing registered a blocking collision: the payload numbered two
sections **§3.9** and **§3.10**, both already occupied by different content in
`docs/PRE_REGISTRATION.md` (`:232` *Phase A data integrity (pilot-window scope)*
and `:256` *Forced-Change / Deprecation Exposure — Confirmatory Model Set*).

Research's ruling, relayed 2026-08-17, resolves it by renumbering into a `T2.x`
namespace — the same device Tier 1 used (`T1.1`–`T1.5`). The committed
`PRE_REGISTRATION.md` §3.9/§3.10 **keep their numbers**; nothing in that file moves.

| New | Section | Was |
|---|---|---|
| **T2.1** | Gemini remediation: two mechanisms, one stabilization sequence | §3.9 |
| **T2.2** | No GA migration target | §3.10 |
| **T2.3** | Censoring principle | *(unnumbered)* |
| **T2.4** | Prompt declaration — the amended two-component text | *(unnumbered)* |
| **T2.5** | Design refusal — calibration feedback loop | *(unnumbered)* |
| **T2.6** | Phase B cohort rule `[SEPTEMBER]` | *(unnumbered)* |

**RQ entries stay unnumbered** — RQ1, RQ2, RQ3, RQ5, RQ6 are cited by RQ label,
not by section number.

**Sections outside the mapping, recorded not invented.** The ruling enumerates
T2.1–T2.6 only. Three landed sections are named nowhere in it — *Registered cost
basis (failed-but-billed ruling)*, *Gate 4 — Execution integrity (live phase)*,
and the *October-live ruling* — plus the venue rulings landing today. They are
left unnumbered rather than assigned numbers Operations invented; if the deposit
needs them numbered, that is Research's call and a one-line follow-up.

---

## Marker index — tracked bracketed inventory

Mechanical count as of the **2026-09-15** landing: **14** bracketed markers in the
payload body — **7** decision-gated, **6** `CITE-FILL`, **1** `cross-ref`. The
count is produced by regex over the text below the `VERBATIM PAYLOAD` rule, not
by hand; references to markers inside prose notes are deliberately written
without bracket syntax so they do not inflate it.

**Two exclusions the raw regex does not make.** A bare bracket sweep below the
rule returns **16**, not 14. The two extra hits are the ledger-path fragments
`"2026-08"` and `0` from `operational_events["2026-08"][0].stabilization_sequence`
quoted in T2.1 — Python subscripts, not markers. Any future recount must subtract
them, or it will report 16 and conclude two markers were added when none were.
Recorded because the index states the count is regex-produced, and the regex as
stated over-counts.

**Corollary the 2026-08-19 landing learned the hard way.** Anything written below
the rule in bracket syntax is scored, including a *resolved* citation and a
verification tag. The account-structure landing note initially carried a bracketed
CITE-FILL reference and a bracketed PRIMARY tag and pushed the raw sweep to 19.
Two rules follow: discharge a CITE-FILL by substituting the citation **without**
brackets (the account-structure block reads `2026-08-17, D-4`, not a bracketed
D-4), and write tag names bare in prose. Bracket syntax below the rule means
"outstanding marker" and nothing else.

### Decision-gated (7) — clear at a dated decision

| # | Marker | Section | Clears at |
|---|---|---|---|
| 1 | `[SEPT 15]` | T2.3 Censoring principle, instance (2) | 2026-09-15 branch decision — **resolved**: Chain 3 Block 1, spliced from `docs/registrations/chain3_placeholder_resolutions.md` (landing commit: the commit that adds that file — `git log --diff-filter=A -- docs/registrations/chain3_placeholder_resolutions.md`) |
| 2 | `[SEPT 15 — v3 (migration branch) or v4 (cash/long-only branch)]` | T2.4 Prompt declaration | 2026-09-15 branch decision — **resolved**: Chain 3 Block 2, spliced from `docs/registrations/chain3_placeholder_resolutions.md` (landing commit: the commit that adds that file — `git log --diff-filter=A -- docs/registrations/chain3_placeholder_resolutions.md`) |
| 3 | `[SEPTEMBER: freeze vs modified refresh per the framework …]` | T2.6 Cohort rule | September methodology review — **resolved**: Chain 3 Block 3, spliced from `docs/registrations/chain3_placeholder_resolutions.md` (landing commit: the commit that adds that file — `git log --diff-filter=A -- docs/registrations/chain3_placeholder_resolutions.md`) |
| 4 | `[SEPTEMBER: cohort-reduction estimator …; within-vendor decomposition basis …]` | RQ1 refinements | September methodology review — **resolved** 2026-11-18 (R-5, census #38): `docs/registrations/rq1_cohort_reduction_and_decision_domain.md` §1 and §4 |
| 5 | `[SEPT 15]` | RQ2 short-segment scope | 2026-09-15 branch decision — **resolved** 2026-11-16 (R-2, census #41): cash branch, Phase-A-exploratory-only; `docs/registrations/deposit_R2_branch_and_measure_resolutions.md` |
| 6 | `[SEPT 15]` | RQ3 scope (same branch as RQ2) | 2026-09-15 branch decision — **resolved** 2026-11-16 (R-2, census #45): same file |
| 7 | `[SEPT 15: Phase-B-confirmatory on the migration branch / Phase-A-exploratory-only on the cash branch]` | RQ5 short-response channels | 2026-09-15 branch decision — **resolved** 2026-11-16 (R-2, census #47): same file |

### `CITE-FILL` (6) — clear when the cited artifact exists and is committed

| # | Marker | Section | Fills from |
|---|---|---|---|
| 8 | `[CITE-FILL: committed RQ2 measure + the adjudicated formulation]` | RQ2 estimand | committed RQ2 measure definition — **filled** 2026-11-16 (R-2, census #39): the prose definition in `docs/PRE_REGISTRATION.md` governs; code cited as implementation |
| 9 | `[CITE-FILL: output-version ledger entry + correction record]` | RQ2 scope and correction | **BOTH NOW EXIST (2026-08-19)** — `operational_events["2026-08"][4]` `rq2_paper_leg_site2_output_version` in `scripts/phase_a_integrity_ledger.json`, + `CORRECTIONS.md` → *July 2026 consolidated corrections record*, Item 2. Fills at the deposit pass. — **filled** 2026-11-14 (O-1, census #40), citation substituted without brackets. |
| 10 | `[CITE-FILL: committed calibration measure]` | RQ3 estimand | committed RQ3 calibration measure — **filled** 2026-11-16 (R-2, census #43): same basis |
| 11 | `[CITE-FILL: committed RQ5 spec + the site-3 fix ledger entry]` | RQ5 estimand | `docs/RQ5-RQ6-specification.md` + `operational_events["2026-08"][5]` `rq5_gross_weight_site3` — **both now committed (2026-08-19)** — **filled** 2026-11-14 (O-1, census #46). |
| 12 | `[CITE-FILL: table]` | RQ6 | API-configuration table, post-fix state — **filled** 2026-11-17 (R-1b §6, census #48): a citation to the canonical table in `docs/PRE_REGISTRATION.md` |
| 14 | `[CITE-FILL: recomputation record]` | RQ3 scope | the direction-segmented recomputation showing 15-significant-figure agreement — `docs/RQ2-paper-leg-contamination.md` §6 and `tests/test_builder_segment_explicit.py`; the consolidated July corrections record carries it as an explicit non-correction — **filled** 2026-11-14 (O-1, census #44). |

### `cross-ref` (1)

| # | Marker | Section | Resolves to |
|---|---|---|---|
| 13 | `[cross-ref: §memory information-set limitation]` | RQ2 Phase A short-side | the registered memory information-set limitation section — **resolved** 2026-11-18 (census #42): a citation to `docs/registrations/rossi_review_rulings.md` §4 |

Resolved at landing (not outstanding): the payload's instruction
*"[The landing text quotes the ledger's stabilization-sequence entry verbatim
here.]"* — discharged in T2.1 below by quoting
`operational_events["2026-08"][0].stabilization_sequence` verbatim.

**Count history.** 2026-08-13 landing: 4. 2026-08-14 landing: 4 (neither payload
text carried a bracketed marker). 2026-08-17 landing: 13 — the nine added are
markers 4–11 and 13, all arriving with the four RQ entries and the amended T2.4;
marker 2 was **replaced in place** by the amended prompt declaration's wording
rather than added. **2026-08-19 landing: 14 — one added.** Two sub-landings that
day, counted separately:

- *①(e), the vendor-specificity clause* — **13, unchanged.** The clause carries no
  bracketed marker: its citations are resolved item identifiers (D-2, D-3)
  pointing at a committed artifact, not deferrals. The HALT 1 clearance and the
  B(1) citation retarget added and removed none.
- *①(g), the account-structure registration* — **14, unchanged.** Its one
  CITE-FILL was discharged at landing to D-4 rather than carried, so it never
  entered the inventory.
- *B(2), Research's corrected RQ2/RQ3 scoping texts* — **13 → 14.** Marker **14**
  (`[CITE-FILL: recomputation record]`) is genuinely new, arriving with RQ3's
  relabeling sentence. Two others were **replaced in place, not added**: marker 5
  shortened from the two-branch `[SEPT 15: confirmatory from launch …]` to a bare
  `[SEPT 15]`, and marker 9 widened to
  `[CITE-FILL: output-version ledger entry + correction record]`.

**Marker 9 and the ledger half of marker 11 are no longer blocked.** HALT 2
cleared 2026-08-19 when the C quarantine window landed the seven owed ledger
entries (`2dcc28d9`); Research's site-2 re-ruling arrived as the B(2) scoping
texts, and the consolidated July corrections record is published in
`CORRECTIONS.md`. Both markers now have committed targets and are fill-pending
at the deposit pass rather than blocked.

**2026-09-15 landing: 14, unchanged.** The four wash-trade/barrier texts (Gate
4's amended taxonomy, cross-book submission-order parity, the barrier
mechanism, and BELOW_VENUE_MINIMUM) carry no bracketed markers — they are
settled registrations sourced from the 2026-08-29 integration spike and the
2026-09-15 RTH probe, not open branches awaiting a decision.

**2026-11-17 consolidated deposit splice.** Clears index rows 5, 6, 7, 8, 10 and 12, and the one placeholder the index never tracked — the pin placeholder that arrived in T2.6 with Chain 3 Block 3 (census #49), now the pin-class sentence. The count in this index is no longer regex-produced: since the 2026-11-14 deposit census, live markers are classified by hand under the amended census rule (`docs/registrations/spike_rulings_parity_wash_barrier.md` §4 item 4) — every bracketed token from the marker vocabulary counts, bare or with content, and prose about markers is excluded by hand. Outstanding in the payload body after this splice, by computation on the spliced text: two — the RQ1 refinements placeholder (row 4) and the cross-reference (row 13).

### Registered consequences (dated obligations, not decision-gated markers)

These are counted separately and deliberately: they are settled rulings carrying
dates, not open branches awaiting a decision. Nothing below clears at a marker.

| # | Consequence | Section | Date |
|---|---|---|---|
| C1 | Venue cutover must be **landed by October 1** — the integration-path rule sets the deadline; a mid-October cutover fragments the final validation segment. If it cannot land by Oct 1, Phase B launches on the venue validated through October, and no validated live path by then is an escalation about the launch itself. | October-live ruling | 2026-10-01 |
| C2 | The venue cutover **does not restart Gemini's validation clock** — the clock gates the model-call configuration (completeness, finish_reason, identity); the venue is downstream of decision generation. Execution-layer changes are gated by Gate 4's October demonstration, not by the model-call clock. | October-live ruling | standing |

C2 governs the interaction between this ruling and
`operational_events["2026-08"].gemini_sdk_migration_2026_08.phase_b_clock_spec`,
whose October segment runs to `clock_end: "2026-10-31"` — i.e. the same October
in which the cutover lands. The ruling resolves that overlap explicitly rather
than leaving it to be discovered at gate time.

**Not included and not owed in this file:** the RQ1 entry (never delivered
inline; requested from Research separately) and the RQ2/RQ3/RQ4/RQ5 entries
(blocked on rulings in flight).

---

## Verification record — claims checked against committed sources

Checked at landing. Every §3.9 figure clears.

| Claim | Committed source | Result |
|---|---|---|
| Completeness 0.568 May | `reports/monthly/2026-05/data_layer.json` → `…per_model_failure_rate.gemini` `records: 257, api_success: 146` (0.5681) | PASS |
| 0.785 June | `reports/monthly/2026-06/…` `records: 270, api_success: 212` (0.7852) | PASS |
| 0.587 July | `reports/monthly/2026-07/…` `records: 283, api_success: 166` (0.5866) | PASS |
| July segmented 0.511 / 0.923 at 2026-07-28 | `…completeness_segmentation.gemini_budget_equalization` — `pre_fix.completeness: 0.5108`, `post_fix.completeness: 0.9231`, `boundary_effective: "2026-07-28"` | PASS |
| Equalized to 16384 effective 2026-07-28 | ledger `operational_events["2026-07"].gemini_budget_equalization` — *"max_output_tokens raised 4096 -> 16384 (landed 2026-07-27, effective from the first tick of 2026-07-28)"* | PASS |
| `google-generativeai` support ended 2025-11-30 | `docs/prereg/tier1_novel_sections.md:26` — *"the deprecated `google-generativeai` SDK (support ended 2025-11-30)"* | PASS |
| Migration landed 2026-08-02T23:38Z | ledger `…cutover.landed: "2026-08-02T23:38:09Z"` | PASS |
| First post-migration success 2026-08-03T14:06:25Z | ledger `…cutover.first_logged_post_migration_success: "2026-08-03T14:06:25.440972Z"` | PASS |
| Clock start = that timestamp; gates through 2026-10-31 | ledger `phase_b_clock_spec.clock_start`, `clock_end: "2026-10-31"`, `gates_per_segment` | PASS |
| §3.10 — preview build, no GA snapshot, alias-only identity | `docs/PRE_REGISTRATION.md:266, 275, 285` | PASS |

**Citation rule observed:** the continuity-diagnostic *close-out* ledger entry is
cited nowhere in this file. At the 2026-08-13 landing it did not exist. It exists
as of 2026-08-14 —
`operational_events["2026-08"].gemini_continuity_diagnostic_close_out`, commit
`002e4988` — and the rule still holds: neither 2026-08-14 payload text cites it.
Citable and cited above: `continuity_diagnostic`, `stabilization_sequence`, and
the Tier 1 document.

### 2026-08-14 landing — cross-reference verification

The two payload texts were checked against the committed gate definitions before
landing. The committed numbering is in Tier 1 §T1.2, `tier1_novel_sections.md:56–60`,
which enumerates the three-gate framework as an ordered list sourced from
`scripts/phase_a_integrity_ledger.json` → `inclusion_gates.gates`
`["completeness", "uncorrupted_book", "model_identity_stable"]`.

| Payload cross-reference | Committed definition | Result |
|---|---|---|
| "a book-integrity event (**Gate 2**)" | §T1.2 ordered item **2** — *"**Uncorrupted book** — ledger `gate_definitions.uncorrupted_book`"* | **MATCH** |
| "Gate 4 joins **Gates 1–3** for live-phase estimability" | §T1.2 items 1–3 — completeness / uncorrupted book / stable model identity; ledger `gates` array, same order | **MATCH** |
| "Threshold: **≥0.80** per model-segment, uniform with the decision-completeness gate" | ledger `inclusion_gates.completeness_min: 0.8`; §T1.2 item 1 *"Decision completeness ≥ 0.80"* | **MATCH** |

**Numbering caveat, registered not reconciled.** The committed sources name the
gates (`completeness`, `uncorrupted_book`, `model_identity_stable`) and present
them in a numbered list; they nowhere use the literal labels "Gate 1", "Gate 2",
or "Gate 3". The payload's ordinal references resolve correctly against the
committed *order*, which is identical in the ledger array and in §T1.2, but that
order is the only thing binding them. A future reordering of either would break
the citation silently. Flagged for Research; not altered here.

**"Gate (d)" — not present.** Neither 2026-08-14 payload text contains the string
"Gate (d)" or any "(d)" reference; there was accordingly nothing to verify. The
label does occur in the committed corpus, at
`docs/broker/broker_selection_research.md` — *"per-broker implementation must be
confirmed in writing (gate d)"* and *"Covers gates (b), (c), (d)"* — but that is
the broker-lane due-diligence namespace, unrelated to the inclusion gates.
Recorded so the absence is a finding rather than an omission.

### 2026-08-17 landing — verification

| Claim landed | Source checked | Result |
|---|---|---|
| RQ1's registered decision set is {BUY, SELL, HOLD} | `docs/PRE_REGISTRATION.md:225` — *"**Decision unit** (RQ1, RQ6) \| A model's `raw_decisions` entry per (tick, ticker): {action ∈ BUY/SELL/HOLD, …}"* | **PASS** |
| RQ1 concordance is 3-way BUY/SELL/HOLD over shared tickers | `docs/PRE_REGISTRATION.md:62–64` — *"3-way BUY/SELL/HOLD **action concordance**"*, shuffled-permutation null, excess = observed − null mean | **PASS** |
| The RQ1 amendment memo exists and is committed | `docs/amendments/rq1_estimand_amendment.md` (present; committed 2026-08-05) | **PASS** |
| §3.9 / §3.10 occupants, for the renumbering rationale | `docs/PRE_REGISTRATION.md:232` *Phase A data integrity (pilot-window scope)*; `:256` *Forced-Change / Deprecation Exposure* | **PASS** |
| Rule 4210 phase-in ends October 20, 2027 | **FINRA Regulatory Notice 26-10 itself**, quoted verbatim in the landed text below. The hub's record said October 20, 2027; the notice says October 20, 2027 — **no discrepancy to flag** | **PASS** |
| Alpaca: implemented 2026-06-04; PDT designation, day-trade counting, and the $25,000 minimum removed | **D-3** — Alpaca Support (Andy), 2026-08-17 09:31 EDT, ticket 336707, at `docs/broker/broker_confirmations_2026-08.md` — *"effective **June 4, 2026**, Alpaca implemented the new intraday margin framework on that date … the pattern-day-trader designation, day-trade counting, and the $25,000 minimum-equity requirement no longer apply on our platform"* | **PASS** |
| IBKR: 2026-08-17 — account not migrated, legacy PDT applies, no migration date given | **D-2** — IBKR Client Services, 2026-08-17, at `docs/broker/broker_confirmations_2026-08.md` — *"Your account has not yet been migrated to the new Intraday Margin standards … We are unable to provide a specific date for when your individual account will be migrated… Because your account has not yet been migrated, the Pattern Day Trading (PDT) rules currently apply"* | **PASS (2026-08-19 — was FAIL; see HALT 1, CLEARED)** |
| Base "split-September registered text" to amend | **Not in the committed corpus.** See HALT 2 note in the payload | **FAIL — landed as operative statement, flagged** |

#### ✅ HALT 1 — CLEARED 2026-08-19 — the IBKR citation in the amended vendor-specificity clause

**Resolution.** The IBKR written confirmation exists. It was delivered to
Operations 2026-08-19 and is landed as **D-1** and **D-2** in
`docs/broker/broker_confirmations_2026-08.md`. The amended clause is landed in
the payload below, verbatim, under DISPATCH 2 ①(e). The verification row above
moves FAIL → PASS.

**Why the 2026-08-17 sweep found nothing, recorded so the earlier finding is not
read as an error.** The IBKR messages arrived through IBKR's **Message Center**,
behind the account holder's login — not by email. Every mail sweep therefore
terminated correctly at the 2026-08-14 18:21 UTC `apiintegration@` message about
OAuth account-type eligibility (F- and Organizational accounts eligible,
U-accounts not), which says nothing about Rule 4210. The sweep was sound; the
channel was simply not one a mailbox search can reach. Both facts stand: on
2026-08-17 the corpus did not contain the citation, and the citation did exist
in a channel not yet swept.

**What the HALT was for.** The clause asserted a dated, in-writing broker
confirmation the record did not then contain, in a corpus bound for OSF deposit
— the same defect class as the phantom 2026-08-05/2026-08-08 ruling citations
corrected in `3dbf1469`. Holding it prevented a second instance of a class this
project had just closed. The clause now cites evidence that is committed and
quotable, and it cites it **by item identifier** (D-2, D-3) rather than by date,
because two IBKR and two Alpaca messages share 2026-08-17 and a bare date is
ambiguous.

**Independent authority, unchanged.** Vendor-specificity of implementation
timing never rested on the broker letters alone: Regulatory Notice 26-10 grants
members an 18-month phase-in to October 20, 2027, verified against
finra.org 2026-08-19 (notice published 2026-04-20, effective 2026-06-04, SEC
Release No. 105226). The broker letters supply the per-venue data points; the
notice supplies the window that makes per-venue variation lawful.

#### ✅ HALT 2 — CLEARED 2026-08-19 — the output-version ledger entries (rule 7 contention)

Dispatch items ② ③ ④ each require an output-version ledger entry in
`scripts/phase_a_integrity_ledger.json`. That path is **staged by the v4 prompt
lane** (blob `d41b8be6`), which is halted awaiting its own correction list.
Project rule 7 forbids staging into a contended file: `git add` produces a
combined blob and a pathspec commit then publishes the other lane's staged
content under this lane's sign-off. Rule 7's two permitted resolutions —
serialize behind the holding lane, or quarantine its change with attribution —
both require a decision Operations cannot take unilaterally, and rule 7 requires
picking **before** editing.

The three code fixes landed without their ledger entries. Marker 9
(`[CITE-FILL: output-version ledger entry]`) and the ledger half of marker 11
stay open until this clears.

**CLEARED 2026-08-19.** Rule 7's second resolution — attributed quarantine — was
authorised by the hub, which holds cross-lane authority; serialization was not
available because the v4 prompt lane is dormant and cannot land before
2026-09-16. The window opened and closed in one commit, `2dcc28d9`, carrying
seven entries at `operational_events["2026-08"][4]`..`[10]`.

The rule-7 discipline was kept end to end: recoverability proven byte-exact
*before* the quarantine (HEAD content plus the guard patch reproduces the v4
lane's staged blob `d41b8be6`), the hunk stashed with attribution naming the v4
prompt lane as owner, the entries written as a surgical text insert (139
insertions, 0 deletions — a json round-trip would have rewritten 255 lines of
unrelated formatting and buried them), and the hunk restored and proven
byte-identical at 17 added lines. The v4 lane's staged set was never altered.

---

# VERBATIM PAYLOAD

T2.1 — Gemini remediation: two mechanisms, one stabilization sequence. The Gemini arm's completeness failures (0.568 May / 0.785 June / 0.587 July; July segmented 0.511 pre-fix / 0.923 post-fix at the 2026-07-28 boundary) had two distinct causes remediated in one documented sequence: (1) effective-budget inequality — thinking and answer tokens share one budget on this provider; equalized to 16384 effective 2026-07-28 under the cap-equity principle, restoring conversion; (2) a deprecated integration path — google-generativeai (support ended 2025-11-30) migrated to google-genai, landed 2026-08-02T23:38Z, first post-migration success 2026-08-03T14:06:25Z, which is the validation-clock start.

> Ledger, `operational_events["2026-08"][0].stabilization_sequence`, verbatim:
>
> "2026-07-28 budget fix (16384, in-situ verified) -> 2026-08-03 original clock start (SUPERSEDED, never used) -> SDK migration boundary (cutover pre-market on sign-off; clean first tick, same discipline as the 7/28 fix)."

Gemini's Phase B entry requires the inclusion gates continuously from the clock start through 2026-10-31; failure routes to the cohort-reduction apparatus.

T2.2 — No GA migration target. As of this registration, Google exposes no generally-available pro-tier text model at gemini-3.x; the pinned preview has no compliant migration target. **Disclosure (2026-11-19).** A newer-generation Google model, `gemini-4-argon`, has been generally available since 2026-10-13 (ledger `cohort_as_run_2026_10_26` and its provider-tests addendum). The statement above is about the 3.x line and stands for it. `gemini-4-argon` is not a migration target for this arm: the arm's Phase B entry is conditioned on its validated deployed configuration, the cohort is pinned to the deployed snapshots (T2.6), and a change inside the confirmatory window truncates and never migrates. The preview-supersession exposure is no longer only structural, because a generally available successor generation exists — docs/registrations/gemini_successor_disclosure_ruling.md. Consequences registered elsewhere: the cohort rule's Gemini exception, the preview-supersession exposure in the forced-change disclosure, and alias-only identity monitoring.

T2.3 — Censoring principle (registered; cited by the pending ledger registration). Administrative interventions censor behavioral series; they never enter them as behavior. Two instances: (1) Drawdown-halt liquidation: decision series censor at the halt; the flatten is administrative and enters no behavioral metric. (2) *v3→v4 boundary force-cover (resolved — cash/long-only branch, decided 2026-10-15):* the cohort-wide administrative cover of open short positions executed as a component of the v4 boundary event at the 2026-10-23 landing (`scripts/phase_a_integrity_ledger.json`, `operational_events["2026-10"]` → `v4_boundary_force_cover_2026_10_23`, quoted: "book": "gemini", "run_at_utc": "2026-10-23T19:11:03Z", legs NFLX "COVER" 164.0832 shares at 66.09 and TMUS "COVER" 90.4335 shares at 147.69, "post_num_shorts": 0; "book": "gemini", "run_at_utc": "2026-10-23T19:36:43Z", legs ISRG "COVER" 15.0428 shares at 452.875 and TMUS "COVER" 46.2608 shares at 147.35, "post_num_shorts": 0; "realized_pnl_total_usd": 346.23; "other_books": "claude, claude_opus, gpt, grok, deepseek: zero open shorts at both sweeps and at the post-close re-sweep from origin (script dry-run NOTHING_TO_DO, and data/state read directly)."). Covers are tagged boundary-administration in the fill record; their P&L remains in the book, which reflects reality; the closures are excluded from RQ2 realized-outcome classification, turnover, and reversal metrics; no pre-boundary prompt instruction to close shorts was given, as that would contaminate behavior.

T2.4 — Prompt declaration (amended — supersedes the "literal reverse" declaration). The Phase B prompt freezes 2026-09-30 and is frozen for the entire confirmatory window; adapter-level API formatting per model is not prompt content. Identity (resolved): **v4**, the cash/long-only branch (branch decision 2026-10-15). Composition and verification per `docs/registrations/v4_verification_rule.md` — three verified diff components (shorting ablation; settlement representation, content as amended 2026-10-26 per `docs/amendments/v4_component2_rendering_amendment.md`; environment-mode-line removal), any fourth fails verification. Landed 2026-10-23; freeze executed 2026-10-30; the daily rendered-prompt hash check armed 2026-10-31. The frozen prompt governs the entire confirmatory window. v4 composition (cash branch): two verified diff components, each verified separately. (1) The shorting ablation — produced as the literal reverse of the committed v3 shorting diff and verified mechanically against that diff. (2) The settlement representation — a minimal reviewed addition: the state schema splits cash into settled and unsettled balances, and the prompt carries one neutral sentence stating the settled-funds purchase rule (rule statement only, no strategy guidance). No other semantic content changes; any third diff component fails verification. v4 lands 2026-09-16.

T2.5 — Design refusal — calibration feedback loop (permanently excluded). Feeding models their own calibration history was considered and rejected: it makes RQ3's measured calibration endogenous to the intervention — the study would measure the feedback loop's effect, not the models' calibration. Any calibration-feedback design is a separate future experiment, not a feature of this one.

T2.6 — Cohort rule. **Phase B cohort rule (resolved — modified refresh registered; refresh not executed; cohort pinned to the deployed snapshots by pre-deposit amendment).** The registered rule was modified refresh: pin each core provider's newest generally-available flagship on 2026-10-26 under deterministic GA/flagship definitions, validate in November, with a mechanical per-model fallback to the Phase A snapshot on gate failure. **The scheduled 2026-10-26 pin was not executed.** Production ran the deployed snapshots throughout — `claude-sonnet-4-6`, `claude-opus-4-6`, `gpt-5.4-2026-03-05`, `grok-4.20-0309-reasoning`, `gemini-3.1-pro-preview` — with no model change between 2026-10-26 and the detection of the omission on 2026-11-08 (hub ledger check: the only 2026-10-26 reference at origin is the scheduled date inside `phase_b_boundary_moved_to_2026_12_01`). This is disclosed as a process failure of the registered calendar, not re-described as a decision.

**Amendment (2026-11-08, pre-deposit): the confirmatory cohort is pinned to the deployed snapshots.** Reason: a model change inside the zero-margin validation window would reset the completeness, identity, and schema clocks the gates depend on and put new integrations live with fewer than the 15 registered validation sessions — the condition the cohort framework names as inadmissible for any refresh. The rule's own fallback already designates the Phase A snapshots as the registered reverting state; every slot is at that state. Precedent: Gemini froze on its validated deployed configuration under the same logic. (`scripts/phase_a_integrity_ledger.json`, `operational_events["2026-11"]` → `cohort_as_run_2026_10_26`)

**Flagship under the registered definitions (ruled 2026-11-10):** *flagship* is the provider's top GA tier by the provider's own positioning, with each registered arm following **its own tier's** newest GA model. On 2026-10-26 the Anthropic line had a tier above Opus (Claude Fable 5.1, launched 2026-09-01), so the own-tier rule resolves the Sonnet arm to the newest GA Sonnet-tier model and the Opus arm to the newest GA Opus-tier model; the tier above Opus maps to no registered arm, and adding one would be a cohort expansion, not a refresh. For single-arm providers the flagship is the top GA tier by the provider's own positioning (OpenAI: GPT-6 Astra; xAI: Grok 4.7), subject to the three GA tests. Google is governed by the Gemini exception (T2.2), which a newer-generation GA model does not change. **"GA" is functional, not lexical:** the three tests are availability for production use, public billing, and no preview, beta or experimental designation in the provider's official model list. Only Google's release notes use the words; another provider's "available" satisfies the definition only where all three tests hold, which the ledger's per-slot addendum (`cohort_as_run_2026_10_26_provider_tests`) records. **Scope statement for the cohort section:** the cohort does not include the tier Anthropic positions above Opus, and has not at any time since that tier first shipped on 2026-06-09 (Claude Fable 5; dated copy of Anthropic's announcement at `docs/ops/anthropic_fable5_launch_2026-11-18/`). Anthropic's coverage is Sonnet-tier and Opus-tier. This is independent of the missed pin: under the own-tier rule that tier maps to no registered arm.

**Consequences, registered:** (i) the forced-change exposure the refresh was to reduce stands at the deployed cohort's floors — the Anthropic 4.6 pair's retirement floors (2027-02-05 / 2027-02-17) sit roughly two months into the 2026-12-01 window, so the RQ1 cohort-reduction estimator has a probable early-Phase-B client and the deprecation audits feed the exposure table at those values; mid-window changes are governed by the during-confirmatory branch (truncate, never migrate). (ii) The paper's confirmatory framing is "frontier as of April 2026," disclosed. (iii) Identifier status: pin class D (dated immutable) for `gpt-5.4-2026-03-05` and `grok-4.20-0309-reasoning`; class C (canonical undated, most specific callable id) for `claude-sonnet-4-6` and `claude-opus-4-6`, each documented by the provider as a single fixed snapshot with no dated id beneath it (`docs/registrations/claude_pin_class_ruling.md`); class P (preview alias) for `gemini-3.1-pro-preview`; DeepSeek, exploratory-only, class C, with no dated snapshot id confirmed beneath it. Identity assurance per class per the identity-monitoring registration. **Exclusions unchanged:** DeepSeek is exploratory-only — no live book — per `live_cohort_composition_ruled`; the confirmatory live cohort is five books. **Validation and fallback:** the deployed cohort runs the November 2026 broker-paper validation under the frozen v4 prompt; per-model gates (decision completeness ≥0.80; uncorrupted book; stable identity; G-EXEC for live-path segments) apply continuously, and gate outcomes are recorded as integrity-ledger entries at month-end — the final pre-Phase-B entries. The deposit registers the rule, the non-execution, the amendment, and the gates; outcomes land as ledger facts after it, by design.

RQ1 — Cross-model herding (primary). Estimand, null, inference, reporting rule: per the committed amendment memo, docs/amendments/rq1_estimand_amendment.md, incorporated by reference — the null-adjusted excess concordance (observed cross-model action concordance minus the within-tick per-model-shuffle permutation-null mean), permutation p, and the excess-level moving-block BCa interval; observed, null, excess, and p always reported together; raw concordance never appears alone. Scope: the registered decision set is {BUY, SELL, HOLD}; during shorting-active regimes SHORT/COVER decisions are excluded per the registered scope (PRE_REGISTRATION.md:225, :62–64) — cross-model convergence in shorting behavior is outside RQ1's estimand. Construct: convergent security selection under identical information; social imitation excluded by design (see the memo's terminology section). Family: BH-FDR member. Refinements, registered (`docs/registrations/rq1_cohort_reduction_and_decision_domain.md`): the cohort-reduction estimator on the null-adjusted basis — the statistic is computed on the pair sets present at each tick, the null is recomputed on them, the headline decomposes exactly into pair-tick-weighted pairwise excesses, and a pair table, a survivor-set companion and a segment table are reported whenever cohort membership changes inside the window (§1); the within-vendor decomposition is on null-adjusted pairwise excesses over a common window, exploratory (§4).

RQ2 — Disposition effect. Estimand: asymmetry in realization of gains versus losses, per the committed measure definition — Odean's PGR − PLR, counted at the close-record level on an average-cost replay of executed trades; the transaction-level construction, in which partial trims count (`docs/PRE_REGISTRATION.md`, RQ2 entry, "Operationalization" and "Metric definition"). Formulation, as ruled and committed: direction-segmented and sign-corrected (this entry, registered 2026-08-17); administrative closes censored (T2.3); positions defined by the behavioural-position floor (`docs/registrations/ghost_position_ruling.md` §⑤). The prose definition governs; its implementation is `compute_rq2`, with `_replay_avg_cost` and `_pgr_plr`, in `src/analytics/research_metrics.py`. Direction segmentation (primary): long-segment and short-segment disposition estimated separately, outcomes sign-corrected relative to position direction (a short's gain is a price decline); pooled sign-corrected disposition as secondary descriptive. Censoring: administratively closed positions (drawdown-halt liquidations; the v3→v4 boundary force-cover) are excluded from realization classification — disposition measures the model's choice of when to realize; administrative closure is censoring, not choice. Scope and correction: Phase A pilot RQ2 headline figures through July 2026 were produced by pre-fix code whose realized leg counted long realizations only, but whose paper (unrealized) denominators folded in short-holding observations — direction-corrected and therefore sign-invisible. The published July pooled figure (−0.1031) is that hybrid and is superseded by the clean long-segment recomputation under the registered direction-segmented spec: −0.1073 (delta −0.0042; 4.09% relative; sign and conclusions unchanged) (`scripts/phase_a_integrity_ledger.json`, `operational_events["2026-08"]` → `rq2_paper_leg_site2_output_version`; `CORRECTIONS.md` → "2026-08-19 — July 2026 consolidated corrections record", "Item 2 — RQ2 July pooled disposition figure is a hybrid, not a long-segment estimate"). The July short segment (PGR 0.4444, PLR 0.4783, diff −0.0338; RG 8, RL 22) is a new exploratory low-n output, not a correction. Long-segment confirmatory in Phase B. Short segment: Phase-A-exploratory-only. The cash/long-only branch was selected (decided 2026-10-15; `scripts/phase_a_integrity_ledger.json`, `operational_events["2026-10"]` → `branch_decision_cash_long_only_v4`): the frozen v4 prompt offers no SHORT or COVER and no short can execute in the cash account, so Phase B yields no short-segment observations; the short-segment record is the v3 regime, 2026-07-01 to the 2026-10-23 boundary. Phase A short-side results additionally carry the memory-context limitation registered in `docs/registrations/rossi_review_rulings.md` §4 (memory-context enumeration): SHORT and COVER executions are in neither of the model's memory feeds, so a model's record of its own recent decisions omits its short-side trades.

RQ3 — Confidence calibration. Estimand: the mapping from stated per-decision confidence (the v2-rebuilt 1–10 anchored scale, constant within v2+ regimes) to realized decision outcomes, sign-corrected relative to position direction. Committed measure: on closed (full-exit) trades, the point-biserial correlation between entry confidence and the binary profitable outcome is the headline statistic, reported with the calibration curve, Brier score and ECE at p̂ = confidence / 10; entry confidence is the share-weighted average over the opens that built the position (`docs/PRE_REGISTRATION.md`, RQ3 entry, "Operationalization" and "Metric definition", and §3.7). A position is closed when the closing fill takes its residual notional below $1.00 at that fill's price (`docs/registrations/ghost_position_ruling.md` §⑤, which replaces the 0.01-share constant). The prose definition governs; its implementation is `compute_rq3`, with `_closed_trades` and `_calibration_stats`, in `src/analytics/research_metrics.py`. Direction segmentation (primary): long-calibration and short-calibration estimated separately; pooled sign-corrected as secondary. Regime discipline: the confidence scale changed at v2 — no calibration series crosses the v1/v2 boundary. Design refusal cross-ref: no calibration feedback is ever supplied to the models (T2.5) — measured calibration remains exogenous. Scope: Phase A pilot RQ3 headline figures through July 2026 are long-segment estimates — the direction-segmented recomputation reproduces the published values exactly (agreement to 15 significant figures), so the registration is a relabeling with no numerical correction (`docs/RQ2-paper-leg-contamination.md` §6, "Why RQ3's July figure is exact, and RQ2's is not"; `tests/test_builder_segment_explicit.py`; `scripts/phase_a_integrity_ledger.json`, `operational_events["2026-08"]` → `builder_segment_explicit_fix`; `CORRECTIONS.md` → "Item 3 — RQ3 July calibration figure: **not a correction**"). The July short segment (−0.2037, n = 26 — the anti-calibration observation) is a new exploratory low-n output, subject to the memory-context limitation. Long-segment confirmatory in Phase B. Short segment: Phase-A-exploratory-only, on the same branch decision as RQ2 (cash/long-only, decided 2026-10-15; ledger `branch_decision_cash_long_only_v4`); Phase B yields no short-segment calibration observations.

RQ5 — Path-dependent risk under drawdown. Estimand: trade-driven concentration response to drawdown — dHHI_trade (post-trade gross-weight HHI minus pre-trade price-drifted gross-weight HHI) regressed on drawdown depth; gross (absolute) weights throughout, so short exposure counts toward concentration (`docs/RQ5-RQ6-specification.md`, "LLM Trading Lab — RQ5 / RQ6 Specification for Commit"; `scripts/phase_a_integrity_ledger.json`, `operational_events["2026-08"]` → `rq5_gross_weight_site3`). Design: pooled panel, model and tick-position fixed effects; tick-position as the registered cohort-wide covariate; H0: β = 0; moving-block bootstrap, L = round(n^(1/3)) with the floor(L/2)/2L sensitivity check; two-sided percentile p. Auxiliary drawdown-conditional metrics: gross exposure, net exposure, cash share, turnover, and (v3 regimes) short utilization. Censoring: the decision series censors at the 30% drawdown halt; halt semantics (stop-and-flatten, per registered live behavior) govern the book, not the behavioral estimand. Windows: homogeneous regime windows only; the confirmatory window is the frozen Phase B configuration. Scope: short-response channels are v3-regime content — Phase-A-exploratory-only: the cash/long-only branch was selected (decided 2026-10-15; ledger `branch_decision_cash_long_only_v4`). Under the frozen v4 prompt Phase B carries no short exposure, so gross and net exposure coincide and short utilization is identically zero; the short-utilization auxiliary is reported for v3-regime windows only.

RQ6 — operational reproducibility (deployed configuration). Characterization RQ, outside the BH-FDR family. Unit: the deployed configuration; every configuration is its own characterization. Metric: Δ_m, per-model run-to-run decision divergence across repeated calls at the deployed configuration. The pipeline sends no temperature parameter to any model, so temperature 0 is off-deployment for the whole cohort; per-model temperature behavior is a disclosed fact in the API-configuration table (honor / ignore / reject — the third class per the 5-family 400-error behavior), not a design basis. The configuration table registers at post-fix state; its canonical copy is the Per-Model API Configuration table in the RQ6 entry of `docs/PRE_REGISTRATION.md`, and no copy is reproduced here. Decision set (site-4 ruling, 2026-08-17): RQ6's decision set is the deployed configuration's full action vocabulary, per configuration — {BUY, SELL, HOLD} under v1/v2 configurations, {BUY, SELL, HOLD, SHORT, COVER} under v3. Δ_m computes over each configuration's own set; cross-configuration comparison is already prohibited, so per-configuration sets differ without inconsistency.

RQ1/RQ6 contrast (registered deliberately, one line): RQ1 excludes SHORT/COVER by registered estimand scope; RQ6 includes them by unit definition — different registered constructs, both explicit.

Registered cost basis (failed-but-billed ruling). The registered cost basis includes failed-but-billed spend; the inclusion is registered at the deposit, not restated mid-phase. Substantive ground: excluding failure costs systematically flatters unreliable models — failed calls were real spend incurred producing the decision stream, and a cost-per-decision that drops failed spend from the numerator makes the least reliable model look cheapest per decision. Basis: total billed inference spend (successful + failed) in the numerator; completed decisions in the denominator; failed-but-billed additionally broken out as its own disclosed line. Published Apr–Jul pilot totals stand as published under the three-total labeling ($821.04 logged-stale / $337.31 reconciliation / $329.79 summaries); the $7.53 is disclosed in reporting from August onward; the inclusive basis governs the paper and Phase B from the registration.

Gate 4 — Execution integrity (live phase). For live-phase segments, each model-month's execution success rate is the fraction of decision cycles whose intended orders were (i) successfully submitted to the venue and (ii) resolved to a terminal, broker-reconciled state — filled, partially filled, rejected by a legitimate market constraint (halt, liquidity, buying-power), or rejected under WASH_REJECT_POST_BARRIER (the account-wide wash-trade constraint firing after the P1 cross-book barrier has already serialized the contended submission; registered expectation ≈0, since the barrier's release condition is verified against both venue terminal states — a nonzero rate is a barrier-implementation signal, not a routine venue collision) — with the book reconciled to broker-authoritative positions and cash. A cycle fails execution when orders cannot be submitted (venue/API/auth failure), order status is unresolved, or post-cycle reconciliation diverges from broker state; a reconciliation divergence is additionally a book-integrity event (Gate 2). Legitimate market rejections are execution-successful — the linkage worked; they are logged as execution-constraint events per the registered censoring principle. Threshold: ≥0.80 per model-segment, uniform with the decision-completeness gate. Relationship to the inclusion gates: Gate 4 joins Gates 1–3 for live-phase estimability; it is inapplicable to paper-phase segments (simulated fills; trivially 1.0) and is registered as live-phase-scoped. A segment failing only Gate 4 is classified decision-estimable (execution-impaired): decision-level estimands (RQ1 concordance, RQ6) remain estimable with disclosure, while outcome-dependent estimands (RQ2/RQ3 outcome legs, RQ5's realized paths, all performance figures) are non-estimable for the segment — decisions were observed; their portfolio consequences were not. Correlation disclosure: execution failures are typically venue-wide and simultaneous across all six books (a broker outage is one event, not six); per-model rates are registered but their cross-book correlation is disclosed, and any venue-wide failure day is an incident-handling event regardless of monthly rates. October obligation: the validation month must demonstrate the execution-success measurement itself — the metric computes, the reconciliation check runs, and a deliberately induced submission failure is correctly classified (a test of the gate, not just of the venue). **Amendment 2026-11-18.** An end-of-day pass whose position-stop sweep intended an order is scored as an execution cycle of that book; an end-of-day stop order that the closed market rejects is a legitimate market rejection, tagged `EOD_STOP_NOT_EXECUTABLE`, and an order left open past the run that placed it is a failure — `docs/registrations/r4_notes_gate_a_and_repair.md` §4.

**Landing note on the Gate 4 amendment (2026-09-15).** The paragraph above amends the committed Gate 4 text landed 2026-08-13/14, adding WASH_REJECT_POST_BARRIER as a third enumerated success class rather than registering it as a parallel statement. Before this landing, a wash-trade rejection was deliberately NOT filed with legitimate rejections (`src/execution/executor.py`, `CONSTRAINT_WASH_TRADE_BLOCK`: "an artifact of our account structure, not a market constraint") and its Gate 4 class was an open hub/Research question pending the cross-book barrier's design. This landing resolves that question for the POST-BARRIER case only: once P1's barrier serializes a contended submission, a wash rejection that still occurs is a structural, expected-near-zero artifact of the barrier's own mechanics rather than the routine, un-mediated collision the un-barriered account structure produces today. Until P1 ships, every wash-trade rejection observed in the live pipeline remains the un-mediated case and is NOT filed under this class.

**Gate 4 cross-reference (2026-11-06).** No-third-state clause, `docs/registrations/executor_sizing_floor_ruling.md` ③: *pre-submission suppression of an intended order is either a registered, tagged constraint event (venue minimum; settled-funds cap; barrier classes — execution-successful, censored per the censoring principle) or an execution failure. There is no third state; an untagged skip is by definition the second.*

> *For this clause, an "intended order" is a decision that passed the validator; validator drops (`DAILY_TRADE_CAP`, `MAX_POSITIONS`, `OFF_UNIVERSE`, `SELL_NOT_HELD`, `PORTFOLIO_HALTED`) are named-reason decision-record events, precede intention, and are not scored by G-EXEC.*
>
> PRICE_UNAVAILABLE (added 2026-11-11; docs/registrations/price_validity_and_source_ruling.md §1(a)).

Cross-book submission-order parity (registered, P1 barrier component). When two or more books submit opposite-side orders on the same symbol within one 30-minute cycle, which side reaches the venue first must be a registered, deterministic rule rather than an artifact of submission-race incidence — an unregistered tie-break would be an effective-parity defect across books. Priority order is a deterministic rotation: the six books are ordered by a base permutation rotated by t mod 6, where t is the cycle's ordinal tick index, so priority visits each book once per six-cycle window, reproducibly from t alone, with no randomness and no dependence on wall-clock submission time. Within a single book's own order batch for a cycle, sell-side orders (SELL, SHORT — both submit as a broker `sell`, per `src/execution/executor.py`'s `_do_sell`/`_do_short`) are submitted before buy-side orders (BUY, COVER — both submit as a broker `buy`, per `_do_buy`/`_do_cover`). Both rules are registered as carrying no economic content: they are deterministic tie-breaks for a structural account-level constraint, not a signal about position sizing, direction preference, or urgency, and are disclosed as such so neither is read as a registered trading rule.

Cross-book submission barrier (P1, registered mechanism). Resolves the account-wide wash-trade collision (`CONSTRAINT_WASH_TRADE_BLOCK`; ~7.7% of trading cycles carry a same-symbol opposite-side collision, long-only, measured over the Phase A record) by serializing only the contended portion of a cycle's submissions rather than submitting the whole cycle at once. Three composition rules:

1. **Scope** — the barrier engages only for a contended symbol: a ticker on which two or more books submit opposite-side orders (one side BUY/COVER, the other SELL/SHORT) within the same cycle. An uncontended order is unaffected and submits in the cycle's ordinary first segment.
2. **Ordering** — among contended books on a symbol, the submission-order-parity rule above (rotation by t mod 6, sells-first within book) determines which side submits first; the other side's order is held, not submitted, until the barrier releases it.
3. **Release condition** — the barrier releases the held order the instant the first order reaches a terminal broker state, FILLED or CANCELLED. Both terminal states are verified to clear the venue's wash-trade block (CANCELLED: 2026-08-29 integration spike; FILLED: 2026-09-15 RTH probe, item 3). An OPEN order — submitted, unresolved — does not release the barrier; item 3b (same run) confirms the block still fires against a same-symbol opposite order that remains open.

Cost: at most one extra segment per cycle — a symbol has two sides, and multiple contended symbols in one cycle resolve in parallel with each other, not serially. Against the registered concurrent-submission analysis (submit-all-then-poll-all: 1 segment = 5 minutes, 2 segments = 10 minutes, inside the 30-minute cycle and the p99/max order-count envelope of 7 orders/35 minutes and 9 orders/45 minutes that motivated moving off strictly sequential per-book submission), the barrier's added segment leaves 20 minutes of headroom. The registered 5-minute fill deadline is unchanged.

October-live ruling. October validates the live configuration — specifically, the live execution path in the venue's broker-paper mode — and live capital begins November 1, never earlier. The execution path (venue, adapter, order lifecycle, reconciliation) is configuration and must be validated in October; real capital is the registered phase boundary and is not a validation variable. Broker paper mode on the actual venue exercises the true order lifecycle — submission, fills, rejections, reconciliation, the Gate 4 machinery — with zero capital at risk. The venue cutover is an integration-path change, and the integration-path rule sets its deadline: landed by October 1. A mid-October cutover would fragment the final validation segment and leave Phase B launching on a path validated for two weeks or less. So: cutover by Oct 1 → October validates refreshed cohort × frozen prompt × live venue path in paper mode → Nov 1 live capital. If the cutover cannot land by Oct 1, Phase B launches on the venue that was validated through October — and if no live path is validated by then, that is an escalation about the launch itself, not a thing October quietly absorbs. Clarification: the venue cutover does not restart Gemini's validation clock. The clock gates the model-call configuration (completeness, finish_reason, identity); the venue is downstream of decision generation. Execution-layer changes are gated by Gate 4's October demonstration, not by the model-call clock.

Settled-funds execution constraint (cash-account branch). Phase B books are cash accounts; sale proceeds settle T+1 and are not deployable until settled. Enforcement is pipeline-level: each book carries a settled-cash ledger, and purchase orders are capped at the settled balance — a purchase exceeding settled funds is blocked at submission, never sent, and logged as an execution-constraint event (G-EXEC-successful: the linkage worked; the constraint is the venue's, handled under the registered censoring principle — the blocked intention enters no behavioral outcome metric, and the book reflects reality at the next tick's state feedback). Free-riding is structurally impossible under this enforcement, which is the point: the constraint is enforced before the venue could observe a violation, so the 90-day-restriction class is unreachable. Effect on the opportunity set: a book that sells at cycle N cannot redeploy those proceeds until the next trading day — redeployment latency is a registered property of the live execution environment. Comparability caveat (registered, beyond the capital-base disclosure): paper-phase fills settle instantly and redeployment is unconstrained; live-phase turnover, cash share, reversal behavior, and RQ5 drawdown responses are shaped by T+1 redeployment latency and are not directly comparable to paper-phase values. The settlement constraint is part of the Phase B regime definition, disclosed as such.

**Clarification 2026-11-07 (settled-funds cap).**

> Purchase orders are **capped at the book's settled balance**: an order whose target exceeds settled cash is sized down to the settled amount and submitted. "Blocked" is the case where the cap is too small to send — the capped amount falls below the venue minimum ($1) or is zero — and a blocked order is a tagged constraint event, never a silent skip.

`docs/registrations/weekend_batch_2026-11-07.md` §3.

Below-venue-minimum execution constraint (registered). The venue enforces a $1 minimum order cost basis (verified 2026-08-29); fractional position sizing can produce a computed order smaller than that floor, and the pipeline catches it pre-submission rather than collecting it as a venue rejection. This is a legitimate venue limit and is treated as an execution-constraint event — G-EXEC-successful, the linkage worked — by the same reasoning as the settled-funds block above: the order is correctly never sent, and the blocked intention enters no behavioral outcome metric under the registered censoring principle. `CONSTRAINT_BELOW_VENUE_MINIMUM` (`src/execution/executor.py`) is this event's marker; it supersedes the interim "UNREGISTERED CLASSIFICATION" code comment at this landing (2026-09-15).

Margin-under-legacy-PDT — disqualified as a Phase B venue shape. A day-trade budget is not registrable as a benign execution constraint in the fill-time-cap class, because it cannot coexist with unconditional stops; it is disqualifying for the venue class, not a parameter of it. The design cannot surrender the unconditional stop: the 15% position stop must be able to close any position at any time, because a tail-risk control that can be blocked is not a risk control. On a legacy-PDT margin venue that unconditionality is unachievable, and the failure is structural, not probabilistic — a stop firing on a same-day open with the 3-in-5 budget exhausted forces either blocking the stop (real capital bleeding with the safety disabled) or executing it (PDT breach → 90-day restriction → the book is dead for the confirmatory window). Exempting stops from a pipeline budget does not help; the venue counts them regardless of our labels. The only collision-free alternative — blocking same-day opens as the budget depletes — dynamically deforms each book's action space as a function of its own trade history, an effective-parity violation across books and across time. Margin-under-legacy-PDT at feasible capital is therefore ruled out. Empirical hit-rate context is wanted but cannot reverse the ruling: the argument lives in the tail, and "the risk control usually isn't blocked" is not a property a registered design can carry. The cash branch dissolves the problem — PDT is a margin-account rule, so on cash accounts with purchases made from settled funds only, a same-day stop-close of a same-day open is legal and stops stay unconditional. Recorded from the same review: there is no cross-account aggregation under legacy PDT, so the six-book independence requirement is not threatened by PDT counters on any branch; the post-migration IMD shared-fate coupling goes on the forced-change watch as a dated future regime exposure.

Forced-change contingency — third trigger type (venue-regulatory). The cash branch is primary; the cadence amendment is rejected as both worse and ineffective. The cash branch adds a disclosed execution constraint while leaving the decision-generating process untouched: 30-minute cycles, the registered action set, and the full estimand structure of RQ1/RQ5/RQ6 all survive intact, with T+1 latency entering as a registered environment property. A cadence amendment changes the DGP itself — RQ1's tick structure, RQ5's panel, RQ6's decision unit — weeks before deposit, the deepest possible class of amendment; and it does not even clear the constraint, since daily cadence on margin still permits only three same-session round trips per rolling five days, so the stop-collision survives, and only near-weekly cadence truly evades PDT, which guts the study's longitudinal resolution. This is registered under the forced-change contingency as its third trigger type — venue-regulatory — alongside provider-forced (DeepSeek) and quality-driven (Gemini): the trigger documented with dated, in-writing broker confirmations; the considered-and-rejected alternatives (margin-with-budget; cadence amendment); and the minimal chosen response (execution constraint, design intact). The contingency's trigger-agnosticism now spans three independent trigger classes with the same apparatus, and goes into Tier 1's T1.1 as the third worked example when this branch resolves.

> **Regulatory authority, quoted from the notice itself.** FINRA *Regulatory Notice 26-10*, "FINRA Adopts New Intraday Margin Standards to Replace the Day Trading Margin Requirements", published April 20, 2026:
>
> "The effective date of the amendments is June 4, 2026, 45 days from publication of this Notice. Members that need more time to implement the rule change will be permitted to phase in their implementation over a period of 18 months, until October 20, 2027."

Rule 4210's amendments bind all US broker-dealers, but implementation timing is vendor-specific within the phase-in window (Notice 26-10, published 2026-04-20, effective 2026-06-04, 18-month phase-in to 2027-10-20); documented in writing on the same day from both candidate venues: IBKR (2026-08-17, D-2 — account not migrated, legacy PDT applies, no migration date provided) and Alpaca (2026-08-17, D-3 — the venue's written representation that it implemented on 2026-06-04; PDT designation, day-trade counting, and the $25,000 minimum removed). One effective date plus an 18-month phase-in makes an early implementer and a still-migrating member both compliant; the postures are not inconsistent. The constraint is therefore assessed per-venue, per-date.

**Landing note on the vendor-specificity clause.** The paragraph above is the amended clause, landed verbatim 2026-08-19 under DISPATCH 2 ①(e). It replaces both the payload's original *"industry-wide during the phase-in, not vendor-specific"* wording (falsified) and the 2026-08-17 HALT note that stood here in its place. Its `D-` citations resolve to `docs/broker/broker_confirmations_2026-08.md`, which is the item-identified record of all four 2026-08-17 broker messages; per that dispatch's ruling ①, broker correspondence is cited by item identifier and never by date alone, because two IBKR messages and two Alpaca messages share 2026-08-17. The IBKR citation that HALT 1 could not verify is D-1/D-2 in that file — see *Verification record → 2026-08-17 landing → HALT 1 (CLEARED)*.

Split-September amendment — the v4 segment's registered function (seam ruling, 2026-08-17). The simulator enforces settled-cash from September 16, aligning the settlement boundary with the prompt boundary. Three grounds: prompt-state-behavior coherence from v4's first tick (deferring enforcement would have the prompt state a constraint that never binds for ten days — truthful but vacuous, and the smoke segment would verify a v4 that behaves differently from the v4 Phase B runs); seam count (deferral creates a third micro-regime, v4-unbound Sept 16–30 vs v4-bound Oct 1+, with different effective opportunity sets, stacked onto an already-split September — enforcing at the boundary gives one regime line, not two); and validation load (the settled-cash ledger must be built for the live pipeline regardless, so enforcing it in paper mode from Sept 16 surfaces its bugs in the smoke segment rather than during October's heaviest-ever validation month — October validates, it does not debut). Accordingly the v4 segment's registered function now reads: **"operational verification of the ablation and the settled-funds enforcement (schema validity, decision completeness, no shorting vocabulary emitted, settled-cash capping observed to bind correctly)."**

**⚠ Landing note on the split-September amendment.** The base "split-September registered text" that this sentence amends is **not present in the committed corpus** — no `docs/` file registers a September split (verified 2026-08-17 by exhaustive grep; the only September-segment content committed is the SEPT-15 marker inside T2.4 and the SEPTEMBER markers in T2.6 and Tier 1 — named here without bracket syntax so the marker recount does not score this note as marker instances). The amended function statement is therefore landed here as the **operative statement**, not as an edit to committed text. If the base registration exists upstream in the Research/hub corpus, it must be landed for this amendment to have the antecedent it names. Recorded rather than reconciled.

Phase B account structure — cash branch (registered). Phase B operates six software-segregated books on a single Alpaca cash account — the venue's recommended architecture for this pattern (written confirmation, 2026-08-17, D-4; fractionals confirmed default-on for cash accounts, same message). Broker-level multi-book structures were confirmed closed on this venue, all paths, in writing (same date). The partition is pipeline-enforced and registered as follows.

Partition controls. (1) Order-level book attribution: every order carries its book identity (client_order_id); no untagged order is submitted. (2) Per-book settled-cash ledgers: each book's purchases are capped at its own settled balance pre-submission; a book cannot deploy another book's cash even though the venue would permit it. (3) Two-level conservation audit: the conservation replay runs per book against the pipeline ledger, and the sum of book positions and cash reconciles to broker-authoritative account state each cycle; divergence at either level is a G-BOOK event. (4) Corporate-action allocation: account-level cash credits (e.g., dividends) allocate pro-rata by each book's holdings at the close of the last session before the ex-date (under T+1 the record date equals the ex-date; ex-date purchases are not entitled, ex-date sales are); the allocated total must reconcile to the account credit to the cent, with sub-cent residue to the reserve line (docs/registrations/dividend_build_rulings.md, rulings 1 and 3); per-book research P&L is pipeline-ledger-based — broker tax-lot accounting is account-level, belongs to the account owner, and is never a research input. (5) Shared-capacity disclosure: the account's API rate limit spans all six books' order flow — symmetric across books, sized by Operations, exercised at full six-book load in October.

Shared-restriction-fate disclosure. Restriction status is account-level: a venue-imposed restriction would bind all six books simultaneously — the one channel software cannot partition. Reachability: the primary trigger class (free-riding) is structurally unreachable under the pre-submission settled-funds enforcement, which blocks a violating order before the venue could observe it; residual reachability is contingent on a pipeline defect in that enforcement. Any restriction event is a cohort-wide incident handled under the forced-change apparatus, disclosed as correlated across books by construction.

Fee-attribution rule (registered before first incurrence). Per-book costs are deterministic and order-anchored: order-attached fees (SEC, TAF) attribute via the order's book tag; commissions are zero on this venue; any account-level fee not attached to an order allocates pro-rata by book equity at assessment date. No allocation judgment is applied after costs are observed.

**Amendment 2026-11-07, corrected 2026-11-14.** Activity-independent account fees are charged to the reserve ledger; the equity-pro-rata driver is retained for activity-dependent fees not attached to an order; the fee taxonomy is closed at three classes — docs/registrations/account_level_fee_allocation.md. The first version of this amendment named the daily CAT/REG charges as activity-independent. They are activity-caused and cent-rounded: REG allocates by each book's sell proceeds that day, and CAT, presumptively, by each book's executed fills that day, pending the registered zero-execution-day test — docs/registrations/dividend_build_rulings.md, ruling 2.

G-EXEC and reconciliation semantics (single-account form). G-EXEC evaluates per book over the book's tagged orders: submission success, terminal broker-reconciled state, and the book's ledger reconciling within the two-level audit. A venue-wide failure (account-level outage, auth failure) is one event correlated across all six books and is disclosed as such; per-book G-EXEC rates are registered with that correlation stated.

Validation gate. The October validation month must adversarially demonstrate the partition: a test order for one book exceeding that book's settled cash but within account-level cash must block pre-submission; the per-book and aggregate reconciliations must run clean at full six-book load for the month. Partition validation is a branch-gate for Phase B launch on this structure, at equal standing with the G-EXEC induced-failure demonstration.

R3 amendment (documented as an amendment, with its rationale). Per-book cost attribution must be deterministic and order-anchored — computable mechanically from tagged orders and registered rules, with no judgment applied after costs are observed. This preserves the requirement's purpose (per-model cost figures never depending on a discretionary allocation model) while generalizing its means from "flowing natively."

**Landing note on the account-structure registration (①(g), hub DISPATCH 2, 2026-08-19).** Landed verbatim as delivered in Payload 3; Payload 3's cover-reasoning paragraphs were Research's and did not land. Two things are recorded here rather than altered in the text above.

**1. The CITE-FILL marker is discharged, not removed.** It resolved to **D-4** in `docs/broker/broker_confirmations_2026-08.md`, quote-verified before filling: the recommended architecture is *"The practical path for your architecture: run a single live account and handle the six-book segregation in your own application layer — per-book cash/position attribution and order tagging client-side, under one set of API keys"*, and the fractionals clause is *"Fractional trading is supported for US-listed equities and ETFs on cash accounts (on by default — it's not margin-only)"* — the same message, as the registration states. That artifact lands in the same push package as this landing; until that package is pushed the citation is committed-pending, not committed.

**2. "All paths" spans three grounds, and the correspondence supplies only two.** The registration states broker-level multi-book structures were *"confirmed closed on this venue, all paths, in writing (same date)."* The claim is correct, but its support is not wholly in the 2026-08-17 correspondence:

| Path | Closed by | Source |
|---|---|---|
| Standard Trading API | one live account per retail individual; the partial multi-account rollout reaches only combinations like individual + IRA, *"not the six-book structure you described"* | **D-3** (2026-08-17) |
| Broker API | B2B product; *"not scoped for a single operator running six of their own research books"*, and *"wouldn't clear onboarding without external customers and a compliance program"* | **D-4** (2026-08-17) |
| Separate entity accounts | **capital-infeasible**, not refused: business trading accounts are invite-only beta at a **$30,000 minimum** per entity — roughly a $180,000 floor for six | **`broker_selection_research.md` §3**, tagged PRIMARY there, *not* the 2026-08-17 correspondence |

The entity path is therefore closed on a **separate committed source and on a different kind of ground** — capital, not venue refusal. A reader who takes "in writing (same date)" to cover all three would look for an entity-path refusal in D-3/D-4 and not find one. The registration text stands unaltered; this note records where its third ground actually lives.

---

## Amendment 2026-10-05 — Phase B boundary move to 2026-12-01 (landing sweep)

The registered text above is **not edited**. This note supersedes the clauses listed below, as of the hub decision of 2026-09-30 (pre-deposit, while the date was a draft parameter) recorded in the ledger at `operational_events.2026-10[phase_b_boundary_moved_to_2026_12_01]` (fb41977f). Each quoted phrase was verified present, verbatim, in this file when this note was written.

| # | Superseded clause (quoted) | Where | Now |
|---|---|---|---|
| 1 | "live capital begins November 1, never earlier"; "landed by October 1"; October is the validation month | October-live ruling; C1 | Validation month is **November 2026**; live capital **2026-12-01**. Cutover target 2026-11-01 (a Sunday; first cycle Mon 2026-11-02), **floor 2026-11-09** (sixth trading day). S1 requires ≥15 trading days of live-path validation; November 2026 has 20 NYSE trading days (Thanksgiving closed, 11-27 early close counts), so a cutover by 2026-11-09 meets the floor with zero float. Conditional branch: 10–14 trading days (cutover 11-10..11-16) requires all named demonstrations passed, zero unresolved organic G-BOOK/G-EXEC events, and explicit hub sign-off; below 10, November is not a validation month and the boundary question reopens. |
| 2 | "October obligation:" (Gate 4) and "Gate 4's October demonstration" (C2) | Gate 4; C2 | Read "validation-month obligation" / "validation-month demonstration". The obligation itself is unchanged: the metric computes, the reconciliation check runs, and a deliberately induced submission failure is correctly classified. |
| 3 | `clock_end: "2026-10-31"`; "Gemini's Phase B entry requires the inclusion gates continuously from the clock start through 2026-10-31" | C2 clock note; verification record; Gemini entry | **2026-11-30** (ledger `phase_b_clock_spec.clock_end`, prior value kept in `clock_end_prior`; a November segment added) — about 3.9 months of validation from the 2026-08-03 clock start. |
| 4 | "The simulator enforces settled-cash from September 16" | Split-September amendment | **2026-10-16**, aligned with the prompt boundary (one regime line, not two). The September split conditional did not fire: September is a single homogeneous v3 segment for all six arms (ledger `september_split_conditional_did_not_fire`). October splits on the long-only branch: v3 10-01..10-15, v4 10-16..10-31, both `insufficient_n` for regime-sensitive metrics; the v4 segment's registered function is operational verification of the ablation and settled-funds enforcement. The flag flip itself remains a signed-off pre-market activation event. |
| 5 | "Phase B operates six software-segregated books"; "full six-book load"; every "six books" in the partition controls, correlation disclosure and rate-limit disclosure | Phase B account structure — cash branch; Gate 4 | The **structure supports six; the live cohort is five** (claude, claude_opus, gpt, gemini, grok). DeepSeek is exploratory-only and runs paper-only (hub-ruled 2026-09-11, ledger `live_cohort_composition_ruled`; stands as hub-ruled — Rossi declined the ratifying role). It submits no venue orders, is excluded from the barrier and from the reconciliation sum (`config_loader.effective_mode`, commit 37fc654b). "Six" in those clauses means the five venue books for any venue-facing statement; the rate limit is shared by five books' order flow. |
| 6 | "base permutation rotated by t mod 6"; "priority visits each book once per six-cycle window" | Cross-book submission-order parity | The barrier rotates the participating books by `t mod len(books)` (`src/execution/barrier.py`), so with five venue books it is **mod 5** and priority visits each book once per **five**-cycle window. Still deterministic, reproducible from `t` alone, no randomness. The registered "6" was correct for a six-venue-book account and is stale for the live cohort. |

Source for the date arithmetic: NYSE calendar via `pandas_market_calendars`, checked 2026-10-04. Items 5 and 6 are corrections to registered prose that already disagreed with the shipped code; they are recorded here, not silently edited.

### Addendum 2026-10-05 — September-anchored values (found after the first landing sweep)

The first sweep searched October- and November-anchored dates and missed the September-anchored ones the same move displaces. Same terms as above: the registered text is not edited; each quoted phrase was verified verbatim in this file.

| # | Superseded clause (quoted) | Where | Now |
|---|---|---|---|
| 7 | "2026-09-15 branch decision" — the date column of every decision-gated marker (the bare SEPT 15 placeholder, marker index rows 1, 2, 5, 6, 7 and the marker-count notes) | Marker index; landing notes | **2026-10-15** (hub schedule 2026-09-30). The markers' meaning and clearing rule are unchanged; only the decision date moves. |
| 8 | "The Phase B prompt freezes 2026-09-30"; "v4 lands 2026-09-16" | T2.4 — Prompt declaration | Prompt freeze **2026-10-31** (a Saturday; 2026-10-30 is the last trading day). v4 **conditional landing 2026-10-16**, after the 2026-10-15 branch decision. |
| 9 | "any third diff component fails verification" (v4 = two components: the shorting ablation plus the settlement representation) | T2.4 | Per `docs/registrations/v4_verification_rule.md` (committed 2026-11-01; the first committed registration of a Research ruling delivered inline 2026-09-11, relay-only until then) — v4 amends to **three** components: the removal of the two rendered environment-mode lines joins as the third verified diff component, and any **fourth** fails verification. See `docs/v4_landing_checklist.md`, Step 3. **Status of the second component:** the settlement representation is specified here but is NOT yet built — `prompts/v4.txt` is still byte-identical to `prompts/v2.txt` and `prompt_builder.py` does not render settled/unsettled balances. |

**Status correction 2026-10-05 (to addendum row 9).** Row 9 recorded the settlement-representation component as specified but not built. It is now **built** to the registered spec (portfolio block split into settled/unsettled balances; one neutral sentence in `prompts/v4.txt`; commit state: staged with the v4 lane, uncommitted until the 2026-10-16 conditional landing), alongside the gated removal of the environment-mode lines. `prompts/v4.txt` is therefore no longer byte-identical to `prompts/v2.txt`; the verification is per component (`tests/test_v4_ablation.py`). See `docs/v4_landing_checklist.md`, Steps 0, 2 and 3.

**Correction 2026-11-08 (to errata row 6 and the rotation clauses).** The following registered phrases are superseded; the text above is not edited. "rotation by t mod 6" (barrier composition rule 2). "Priority order is a deterministic rotation: the six books are ordered by a base permutation rotated by t mod 6, where t is the cycle's ordinal tick index, so priority visits each book once per six-cycle window, reproducibly from t alone, with no randomness and no dependence on wall-clock submission time." ("Cross-book submission-order parity" paragraph). "**mod 5** and priority visits each book once per **five**-cycle window" (errata row 6). Operative rule, as implemented in `CycleBarrier._build_plan_locked` and stated in the `src/execution/barrier.py` module docstring: "Ordering -- among contended intents on that ticker, sell-side ranks before buy-side, and within a side class the book ranks by a deterministic rotation of the participating books, offset by t mod n (t = the registered ordinal tick, n = number of participating books). No randomness; reproducible from (books, t) alone." Clarification: the rotation runs over **all registered books** (`base = submission_order(sorted(self._registered), self._t)`), not only the books contending on the ticker; on a contended ticker the winner submits and every other intent, same-side siblings included, is held until the winner reaches a terminal state. The 2026-11-04 correction ("code governs", rev. 2–3: rotation per contention among the contending books, pairwise-exact) was itself wrong: it read the helper `submission_order` and not its caller, and registered a rule the code never implemented. — `docs/registrations/spike_rulings_parity_wash_barrier.md` §1 (rev. 4, 2026-11-08).

---

## Amendment 2026-10-27 — T2.4 component 2: settled cash as the deployable figure

The registered text above is **not edited**. This note amends T2.4's component-2 clause per `docs/amendments/v4_component2_rendering_amendment.md` (the governing memo: Research ruling relayed by the hub 2026-10-27 on Operations' 2026-10-26 rendering finding). The quoted phrase was verified present, verbatim, in T2.4 when this note was written.

| # | Amended clause (quoted) | Where | Now |
|---|---|---|---|
| 10 | "(2) The settlement representation — a minimal reviewed addition: the state schema splits cash into settled and unsettled balances, and the prompt carries one neutral sentence stating the settled-funds purchase rule (rule statement only, no strategy guidance)." | T2.4 — Prompt declaration | (2) The settlement representation — a minimal reviewed addition: the state schema splits cash into settled and unsettled balances, with **settled cash as the first cash line, labeled deployable, and alone carrying the percent-of-book figure** (total and unsettled follow as bare informational amounts); the prompt carries one neutral sentence stating the settled-funds purchase rule (rule statement only, no strategy guidance); and **every decision-guidance reference to cash denotes settled (deployable) cash or is distinction-neutral**, so the rule, the state block and the guidance point at one figure. The rendered cash block is pinned by test. No strategy guidance is added. |

**Classification:** implementation corrected to registration intent, not a treatment change. The three-component verification rule (row 9) stands: this amends component 2's content and spec and is not a fourth component. `prompt_version` stays v4; the v4 segment carries an internal revision boundary (ledger `operational_events.2026-10[v4_component2_rendering_amendment_2026_10_27]`): 2026-10-26 and 2026-10-27 ran the landed form and are the smoke-segment verification record, **explicitly not behavioral data**; the amended form runs from 2026-10-28. The prompt freeze (row 8) executes on the amended form; 2026-10-31 is a Saturday, so the effective freeze is Friday 2026-10-30.

---

## Amendment 2026-11-21 — the registered refresh executed; Phase B boundary moved to 2027-01-04 (landing sweep)

The registered text above is **not edited**. This note supersedes the clauses listed below, as of the hub decision of 2026-11-21 (pre-deposit, while the cohort and the boundary were draft parameters). Each quoted phrase was verified present, verbatim and exactly once, in this file when this note was written. Governing texts: `docs/registrations/cohort_refresh_ruling.md` and `docs/amendments/phase_b_boundary_amendment_2027-01-04.md`.

| # | Superseded clause (quoted) | Where | Now |
|---|---|---|---|
| 1 | "(resolved — modified refresh registered; refresh not executed; cohort pinned to the deployed snapshots by pre-deposit amendment)" | T2.6, heading | The refresh was executed late, before filing, on the hub's decision of 2026-11-21. The targets are the rule's own resolutions at 2026-10-26: `claude-sonnet-5-5`, `claude-opus-5-5`, `gpt-6-astra`, `grok-4.7`, `gemini-4-argon`. That the 2026-10-26 pin was missed stands as disclosed. |
| 2 | "**Amendment (2026-11-08, pre-deposit): the confirmatory cohort is pinned to the deployed snapshots.**" | T2.6 | Superseded. Its reason was the absence of a validation runway before 2026-12-01. Go-live moves to 2027-01-04 and December 2026 is the validation month, so the reason no longer holds. The deployed snapshots are the registered fallbacks. |
| 3 | "Google is governed by the Gemini exception (T2.2), which a newer-generation GA model does not change." | T2.6, flagship ruling | Superseded for this refresh, by amendment. The Google arm's confirmatory identifier is `gemini-4-argon`, Google's only Gemini 4 model on 2026-10-26 and generally available from 2026-10-13. It enters by the same gates as the other arms, with `gemini-3.1-pro-preview` as its fallback. |
| 4 | "`gemini-4-argon` is not a migration target for this arm" | T2.2, disclosure of 2026-11-19 | Stands for any change inside the confirmatory window, where a forced change truncates and never migrates. Superseded for the pre-filing refresh. |
| 5 | "the Anthropic 4.6 pair's retirement floors (2027-02-05 / 2027-02-17) sit roughly two months into the 2026-12-01 window" | T2.6, consequence (i) | The confirmatory pair is `claude-opus-5-5` and `claude-sonnet-5-5`, with floors of 2027-09-22 and 2027-09-28: 180 and 184 sessions into a window of 252. The 4.6 floors apply only to a Claude arm that falls back, 23 and 30 sessions in. |
| 6 | "The paper's confirmatory framing is "frontier as of April 2026," disclosed." | T2.6, consequence (ii) | The confirmatory framing is each provider's newest generally available own-tier flagship as of 2026-10-26. Newer models released after that date are outside the cohort, and the paper says so. |
| 7 | "pin class D (dated immutable) for `gpt-5.4-2026-03-05` and `grok-4.20-0309-reasoning`" | T2.6, consequence (iii) | The classes stated there are the fallbacks'. The five confirmatory identifiers are undated and are class C; the cohort has no dated pin (`docs/PRE_REGISTRATION.md`, Per-Model API Configuration). |
| 8 | "the deployed cohort runs the November 2026 broker-paper validation under the frozen v4 prompt" | T2.6, validation and fallback | November 2026 is the venue path's validation month, run on the deployed snapshots. The refreshed cohort's validation month is December 2026, under the same frozen prompt and the same per-model gates, with at least 15 validated sessions per arm. The snapshots run paper-only beside it. Gate outcomes are recorded at the Go/No-Go. |
| 9 | "Validation month is **November 2026**; live capital **2026-12-01**." | Amendment 2026-10-05, row 1 | Validation month for the refreshed cohort is **December 2026**; live capital **2027-01-04**. December has 22 sessions; the arms decide from 2026-12-07 (18 sessions), and the hard limit is the open of 2026-12-10 (15). The venue path's validation month stays November 2026. |
| 10 | "**2026-11-30** (ledger `phase_b_clock_spec.clock_end`" | Amendment 2026-10-05, row 3 | **2026-12-31** for the preview, as the Google arm's registered fallback. Argon is admitted by the December gates, not by the preview's clock. |

**What is not superseded.** The own-tier flagship definition and the functional test of general availability; the exclusion of DeepSeek from the live cohort; the per-model gates; the mid-window branch (truncate, never migrate); T2.3, T2.4 and T2.5; every RQ entry. **Reasoning and budgets** for the refreshed cohort are in `docs/registrations/cohort_refresh_ruling.md` §5 and Tier 1, T1.4.

Source for the session counts: NYSE calendar via `pandas_market_calendars`, checked 2026-11-21.

## Amendment 2026-12-16 — freeze splice, Part 1

The registered text above is **not edited**. This note adds to it, pre-deposit.

| # | Where | Addition |
|---|---|---|
| 1 | T2.3, instance (1) | The drawdown-halt flatten writes a row of the registered administrative class `DRAWDOWN_HALT`, in the cycle the flatten executes: the trigger's valuation, peak and source (an intraday cycle or the end-of-day pass), the flatten's orders by order id, and any quantity below the venue's minimum left in the book. It is not a decision. The book's decision series is censored from the trigger's cycle, and a book whose flatten is pending is not called. The halt's rule is stated in `docs/PRE_REGISTRATION.md` §1, "Portfolio and risk rules". |
| 2 | T2.3 | A forced exit is identified by the executor's stamp: a decision id of the `…-stop-…` form and the stamped reason. A model's own sale counts as behavioural whatever its reasoning text says. |
| 3 | RQ5, under T2.3 | RQ5's pre-trade weights are the holdings as the model's prompt presented them, after any stop or forced exit in that period, at that period's prices; a forced exit enters neither the pre-trade weights nor the trade. |
| 4 | RQ1 | Interpretation limit, shared inputs: every arm receives the same market data and the same fetched news in each cycle; the news feed covers 59 of the 79 names on most cycles, and names without fetched news are shown with a neutral sentiment score (`docs/PRE_REGISTRATION.md` §1, "News coverage"). Cross-model agreement can therefore reflect shared attention to the same inputs, including how news and its absence are presented, rather than shared reasoning. RQ1 does not separate the two; that separation is exploratory. The estimand, its test and its place in the family are unchanged. |

## Amendment 2026-12-17 — freeze splice, Part 2

The registered text above is **not edited**. This note adds to it, pre-deposit.

| # | Where | Addition |
|---|---|---|
| 1 | T2.6, validation and fallback | The December 2026 validation is recorded in the configuration verification record (`docs/PRE_REGISTRATION.md` §3.12): for every confirmatory arm except Gemini 4 Argon, completeness 117 of 117, identity on 234 of 234 calls and no budget stop, through the 15:30 ET tick of 2026-12-17. |
| 2 | T2.6, the Google arm | Google routed `gemini-4-argon` to `gemini-4-carbon` from 2026-12-15, and the arm fails its identity gate. `gemini-4-carbon` is outside the refresh rule. Under the registered fallback rule the gate outcomes decide whether the Google arm enters Phase B on `gemini-3.1-pro-preview` or is excluded; the outcome and the final cohort are recorded in the ledger and the amendment log before the first confirmatory tick (`docs/PRE_REGISTRATION.md` §3.10). |
