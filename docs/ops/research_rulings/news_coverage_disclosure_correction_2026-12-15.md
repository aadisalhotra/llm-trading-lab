# News Coverage of the Inputs — Correction to §5, and the Disclosure Text

- **Status:** Research's dated correction of 2026-12-15 to `h_res_88_rulings_2026-12-15.md` §5, which is not edited. It follows Operations' corrected facts in H-RES-89. The text in §2 enters the freeze splice. Zero markers.

## 1. What changes

1. **Two causes, stated separately.**
   - **The rate limit costs 19 names:** the 61st request onward is refused.
   - **BRK-B is a separate cause.** It sits 38th in the order, before the cutoff, and has had no news on any of the 2,223 ticks on record.

   §5 item 1's single list of 20 is withdrawn.
2. **The cutoff is not reached on every cycle.** A slow fetch sometimes gets past it, so the covered set varies from cycle to cycle. §5 item 3's monitoring rule would then fire on timing noise. It is replaced by §3.
3. **BRK-B's spelling, if Operations confirms it, is disclosed as it is and not corrected before or during Phase B.** The reason is §5's reason: correcting it changes what the models receive, after the frame was frozen and validated. It is a defect in the input pipeline, and the disclosure calls it that, not a property of the provider.

## 2. The disclosure, for the freeze splice

In the data-inputs section of `docs/PRE_REGISTRATION.md`, mirrored in `docs/METHODOLOGY.md`:

> **News coverage.** Per-symbol news is fetched once per cycle, in the fixed order of `config/universe.json`, and the same news enters every arm's input in that cycle. Coverage is incomplete for two separate reasons.
> (1) The provider's rate limit refuses requests after the 60th. The 19 names after that point receive news only on cycles where the fetch runs slowly enough to pass the limit: LMT, UPS, LIN, APD, SHW, FCX, NEM, AMT, PLD, CCI, EQIX, NEE, DUK, SO, D, GLD, SLV, USO, CPER. On 1,959 of the 2,223 ticks from 2026-04-10 21:23Z to the freeze, the same 59 names had news.
> (2) BRK-B has received no news on any tick on record, although it precedes the cutoff. The cause is the symbol's spelling in the news request. This is a defect in the input pipeline. It is not corrected, because correcting it would change the inputs after the frame was frozen and validated. BRK-B's prices and executions are unaffected.
> Coverage is a property of the input, identical across arms within every cycle. It is not a property of any arm. Analyses that condition on news are exploratory.

The second paragraph's "The cause is the symbol's spelling" stands only if Operations' read-only test confirms it. If it does not, that sentence reads: "The cause has not been established."

The pilot's disclosures carry the monthly coverage table, beginning 2026-04-10 21:23Z, the first tick after the universe grew to 75 names.

## 3. Monitoring: changes of regime, not timing noise

Each cycle's row records the set of names that received news, so any analysis can condition on what was actually seen. The daily report carries, per session, how many cycles reached each coverage level.

**An input-regime event**, reported to the hub the same day, is any of these:
1. The cutoff moves, so the number of names refused when the limit binds changes.
2. A name before the cutoff, other than BRK-B, receives no news for a whole session.
3. The fetch order or `config/universe.json` changes.
4. The provider's limit or plan changes.

Variation from cycle to cycle in whether a slow fetch passes the limit is not an event. It is recorded in the rows.

## 4. Two checks Operations completes before the splice lands

1. **Once per cycle, identical across arms.** The confirmation cites each cycle's `data_inputs_hash` being identical across every arm (`cohort_refresh_ruling.md` §4 item 4). If any cycle's news differed between arms, that is an asymmetry and comes to Research.
2. **Every per-symbol input source, not only news.** The same spelling mismatch may affect any provider that receives symbols one at a time: news, sentiment, fundamentals or anything else in the frame. Operations sweeps every per-symbol source for names that are never or rarely populated, and reports them, so that the disclosure is complete in one pass.
