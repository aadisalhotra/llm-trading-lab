# The Dashboard Lane: Scope Confirmed, with Additions

- **Status:** Research's ruling of 2026-12-09 on H-RES-49. It is issued before the lane is built. It confirms the hub's six items, corrects two and adds four. The lane is governed by `h_res_24_rulings_2026-11-30.md` §4.4 and §4.5, and by `h_res_45_rulings_2026-12-07.md` §3. Zero markers.

## 1. The hub's items

1. **Leaderboard: confirmed, with one label changed.** The heading "confirmatory arms (validation)" invites a reader to take December's returns as confirmatory results. They are not: confirmatory analysis uses live-phase data only. The heading reads **"Confirmatory arms — validation month, broker paper (not confirmatory data)"**. The fallbacks may be ordered among themselves, since they share an epoch and a book size, but never beside the refreshed arms. Each table's SPY row covers that table's window only (§4.4 item 2). The stale cohort labels (`core`, `expansion`) are replaced in the `models` block too, not only on leaderboard rows.
2. **Closed epochs: confirmed.** Each one also shows SPY over the same window, anchored the same way as item 4, so a closed return is never read without its benchmark.
3. **Pooled readers: confirmed, and split by table as well as by epoch.** Within the current epoch the three groups still differ: confirmatory arms on the venue, fallbacks on internal paper, and DeepSeek exploratory on a $100,000 book.
   - **`consensus_picks` and `agreement_returns`** are computed per group. The default view is the five refreshed arms.
   - **Never mixed.** A fallback or DeepSeek is never counted in the confirmatory arms' consensus. Cross-model agreement among the confirmatory arms is close to RQ1's subject, so the public panel must count exactly the registered set.
   - **`confidence_calibration`** carries a one-line note that it is descriptive and is not the registered RQ3 estimator.
4. **SPY anchors: confirmed, with two points made precise.**
   - **The anchor** is the `benchmark_value` of the epoch's first admitted intraday tick, read by code from the committed record. The ledger pin records that value. Nobody chooses it. That makes 722.695 for 2026-12-07. For 2027-01-04 it is written by the same code on the evening of its first session.
   - **Alpha** is computed from the first end-of-day point of an anchored epoch. "A full anchored window" is replaced by that rule. Until the anchor exists, alpha stays `None`.
5. **DeepSeek's inception point: confirmed.**
6. **Checks: confirmed, with the diff's expectation made exact.** Item 4 changes SPY values and may change alpha from `None`, and item 5 adds a curve point, both by design.
   - **May change:** the fields of items 1 to 5, the SPY curves and rows, alpha, and DeepSeek's added inception point.
   - **Must stay byte-identical:** every book-level figure. That is `total_value`, `cash`, `cumulative_return`, `gross_pnl_usd`, holdings, trades, and every other equity and intraday point.
   - **Rule.** Any other changed field stops the lane.

## 2. Additions

1. **The 2027-01-04 transition needs no further lane.** Epochs are read from configuration and the committed record, not written into the build per date. A test constructs a synthetic epoch starting 2027-01-04 and checks two things.
   - **The validation epoch** (2026-12-07 to 2026-12-31 marks) appears as closed.
   - **The live epoch** gets its own table, SPY row and anchor rule.

   The live launch then changes data, not code.
2. **The benchmark's basis is labelled.** Phase A's SPY is price-only. Phase B's registered benchmark is SPY total return with pay-date reinvestment.
   - **Labels.** Every SPY row and line states its basis. The December validation epoch spans SPY's December ex-dividend date, so its row reads "SPY, price only".
   - **The 2027-01-04 epoch's SPY.** It is total return with pay-date reinvestment, as registered. If that is not built in this lane, it is labelled "price only; the registered benchmark is total return" until it is. It must be built before SPY's first ex-dividend date inside Phase B, so that the public line and the paper's benchmark never differ in substance.
3. **The 12-07 rows that predate the anchor.** If any panel shows a stored alpha or SPY figure computed under the old close anchor, it is recomputed by this lane, not kept. The committed historical layers are not edited.
4. **The pause is unchanged.** The build lands in the repository, and its JSON is public there, so this lane improves the public file at once. Pages stays paused until the dry-run review (§4.5).

## 3. Then

Operations builds on Thursday or Friday evening. Research reruns the four checks of 2026-12-06 and this ruling's §1 item 6 rule on the first build after the merge, and reports that night.
