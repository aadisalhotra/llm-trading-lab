# A Generally Available Gemini 4 Model — What It Changes for the Gemini Arm, and the T2.2 Disclosure

- **Artifact:** `docs/registrations/gemini_successor_disclosure_ruling.md` — governing text once the hub ratifies it. Routes via the hub; nothing here pushes without sign-off. Zero markers.
- **Ruled:** 2026-11-19 (Research). Answers a question the ledger has carried for Research since 2026-11-10 and that was never ruled.
- **Rev. 2, 2026-11-21.** Replaces `d4a32de9…`. One line is added and nothing else changes: §3's ruling that `gemini-4-argon` is not a migration target stands for any change inside the confirmatory window, and is superseded for the pre-filing refresh that the hub decided on 2026-11-21, under which Argon is the Google arm's confirmatory identifier and the preview its registered fallback (`cohort_refresh_ruling.md` §2).
- **Basis:** `scripts/phase_a_integrity_ledger.json` at origin `294857a`, entries `cohort_as_run_2026_10_26` and `cohort_as_run_2026_10_26_provider_tests`. The provider facts below are the ledger's, from primary pages Operations fetched on 2026-11-10 and 2026-11-14. Research has not re-fetched them.

## 1. The question

The ledger records, for the Google slot: "CONFIRMED (resolved): Gemini 4 Argon, generally available 2026-10-13, before the pin date." Its note ends: "whether gemini-4-argon is a compliant migration target under the Gemini exception is for Research."

Tier 2's T2.2 says: "As of this registration, Google exposes no generally-available pro-tier text model at gemini-3.x; the pinned preview has no compliant migration target." The deposit would carry that sentence with no mention that a newer-generation Google model has been generally available for five weeks.

## 2. What the ledger establishes

1. `gemini-4-argon` is generally available from 2026-10-13 (Google's changelog: "Gemini 4 Argon (`gemini-4-argon`) generally available (GA)") and passes all four of Operations' provider tests.
2. A generally available `gemini-3.1-pro` is "not established from primary sources". The ledger calls this absence of evidence, not a positive statement.
3. The ledger does not establish which tier Argon occupies in Google's line. This ruling does not call it a flagship.

## 3. Ruled

**`gemini-4-argon` is not a migration target for the Gemini arm.** Three registered rules each say so on their own:

1. **The freeze.** Gemini's Phase B entry is conditioned on validated stability of one deployed configuration. A different model voids the validation that admits the arm; validation does not transfer.
2. **The pin.** The confirmatory cohort is pinned to the deployed snapshots by the pre-deposit amendment of 2026-11-08 (T2.6).
3. **The mid-window branch.** A forced change inside the confirmatory window truncates the arm. It never migrates.

A newer Google model could enter only as an expansion arm, exploratory, under the expansion-cohort rule.

**T2.2 stands for the 3.x line and gains a disclosure.** Its first clause is about `gemini-3.x` and remains true on the ledger's evidence. Its second clause reads more widely than it holds: "no compliant migration target" was written when Google had no generally available successor of any generation.

**Registered text, appended to T2.2** (anchor in the 2026-11-19 splice file):

> **Disclosure (2026-11-19).** A newer-generation Google model, `gemini-4-argon`, has been generally available since 2026-10-13 (ledger `cohort_as_run_2026_10_26` and its provider-tests addendum). The statement above is about the 3.x line and stands for it. `gemini-4-argon` is not a migration target for this arm: the arm's Phase B entry is conditioned on its validated deployed configuration, the cohort is pinned to the deployed snapshots (T2.6), and a change inside the confirmatory window truncates and never migrates. The preview-supersession exposure is no longer only structural, because a generally available successor generation exists — docs/registrations/gemini_successor_disclosure_ruling.md.

## 4. Two consequences

1. **The Gemini exception now rests on one leg.** The cohort framework gave two reasons for exempting Gemini from the refresh: its validation clock, and the absence of a compliant upgrade path. The second no longer holds beyond the 3.x line. The first is sufficient and is unaffected. Had the 2026-10-26 pin been executed, the freeze would still have kept the Google slot where it is, so the missed pin changed nothing for this arm.
2. **The exposure is more likely to be realised.** The forced-change table describes Gemini's exposure as a structural preview-supersession risk with no dated retirement floor. With a successor generation generally available, retirement of the preview inside the confirmatory year is more plausible than when that row was written. The deposit-day lifecycle audit checks Google's deprecations page for `gemini-3.1-pro-preview` by name and records what it finds. If a retirement date is published, the row takes it. This is also the case the cohort-reduction estimator exists for (`rq1_cohort_reduction_and_decision_domain.md` §1).

## 5. What this does not do

It changes no model, no configuration and no order. It adds one disclosure to a deposit document.

## Provenance

- 2026-11-10: Operations' cohort-as-run entry found `gemini-4-argon` generally available before the pin date and left the migration-target question for Research.
- 2026-11-14: the provider-tests addendum recorded Argon passing all four tests, and that its price changes on 2026-12-01.
- 2026-11-19: Research found the question unanswered while preparing the Chain 3 re-issue, whose 2026-11-10 draft described the Google slot as unresolved, against the ledger. Ruled as above.
