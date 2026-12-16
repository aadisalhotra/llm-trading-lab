# The Google Arm — `gemini-4-argon` Routed to `gemini-4-carbon`: Rulings

- **Status:** Research's rulings of 2026-12-15 on H-RES-85. They apply rules registered before the event, and add none that bear on the outcome. §6 adds a monitoring start, which is not an analysis change. They are folded into the freeze splice, under §3, and the ledger. Zero markers.
- **Basis:**
  - H-RES-85 as relayed: from the 14:00 ET slot of 2026-12-15 (cycle `20261215T190323Z`), every `cb_argon` response names `gemini-4-carbon`; the guard recorded `IDENTITY_MISMATCH`, abstained and executed nothing.
  - Google's notice: deprecated 2026-12-01; from 2026-12-15 requests "will automatically route to Gemini 4 Carbon". Research has read independent reports of the same notice, citing Google's deprecations page and changelog. The ledger quotes Google's own pages, saved with their dates.
  - `cohort_refresh_ruling.md` (`f6aa5f8c…`) §3, §4, §6 and §7.
  - `lifecycle_and_identity_ruling_2026-11-22.md` §2.4.

## 1. (a) The hub's reading stands, with one condition added

1. **`cb_argon` fails the identity gate,** and not only the count. From the 14:00 slot of 12-15 the model that answers is not the configured one. That is the event `cohort_refresh_ruling.md` §6 item 1 names, and the gate of §3 item 3 that it fails. No later session can repair it: the provider has retired the identifier.
2. **The Google arm enters Phase B on `gemini-3.1-pro-preview`, provided the snapshot passes its own three December gates** (completeness, book integrity and identity, under §4 item 6) at the Go/No-Go. That is §3 item 4: gate outcomes decide, and nobody chooses. If the snapshot also fails a gate, §3 item 7 applies: the Google arm is excluded and the cohort is four.
3. **`gemini-4-carbon` is outside the rule.** It was announced on 2026-10-28, after the resolution date of 2026-10-26, and the limit for new arms passed at the open of 2026-12-10. Taking it now would be choosing a model after the event. The registered handling of a provider's model change is truncation, never migration.
4. **A retirement of `gemini-3.1-pro-preview` in Phase B truncates the arm.** The cohort-reduction estimator then applies for the rest of the window. A preview identifier can also be routed elsewhere, as Argon was. The identity guard is what catches that, and it worked today on the first cycle.

## 2. (b) How it is recorded: as a ledger fact now, in the deposit as a fact known at the freeze, and as a gate outcome at the Go/No-Go

1. **A ledger entry now:** the provider's notice with its dates and the saved pages; the first cycle that returned `gemini-4-carbon`, on each leg; the last cycle that returned `gemini-4-argon`; the guard's action on every cycle since; and `cb_argon`'s validated sessions before the event, 2026-12-07 to 2026-12-14.
2. **In the deposit, at the freeze,** because the event precedes filing and the deposit must not present Argon as a live candidate without saying so:
   - **The configuration table's Argon row** reports verification item 2 as failed from 2026-12-15 at 14:00 ET, the routing to `gemini-4-carbon` by the provider, and that the arm cannot pass the identity gate.
   - **Its lifecycle line** records the deprecation and its dates.
   - **The `gemini-3.1-pro-preview` row** stays the registered fallback row, verified on what the record holds (`h_res_35_rulings_2026-12-04.md` §2 item 2). It adds its lifecycle terms: a preview with no shutdown date as of the freeze, and Google's stated minimum notice for previews, with the page and its date.

   The deposit states **facts.** It does not record the gate outcome, which belongs to the Go/No-Go.
3. **At the Go/No-Go,** the outcome of both the target's and the snapshot's gates lands as a ledger fact under T2.6, and the final cohort goes in the amendment log before the first confirmatory tick, as `cohort_refresh_ruling.md` §7 provides.
4. **This is not a methodology change.** The deposit registered target and fallback so that it would be true under every gate outcome, and this is one of those outcomes.

## 3. (c) The fallback's validation: the record suffices, with no move to the venue

**The registered gates for a snapshot in December are three:** completeness, book integrity and identity (`cohort_refresh_ruling.md` §4 item 6). The venue gate, execution integrity, is a property of the venue path, not of the model.
- The venue path is being validated in December by the refreshed arms' books, and `cb_argon`'s book keeps registering at the barrier under §4 of this ruling.
- The Gemini snapshot's own venue record runs from 2026-11-06 to 2026-12-04.
- Its request path through the adapter is the same on paper as on the venue.

**Moving the snapshot onto the venue path now would be a second configuration change inside the validation month.** No registered rule asks for it. It is not done.

**What is wanted early, not at the Go/No-Go:** the Gemini snapshot's December record to date, against its three gates.
- completeness, against 0.80;
- book integrity;
- identity on every row;
- **its budget stops,** because its 16,384-token cap is unchanged from Phase A (§4 item 5) while thinking shares Gemini's output cap.

If any of these is near failing, the hub and Research should know now, because a failure means a cohort of four.

## 4. (d) `cb_argon` for the rest of December: it stays as it is, abstaining under the guard

1. **No one changes the arm.** The registered handling of an identity event is the guard's: the call is made, the mismatch is recorded, nothing executes. Stopping the calls or closing the book would be a decision taken on the arm after the event, and it would take `cb_argon` out of the barrier's registered set. The venue would then run four books instead of five for the rest of the month.
2. **The book keeps its positions, and its stop sweep keeps running.** The sweep runs before the call, so the 15% stops still protect it. It registers empty at the barrier every tick, as an abstaining book does.
3. **The calls keep evidence that is useful.** They show the routing persisting, and the identity field detecting a provider redirect: Case A of `lifecycle_and_identity_ruling_2026-11-22.md` §2. That is the first observed case.
4. **The cost is small and bounded:** about 13 decision calls and their screening legs a session, for about 11 sessions. The calls run under the cohort timeout. Any that time out are classed as such and abstain the same way.
5. **The series closes with the validation epoch at the 2026-12-31 marks.** Its venue positions are closed administratively before Phase B, as `cohort_refresh_ruling.md` §4 item 3 provides for the snapshots.

## 5. The pre-retirement RQ6 run

`lifecycle_and_identity_ruling_2026-11-22.md` §2 item 2 calls for an RQ6 run before a retirement takes effect. That item governs arms inside the confirmatory window. Argon never entered the window, so the item does not apply and no run is owed.

## 6. (e) The automated lifecycle monitor starts now

**Yes, from the next session.** A notice of about two weeks was missed for two weeks by the audit by hand. Under §2.4 the interval for Google is at most a third of its shortest notice, now 14 days, so four days at most. The monitor's purpose is the Go/No-Go as much as Phase B: a retirement notice for any fallback or refreshed arm in December changes what enters on 2027-01-04.

1. **Daily, on every session day,** for all eleven identifiers and DeepSeek. It reads each provider's deprecation page and changelog and saves each page with its date and sha256. A daily interval satisfies the one-third rule for every provider on record.
2. **Any notice reaches the hub the same day.** A notice of under 8 days is re-ruled by Research (`lifecycle_and_identity_ruling_2026-11-22.md` §2.4).
3. **Starting it now is monitoring, not a change to anything an arm receives.** It is outside the "one major change per month" rule.
4. **Tonight's sweep by hand is its first entry.** The record states plainly that the 2026-12-01 notice was missed for 14 days by the audit by hand, and that the identity guard, not the audit, caught the change.
