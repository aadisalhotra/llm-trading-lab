# H-RES-93 — The Forced-Exit Filter's Test, RQ5's Pre-Trade Weights, the Flatten's Two Choices, and the News Text Corrected Again

- **Status:** Research's rulings of 2026-12-15 on H-RES-93, made before Phase B data exist. §1 corrects `h_res_90_rulings_2026-12-15.md` §3 by a dated note; that file is not edited. §2 rules on RQ5 as an operationalisation of the registered censoring principle (T2.3). It is not a new analysis. §4 replaces the news text of `h_res_90_rulings_2026-12-15.md` §1 and the RQ1 line of H-RES-91's reply. Zero markers.

## 1. The forced-exit filter: corrections to §3

1. **The premise did not hold.** No venue forced exit has executed since 2026-11-06. All 228 venue sales were model decisions. Grok's dust stop of 2026-11-12 never executed. So RQ2 and RQ3 come out identical under the old and new filters for every book across the record.
   - §3.2's requirement to recompute November and December venue figures is **withdrawn**, because nothing changes.
   - The hold on November's layer is **lifted.** The builder uses the fixed filter once it lands, with an identical result.
2. **§3.3's "recognised by order id" is replaced.** On the venue a stop and an ordinary sale carry order ids of the same form, so the order id cannot separate them. The test is the 11-17 ruling's own, as built: a decision id of the `…-stop-…` form, **and** the reason the executor stamps on every forced result. The demonstrations follow that test.
3. **A model's own sale whose reasoning begins "Forced liquidation:" counts as behavioural.** It is the model's decision, whatever words it uses. Only the executor's stamp makes an exit administrative.
4. **The ledger records both:** the 11-17 ruling's items 1 and 2 were not built until `eec70c5ee`, and the defect had no effect on any figure.

## 2. RQ5's pre-trade weights: taken after any forced exit, as the model saw the book

RQ5 measures the **trade-driven** change in concentration: dHHI_trade, post-trade minus pre-trade gross-weight HHI. T2.3 says administrative interventions never enter a behavioural series as behaviour. If a stop exit in the same cycle sits inside the "pre-trade" state, its change in concentration is counted as the model's trade.

**Rule:** the pre-trade weights are the holdings as the model's prompt presented them at that decision. That is after the cycle's stop sweep and any forced exit, at that cycle's prices. A forced exit therefore enters neither the pre-trade state nor the trade.

This operationalises T2.3 for RQ5's measure. It changes neither the estimand nor the test. It is written into the RQ5 operationalisation in the freeze splice, and RQ5's exploratory pilot figures are computed under it.

## 3. The flatten: the two choices confirmed

1. **(a) One order per position per tick: confirmed.** The account is shared across books, so a second sale of a name whose first order may still be live could sell another book's shares. The rest of a flatten is retried at the next tick, under the halt-pending state of `h_res_90_rulings_2026-12-15.md` §2 item 1.
2. **(b) Unsellable dust is left alone: confirmed, with the threshold defined.**
   - **"Dust"** means a quantity below the venue's minimum sellable quantity for that symbol, as the venue states it. The value used is recorded in the ledger with its source.
   - **A book is flattened** when every position is sold or is dust.
   - **The dust** is listed on the `DRAWDOWN_HALT` row with its quantity and value. It stays in the book's valuation and raises no alarm.

## 4. The news text, final: absent news is shown as a neutral score

**The screening prompt does not carry all fetched news.** It shows each name's top headline and a sentiment score. A name with no news is shown as `+0.00`, which reads as neutral news, not no news. BRK-B and the 19 names past the cutoff are shown that way on nearly every cycle. **Disclosed, not changed,** for the reason the cutoff is not changed.

**The text, for the freeze splice,** replacing `h_res_90_rulings_2026-12-15.md` §1:

> **News coverage.** Per-symbol news is fetched once per cycle, in the fixed order of `config/universe.json`. The fetched set is identical across arms in every cycle: identical input hash on all 648 cycles from 2026-10-05, the first cycle that carries a cycle identifier. In the screening prompt each name is shown with its top headline and a sentiment score; each arm's decision prompt carries the news for the names on that arm's own shortlist. **A name for which no news was fetched is shown with a sentiment score of +0.00, the value a neutral item receives; the prompt does not state that no news was fetched.** Coverage of the fetch is incomplete for two separate reasons.
> (1) The provider's rate limit refuses requests after the 60th. The 19 names after that point receive news only on cycles where the fetch runs slowly enough to pass the limit: LMT, UPS, LIN, APD, SHW, FCX, NEM, AMT, PLD, CCI, EQIX, NEE, DUK, SO, D, GLD, SLV, USO, CPER. In December, 137 of 140 cycles carried news for the same 59 names, one of them with a single-name difference in the set.
> (2) BRK-B has received no news on any tick on record, although it is 38th in the order. The request uses `BRK-B`; the provider lists the symbol as `BRK.B`. This is a defect in the input pipeline.
> Neither is corrected, because correcting either would change the inputs after the frame was frozen and validated. BRK-B's prices and executions are unaffected; the venue path maps the symbol to `BRK.B`. Coverage is a property of the fetched input, identical across arms within every cycle; it is not a property of any arm. Analyses that condition on news are exploratory.

**RQ1's interpretation line, final:**

> **Interpretation limit: shared inputs.** Every arm receives the same market data and the same fetched news in each cycle. The news feed covers 59 of the 79 names on most cycles, and names without fetched news are shown with a neutral sentiment score (see "News coverage"). Cross-model agreement can therefore reflect shared attention to the same inputs, including how news and its absence are presented, rather than shared reasoning. RQ1 estimates agreement under these common inputs; it does not separate input-driven agreement from model-driven agreement. That separation, including any comparison of names with and without news, is exploratory.

## 5. The checks before the splice: noted, and they hold

1. **The input hash is identical across arms on 648 of 648 cycles (4,588 rows) from 2026-10-05.** Rows before that carry no cycle identifier. The pilot's disclosure says identical inputs before 2026-10-05 rest on the code, not on a per-cycle record.
2. **There are no other per-symbol sources.** Daily prices are complete for all 79 names. Intraday prices have one gap in 289 cycles: CPER at 2026-12-04 09:32, recorded in the data-integrity section.
