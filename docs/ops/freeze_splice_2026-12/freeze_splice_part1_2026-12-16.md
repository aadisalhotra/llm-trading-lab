# Freeze Splice — Part 1 (2026-12-16)

- **Status:** Research's freeze splice, Part 1 of 2. It applies to the deposit bases of `deposit_base_and_seed_rulings_2026-12-14.md` §1.1, as they stand on `main` at `61c8c66f89175c8de04a4d5f047fd94491a72547`. It is not committed by Research. Part 2 follows on Thursday 2026-12-17 and is applied on top of Part 1's post-splice files. Zero markers are added by this splice. The VERIFY-marker census is unchanged at 31 / 11 / 11, because every remaining marker is a Part 2 cell.
- **How to apply:** run `python3 -I freeze_splice_part1_edits.py <base_tree> <out_tree>` on a checkout of `61c8c66f8`. The script replaces 14 anchors, each of which must occur exactly once, or it stops. It then appends one amendment-log row to PRE and one append-only amendment note to Tier 2. The output must hash as below. The anchors and the new text are also reproduced verbatim in §2, so the splice can be checked without running anything.

## 1. Receipt

| File | Base sha256 | Post sha256 | Post bytes |
|---|---|---|--:|
| `docs/PRE_REGISTRATION.md` | `7a262acef2427b8027e273053298ebda90eed8d9e65b7144de76241a193c7d84` | `4e4598f96ab5ee587e397385f7ea6abfb91d84f645c60e7b80b0286449d85e92` | 86,778 |
| `docs/METHODOLOGY.md` | `2acf48a093bb03610dd54ec24dccf619174ecc30a34542a7a1e2e27f695bf2f0` | `92759fdc048910e8ae6141595d5ead2fb7abce496f246a6398ea4c56e7fa128f` | 18,841 |
| `docs/prereg/tier2_novel_sections.md` | `94f326cc2bb0748aa2886c08a3e89347b84743a62b893e76197b22ba68d03141` | `90b768522daac2d398d02f2c04843152b2bf168748590ce239224cc239bdc025` | 89,085 |

Checked on the post-splice tree: `scripts/check_incorporated_registrations.py` gives 36 rows, 36 files and 0 problems. The VERIFY-marker census is 31 in PRE, 11 in METHODOLOGY and 11 in the RQ5–RQ6 specification, all of them Part 2 cells.

**Not deposited, and their markers are not deposit markers** (H-RES-84): `docs/RQ5-RQ6-spec-completion.md` has 22 and `docs/RQ6-forced-change-reconciliation-package.md` has 6. They are working packages whose content was spliced into `docs/RQ5-RQ6-specification.md`. PRE names the first only in its 2026-05-22 changelog row, and does not cite the second.

## 2. The edits, verbatim

### P1 — `docs/PRE_REGISTRATION.md`

Anchor (21 characters, once only, sha256 `b0a8bd2c8211fa0667d3804a059c66a329ccc13fde3fb28e427ea9dda7a3663c`):

````text
**Status:** 🔒 LOCKED
````

Replaced by:

````text
**Status:** First committed 2026-05-19; frozen for deposit on 2026-12-20
````

### P2 — `docs/PRE_REGISTRATION.md`

Anchor (108 characters, once only, sha256 `86e5a4a336c8b9e93b0946b9ac15d8e51427a1214de83d26ffaea3963f0b9d99`):

````text
| **Identical-input guarantee** | All models share one `data_inputs_hash` per tick (verified) |

### Phases
````

Replaced by:

````text
| **Identical-input guarantee** | All models share one `data_inputs_hash` per tick (verified) |

**News coverage.** Per-symbol news is fetched once per cycle, in the fixed order of `config/universe.json`. The fetched set is identical across arms in every cycle: identical input hash on all 648 cycles from 2026-10-05, the first cycle that carries a cycle identifier. In the screening prompt each name is shown with its top headline and a sentiment score; each arm's decision prompt carries the news for the names on that arm's own shortlist. **A name for which no news was fetched is shown with a sentiment score of +0.00, the value a neutral item receives; the prompt does not state that no news was fetched.** Coverage of the fetch is incomplete for two separate reasons.
(1) The provider's rate limit refuses requests after the 60th. The 19 names after that point receive news only on cycles where the fetch runs slowly enough to pass the limit: LMT, UPS, LIN, APD, SHW, FCX, NEM, AMT, PLD, CCI, EQIX, NEE, DUK, SO, D, GLD, SLV, USO, CPER. In December, 137 of 140 cycles carried news for the same 59 names, one of them with a single-name difference in the set.
(2) BRK-B has received no news on any tick on record, although it is 38th in the order. The request uses `BRK-B`; the provider lists the symbol as `BRK.B`. This is a defect in the input pipeline.
Neither is corrected, because correcting either would change the inputs after the frame was frozen and validated. BRK-B's prices and executions are unaffected; the venue path maps the symbol to `BRK.B`. Coverage is a property of the fetched input, identical across arms within every cycle; it is not a property of any arm. Analyses that condition on news are exploratory. A change in the cutoff, in the fetch order or `config/universe.json`, or in the provider's limit, or a name before the cutoff other than BRK-B receiving no news for a whole session, is an input-regime event, recorded in the integrity ledger; each cycle's row records the names that received news.

### Portfolio and risk rules

These rules bind every book, and the frozen v4 prompt states them to every model.

- **Positions and trades.** At most 50 positions; at most 20% of the book's value in one name; at most 50 trades per book per day. No options.
- **Position stops.** A long position is closed at a 15% loss. During Phase A's shorting regime (2026-07-01 to the v4 boundary of 2026-10-23), a short position was closed at a 10% loss. The stop sweep runs on every cycle before the model is called.
- **Account.** Phase B books are long-only in a cash account: no margin and no shorting.
- **Drawdown halt.** A book halts when its total value, cash included, is at or below 70% of its running peak. The peak is taken over every valuation the check uses and starts at the epoch's inception value. The check runs on every cycle, after the stop sweep and before the model is called, whatever the outcome of that cycle's call, and again at the end-of-day pass. A trigger flattens the book administratively and censors its decision series from that cycle (Tier 2, T2.3). A trigger at the end-of-day pass is recorded at the close, and the book is flattened at the next tick's first cycle, before the call; an overnight recovery does not undo a trigger. The flatten places at most one order per position per tick; until it completes, the book is not called, abstains at the cross-book barrier, keeps its stop sweep, and the flatten is retried each tick. A flatten due while the book is held by a reconciliation stop is never placed by a person; it executes at the first tick after reconciliation, before the call. A quantity below the venue's minimum sellable quantity is left in the book and listed. The cycle in which the flatten executes writes a row of the registered administrative class `DRAWDOWN_HALT`: the trigger's valuation, peak and source, the flatten's orders by order id, and any quantity left. It is not a decision.

### Phases
````

### P3 — `docs/PRE_REGISTRATION.md`

Anchor (61 characters, once only, sha256 `d5555bf80153a005fe5ea4596064e213e58c6918abacaedbd7eb76990e1369be`):

````text
| **A — Paper** | 2026-04-09 → 2026-12-31 | $100K simulated |
````

Replaced by:

````text
| **A — Paper** | 2026-04-09 → 2026-12-31 | $100K simulated per book to 2026-11-05; $2,000 per book from 2026-11-06 on the venue-validation books and in the December validation month; DeepSeek v4-pro $100K throughout |
````

### P4 — `docs/PRE_REGISTRATION.md`

Anchor (167 characters, once only, sha256 `1375e0f164978d81adfc800ae89ed688bf0653cff0a89fc4763983ff46daa048`):

````text
- **Data window required.** ≥ 200 pairwise (pair, tick) observations with ≥ 3 shared tickers, on live data. Stratified estimates require ≥ 50 observations per regime.
````

Replaced by:

````text
- **Data window required.** ≥ 200 pairwise (pair, tick) observations with ≥ 3 shared tickers, on live data. Stratified estimates require ≥ 50 observations per regime.
- **Interpretation limit: shared inputs.** Every arm receives the same market data and the same fetched news in each cycle. The news feed covers 59 of the 79 names on most cycles, and names without fetched news are shown with a neutral sentiment score (see "News coverage"). Cross-model agreement can therefore reflect shared attention to the same inputs, including how news and its absence are presented, rather than shared reasoning. RQ1 estimates agreement under these common inputs; it does not separate input-driven agreement from model-driven agreement. That separation, including any comparison of names with and without news, is exploratory.
````

### P5 — `docs/PRE_REGISTRATION.md`

Anchor (47 characters, once only, sha256 `1a0e960512f309b8c09d1321a059ee84936ce2719bb39d56c827fb9daf72f587`):

````text
(mark-to-market drift, before period-t trades).
````

Replaced by:

````text
(mark-to-market drift, before period-t trades). Where a stop or other forced exit executed in period t before the model's call, w_pre is taken after it: the holdings as the model's prompt presented them, at period-t prices, so that a forced exit enters neither w_pre nor the trade (Tier 2, T2.3).
````

### P6 — `docs/PRE_REGISTRATION.md`

Anchor (547 characters, once only, sha256 `d3029de441223114c002cbe0a027dc092b2aea3007260e3b9e1f855c840559a4`):

````text
For the pilot cohort it was verified on 2026-11-14 (O-2): four models (GPT-5.4, Gemini 3.1 Pro, Claude Sonnet 4.6, Claude Opus 4.6) honour temperature, with determinism not guaranteed even at temperature 0 (each Claude model's two temperature-0 answers differed in one of two runs), and two (Grok 4.20 Reasoning, DeepSeek v4-pro) silently ignore it. For the confirmatory cohort it is established by the December 2026 verification and has a third class, rejected: Anthropic documents an error for a non-default sampling parameter on its 5.5 models.
````

Replaced by:

````text
No temperature or other sampling parameter is sent to any arm in production, in either phase. For the pilot cohort, a probe on 2026-11-14 (O-2), under Anthropic API version 2023-06-01 and the clients then installed, found that four models (GPT-5.4, Gemini 3.1 Pro, Claude Sonnet 4.6, Claude Opus 4.6) honour temperature, with determinism not guaranteed even at temperature 0 (each Claude model's two temperature-0 answers differed in one of two runs), and that two (Grok 4.20 Reasoning, DeepSeek v4-pro) silently ignore it. The pilot's Claude arms were called on API version 2026-10-21 from the 12:00 ET tick of 2026-10-21 (§3.9); Anthropic's migration guide for that version removes `temperature`, `top_p` and `top_k`, and a probe on the production lock on 2026-12-13 returned an error for every value sent, as documented. For the confirmatory cohort, probes on the production lock on 2026-12-13 (`docs/ops/temperature_probe_2026-12-13/`) found: Claude Sonnet 5.5 and Claude Opus 5.5 reject `temperature` and `top_p` at any value, including 1 (HTTP 400, "Extra inputs are not permitted", API version 2026-10-21); GPT-6 Astra accepts temperature only at the default of 1; Grok 4.7 and Gemini 4 Argon accept values in a validated range from 0 to 2, and whether they honour them is not established, because the probe's input gave a single answer at the default.
````

### P7 — `docs/PRE_REGISTRATION.md`

Anchor (81 characters, once only, sha256 `bcd826c57dbe166f2526bcd77c6b92819fd94a6e8929a51542d18c7d8d814024`):

````text
the number of trials — here, the **6 models + SPY = 7** strategies selected from.
````

Replaced by:

````text
the number of trials. The number of trials is the number of model books whose Sharpe is reported in the confirmatory window, plus SPY: the confirmatory books as recorded in the final cohort before the first confirmatory tick, plus the exploratory book. With five confirmatory books that is **5 + 1 + 1 = 7**; if the cohort is reduced to four under `docs/registrations/cohort_refresh_ruling.md` §3, it is 6. A fallback that replaces its target is not an additional trial.
````

### P8 — `docs/PRE_REGISTRATION.md`

Anchor (123 characters, once only, sha256 `d69839ef6756eb1e7437e68f85ecc2c7f1271ad9c110326132bcc5e785ddbd66`):

````text
DeepSeek v4-pro, the exploratory arm, does not (`docs/registrations/rq6_harness_and_call_input_retention_ruling.md` §3). |
````

Replaced by:

````text
DeepSeek v4-pro, the exploratory arm, does not (`docs/registrations/rq6_harness_and_call_input_retention_ruling.md` §3). |
| **Reasoning** (all RQs) | Every confirmatory arm runs with reasoning on at its provider's default level (Per-Model API Configuration). No confirmatory analysis conditions on whether, or how much, a given call reasoned; reasoning counts are reported descriptively. |
````

### P9 — `docs/PRE_REGISTRATION.md`

Anchor (42 characters, once only, sha256 `cd95e710d7e7bfa0d14cfbdb683671549c0d6d3522cbbba6dfa6fe2b0758ac6d`):

````text
**Gemini snapshot-identifier limitation.**
````

Replaced by:

````text
**Client libraries and API versions (Phase A).** Client libraries were installed unpinned on every run until the dependency lock of 2026-10-24; the ledger lists the major versions the unpinned installs crossed. The pilot's Claude arms (`claude-sonnet-4-6`, `claude-opus-4-6`) were called on Anthropic API version 2023-06-01 through the 11:30 ET tick of 2026-10-21, and on API version 2026-10-21 from the 12:00 ET tick of that day, when the unpinned install first resolved `anthropic` 2.0.0 (released 15:51:52Z). Requests sent no sampling parameters, documents or citations, so Anthropic's migration guide documents no change for them. The boundary is recorded because the configuration changed, not because an effect is known. It was crossed once: the install step was unchanged from 2026-08-18 to the lock, and no step cached an installed environment.

**Client retries and timeouts (Phase A).** Until 2026-09-17 the client timeout in force was: Anthropic and OpenAI SDK defaults, 600 s per attempt with two automatic retries; Gemini, the SDK default of 600 s with retries inside it to 2026-08-02, and from 2026-08-02 no client timeout, so that only Google's server deadline applied; xAI and DeepSeek, 120 s. From 2026-09-17 every arm used 300 s, cut where needed to the time left in the tick. The Anthropic and OpenAI clients kept their two automatic retries until 2026-11-29, so a call to those arms could run to about three times its per-attempt timeout; from 2026-12-01 no arm's client retries (`max_retries=0`, `retry_options=None`). Every pilot row classified as a timeout was tested against the timeout in force for its arm and period: a client-side timeout stands if it ran at least 90% of that timeout. No timeout was found to be a connection failure. Two rows are unresolved, because their recorded latency spans two attempts (Gemini, 2026-05-20 and 2026-07-07). Ten further failures are connections closed during the exchange (Gemini 4, Grok 1, DeepSeek 4; provider or network not separable) or a provider-edge failure (DeepSeek, 2026-09-09); they were never classified as timeouts.

**The drawdown halt before its fix.** Before the fix recorded in the ledger, the registered 30% drawdown halt did not operate on cycles in which the model's call failed, nor at the end-of-day pass; it operated only on cycles with a successful call. The code also measured it from the epoch's inception value, not from the running peak the prompts state. Position stops were unaffected, because their sweep runs before the call. No book in any phase was ever at or below its halt line on any row, under either definition: the deepest loss from inception was 5.3% and the deepest fall from a peak 8.9%.

**Forced exits on the venue.** The filter that keeps forced exits out of behavioural metrics was ruled on 2026-11-17 and built in December. No venue forced exit executed in Phase A, so no behavioural figure differs under the old and new filters.

**Launch window, 2026-04-09 to 2026-04-22.** Three defects are ledgered: a key move on 2026-04-09 (commit `6fb70567e` moved the 12:53 ET tick's rows, all made by `claude-opus-4-6`, and its state file from the `claude` key to the `claude_opus` key; not an identity splice); a routing defect from 2026-04-09 to its fix's first governed tick on 2026-04-22, under which Claude Opus's runs wrote their state to Claude Sonnet's state file, while every decision row stayed with its own model; and eight local commits that wrote book state outside the production workflow. The conservation audit of the pilot books is seeded at the last tick of 2026-04-22 and names 2026-04-09 to 2026-04-22 as unaudited; from the seed it replays to zero share and cash difference for all six books at every month-end through 2026-11-05. It drops 863 position remainders below 0.01 share, $13.78 net and $14.77 gross, of which 465 are exactly 0.0001 share, the footprint of a full-exit rounding defect fixed on 2026-11-10.

**Identical inputs before 2026-10-05.** Rows before 2026-10-05 carry no cycle identifier, so for them the identity of every arm's inputs within a tick rests on the code, not on a per-cycle record.

**News coverage by month (Phase A).** Ticks; ticks cut off after 60 names; ticks that got past the cutoff; other patterns, from the period before the fetch order and universe settled: April 207 / 158 / 7 / 42; May 258 / 187 / 51 / 20; June 270 / 173 / 81 / 16; July 283 / 281 / 1 / 1; August 257 / 248 / 5 / 4; September 272 / 267 / 5 / 0; October 286 / 282 / 2 / 2; November 250 / 243 / 7 / 0; December 140 / 136 / 4 / 0 (counted from 2026-04-10 21:23Z, the first tick after the universe grew to 75 names; December through 2026-12-15).

**Gemini snapshot-identifier limitation.**
````

### P10 — `docs/PRE_REGISTRATION.md`

Anchor (187 characters, once only, sha256 `d4aa849d7c3af1056cb5c894522cca4666db2b638bb09bce2a018402654ae9d4`):

````text
The confirmatory arm's identifier, `gemini-4-argon`, is treated as carrying the same limitation unless the December 2026 verification shows that Google's API returns a dated build for it.
````

Replaced by:

````text
For `gemini-4-argon` the record now shows one case the response field does reveal: when Google routed requests for `gemini-4-argon` to `gemini-4-carbon` from 2026-12-15, every response named `gemini-4-carbon`, and the pipeline's identity check recorded each as an identity mismatch (§3.10). A silent repoint that kept the requested name would still not be detectable.
````

### P11 — `docs/PRE_REGISTRATION.md`

Anchor (75 characters, once only, sha256 `eb98ad0a8c94d029c4b82e14fdaf7d3bf38571c12495a2d9bf17f6231a36372f`):

````text
and it carries the undated supersession risk this section first registered.
````

Replaced by:

````text
and it carries the undated supersession risk this section first registered.

**Identity event, `gemini-4-argon`.** Google deprecated `gemini-4-argon` on 2026-12-01 and announced that from 2026-12-15 requests to it would route to Gemini 4 Carbon (`gemini-4-carbon`); its pages later added that new projects cannot call `gemini-4-argon`, and removed its pricing. From the 14:00 ET slot of 2026-12-15 every response to the arm named `gemini-4-carbon`, and each was recorded as an identity mismatch, abstained and not executed. Before that slot the arm had validated sessions from 2026-12-07. `gemini-4-carbon` is outside the registered refresh rule: it was announced after the resolution date of 2026-10-26 and is past the limit for new arms. Under `docs/registrations/cohort_refresh_ruling.md` §3 the gate outcomes decide whether the Google arm enters Phase B on its registered fallback, `gemini-3.1-pro-preview`, or is excluded; the outcome is recorded in the ledger and the amendment log before the first confirmatory tick. The notice was missed for 14 days by the audit by hand; the identity check, not the audit, caught the change.

**OpenAI later releases.** OpenAI released GPT-6.2 Astra (2026-11) and GPT-6.3 Astra (2026-12-11, `gpt-6.3-astra`) after the resolution date of 2026-10-26. The arm stays `gpt-6-astra` under the registered rule; later releases never migrate an arm. The identifier returned on 2026-12-14 was `gpt-6-astra`. No retirement date was published as of 2026-12-14; OpenAI's past notice periods have run from about 20 days to six months, and a retirement inside the window truncates the arm.
````

### P12 — `docs/PRE_REGISTRATION.md`

Anchor (264 characters, once only, sha256 `8cb63ffeef3cecb14cf7f3eac227db53c0d233ccd80dfcae43681728d16a4f36`):

````text
An **automated weekly monitor** — fetch, snapshot, diff, a ledger-ready entry on change, and a timestamped heartbeat on every run including empty ones — is registered as a December 2026 upgrade; until it lands, the by-hand cadence above is the mechanism of record.
````

Replaced by:

````text
An **automated monitor** — fetch, snapshot, diff, a ledger-ready entry on change, and a timestamped heartbeat on every run including empty ones — runs on every session day from 2026-12-16, for every confirmatory, fallback and exploratory identifier, and is the mechanism of record from that date. It saves each provider's deprecation page and changelog with its date and sha256; any notice reaches the project the same day, and a notice of under 8 days is ruled on by Research. For undated identifiers that point to a provider's latest version (`grok-4.7`, `deepseek-v4-pro`), a provider update under the same name is visible only if it changes the returned name or, for Grok, the fingerprint, which rotates; the monitor does not close that gap.
````

### P13 — `docs/PRE_REGISTRATION.md`

Anchor (113 characters, once only, sha256 `caa9b14881779f8600fe43c8e65a502493b07a41964504c8365d77c3ce90aecb`):

````text
*This is a personal research experiment. Not financial advice. Pre-registered on 2026-05-19; methodology locked.*
````

Replaced by:

````text
*This is a personal research experiment. Not financial advice. Pre-registered on 2026-05-19; frozen for deposit on 2026-12-20.*
````

### M1 — `docs/METHODOLOGY.md`

Anchor (54 characters, once only, sha256 `92198ac9146b0e7da559aa6f31e47687a2fd8e1d99b95e1e161158de5a480e54`):

````text
is corrected here.
3. **Reasoning style differences.**
````

Replaced by:

````text
is corrected here. **News coverage** is incomplete and is presented to the models in a way they cannot distinguish from neutral news; the pre-registration states it in full (`docs/PRE_REGISTRATION.md` §1, "News coverage"). In brief: the fetched news is identical across arms in every cycle; the provider's rate limit refuses requests after the 60th, so 19 names (LMT, UPS, LIN, APD, SHW, FCX, NEM, AMT, PLD, CCI, EQIX, NEE, DUK, SO, D, GLD, SLV, USO, CPER) receive news only when a slow fetch passes the limit; BRK-B receives none, because the request uses `BRK-B` where the provider lists `BRK.B`, a defect in the input pipeline; a name with no fetched news is shown with a sentiment score of +0.00; neither cause is corrected, because correcting either would change the inputs after the frame was frozen and validated.
3. **Reasoning style differences.**
````

### P14 — `docs/PRE_REGISTRATION.md`, amendment log

Inserted as a new row immediately after the row that begins `| 2026-11-21 | The Per-Model API Configuration table gains the confirmatory cohort`:

````text
| 2026-12-16 | Freeze splice, Part 1: status reads "frozen for deposit"; §1 gains the news-coverage disclosure and the portfolio and risk rules, including the drawdown halt from the running peak on every cycle and its administrative class `DRAWDOWN_HALT`; Phase A's capital is stated by epoch; RQ1 gains its shared-inputs interpretation limit; RQ5's pre-trade weights follow T2.3; RQ6's temperature facts are restated from the probes of 2026-12-13; §3.3 states the number of trials as a rule; §3.7 states that no confirmatory analysis conditions on reasoning; §3.9 gains the client, retry, timeout, halt, forced-exit, launch-window, input-identity and news-by-month disclosures; §3.10 gains the `gemini-4-argon` identity event and OpenAI's later releases; the lifecycle monitor is automated and daily from 2026-12-16. | Pre-deposit: facts established in December 2026 and rules made explicit before any confirmatory data exist. No estimand, test, threshold or family membership changes. |
````

### T1 — `docs/prereg/tier2_novel_sections.md`, appended at the end

````text
## Amendment 2026-12-16 — freeze splice, Part 1

The registered text above is **not edited**. This note adds to it, pre-deposit.

| # | Where | Addition |
|---|---|---|
| 1 | T2.3, instance (1) | The drawdown-halt flatten writes a row of the registered administrative class `DRAWDOWN_HALT`, in the cycle the flatten executes: the trigger's valuation, peak and source (an intraday cycle or the end-of-day pass), the flatten's orders by order id, and any quantity below the venue's minimum left in the book. It is not a decision. The book's decision series is censored from the trigger's cycle, and a book whose flatten is pending is not called. The halt's rule is stated in `docs/PRE_REGISTRATION.md` §1, "Portfolio and risk rules". |
| 2 | T2.3 | A forced exit is identified by the executor's stamp: a decision id of the `…-stop-…` form and the stamped reason. A model's own sale counts as behavioural whatever its reasoning text says. |
| 3 | RQ5, under T2.3 | RQ5's pre-trade weights are the holdings as the model's prompt presented them, after any stop or forced exit in that period, at that period's prices; a forced exit enters neither the pre-trade weights nor the trade. |
| 4 | RQ1 | Interpretation limit, shared inputs: every arm receives the same market data and the same fetched news in each cycle; the news feed covers 59 of the 79 names on most cycles, and names without fetched news are shown with a neutral sentiment score (`docs/PRE_REGISTRATION.md` §1, "News coverage"). Cross-model agreement can therefore reflect shared attention to the same inputs, including how news and its absence are presented, rather than shared reasoning. RQ1 does not separate the two; that separation is exploratory. The estimand, its test and its place in the family are unchanged. |
````

## 3. Part 2 — what it covers, and what it needs

Part 2 is applied on top of Part 1's post files. It goes to the hub on Thursday 2026-12-17 as soon as its inputs arrive.

| Part 2 item | Where | Needs, from Operations |
|---|---|---|
| The RQ6 configuration tables, rebuilt (`h_res_35_rulings_2026-12-04.md` §2), with the client and API-version column added, and their 22 + 11 + 11 December-verification cells filled. Also the fallback table retitled as the configuration a fallback runs in Phase B, and the Phase A as-run table added to §3.9. The final cells for temperature, levels and Astra come from `probe_outcome_rulings_2026-12-13.md` and `h_res_40_argon_and_comparison_ruling_2026-12-05.md` §3. | PRE RQ6 entry and §3.9; METHODOLOGY; RQ5–RQ6 specification | The configuration verification record, items 1 to 4, for all eleven rows, through the close of 2026-12-17: one file at a named commit, by 16:45 ET. It must include reasoning counts per arm, and the client and API version per arm on the lock. |
| The 20 deposit-day-audit cells of the §3.10 exposure tables | PRE §3.10 | The lifecycle monitor's entries to date: each identifier's status, any retirement floor, and the source page saved, with its path and sha256. |
| The volatility annualisation in §3.1 (B120) | PRE §3.1 | `src/analytics/regime_classifier.py`'s method, by Thursday noon. |
| Two pilot disclosures whose facts Research does not hold in final form: the trading-day calendar's silent fallback (H-RES-20), and the break in Gemini's `thoughts_tokens` series between `None` and 0 (H-RES-20) | PRE §3.9 | One paragraph of facts for each: dates, the rows affected, and what was recorded. |
| The incorporated registrations Research's December rulings add: the identity-monitoring table (v4); the five-arm configuration verification record; the 5.5 pin-class ruling; the rulings that amend the timeout registration (connection failure counted as timeout; the calendar fallback), `cohort_refresh_ruling.md` §5 to §7, `market_data_window_ruling.md` §5 and §6, and `gemini_successor_disclosure_ruling.md` §4.1; and the ruling that supersedes part of `output_budget_equalization_ruling.md` §4 | PRE §3.11 and the registration files; the checker rerun | The paths and sha256 of each ruling as landed under `docs/ops/research_rulings/` or `docs/registrations/`, so that §3.11 can cite them at their landed hashes. |
| Event classes; tick position defined as the slot identifier; the expected truncation of the Claude 5.5 arms in 2027-Q4; RQ6's second run, 2027-09-04 to 2027-09-21 | PRE RQ6 and §3.10, from the cited rulings | None beyond the rulings themselves. |
| A second amendment-log row and a second Tier 2 note, for Part 2 | PRE §5; Tier 2 | — |

**Two Part 1 statements the rule-to-code trace should confirm, not assume:** the limit of 50 trades applies per book per day, as the frozen v4 prompt states it to each model ("Maximum 50 trades per day"); and the stop sweep runs on every cycle before the call, for every book.
