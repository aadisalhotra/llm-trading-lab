"""Freeze splice, Part 1 (2026-12-16). Each edit replaces one exact, once-only anchor in a base file.

Run: python3 -I part1_edits.py <base_dir> <out_dir>
"""
import hashlib, json, sys
from pathlib import Path

PRE = "docs/PRE_REGISTRATION.md"
METH = "docs/METHODOLOGY.md"
T2 = "docs/prereg/tier2_novel_sections.md"

E = []  # (id, file, old, new)

# ---------- PRE ----------
E.append(("P1", PRE,
"**Status:** 🔒 LOCKED\n",
"**Status:** First committed 2026-05-19; frozen for deposit on 2026-12-20\n"))

E.append(("P2", PRE,
"| **Identical-input guarantee** | All models share one `data_inputs_hash` per tick (verified) |\n\n### Phases\n",
"| **Identical-input guarantee** | All models share one `data_inputs_hash` per tick (verified) |\n\n"
"**News coverage.** Per-symbol news is fetched once per cycle, in the fixed order of `config/universe.json`. The fetched set is identical across arms in every cycle: identical input hash on all 648 cycles from 2026-10-05, the first cycle that carries a cycle identifier. In the screening prompt each name is shown with its top headline and a sentiment score; each arm's decision prompt carries the news for the names on that arm's own shortlist. **A name for which no news was fetched is shown with a sentiment score of +0.00, the value a neutral item receives; the prompt does not state that no news was fetched.** Coverage of the fetch is incomplete for two separate reasons.\n"
"(1) The provider's rate limit refuses requests after the 60th. The 19 names after that point receive news only on cycles where the fetch runs slowly enough to pass the limit: LMT, UPS, LIN, APD, SHW, FCX, NEM, AMT, PLD, CCI, EQIX, NEE, DUK, SO, D, GLD, SLV, USO, CPER. In December, 137 of 140 cycles carried news for the same 59 names, one of them with a single-name difference in the set.\n"
"(2) BRK-B has received no news on any tick on record, although it is 38th in the order. The request uses `BRK-B`; the provider lists the symbol as `BRK.B`. This is a defect in the input pipeline.\n"
"Neither is corrected, because correcting either would change the inputs after the frame was frozen and validated. BRK-B's prices and executions are unaffected; the venue path maps the symbol to `BRK.B`. Coverage is a property of the fetched input, identical across arms within every cycle; it is not a property of any arm. Analyses that condition on news are exploratory. A change in the cutoff, in the fetch order or `config/universe.json`, or in the provider's limit, or a name before the cutoff other than BRK-B receiving no news for a whole session, is an input-regime event, recorded in the integrity ledger; each cycle's row records the names that received news.\n\n"
"### Portfolio and risk rules\n\n"
"These rules bind every book, and the frozen v4 prompt states them to every model.\n\n"
"- **Positions and trades.** At most 50 positions; at most 20% of the book's value in one name; at most 50 trades per book per day. No options.\n"
"- **Position stops.** A long position is closed at a 15% loss. During Phase A's shorting regime (2026-07-01 to the v4 boundary of 2026-10-23), a short position was closed at a 10% loss. The stop sweep runs on every cycle before the model is called.\n"
"- **Account.** Phase B books are long-only in a cash account: no margin and no shorting.\n"
"- **Drawdown halt.** A book halts when its total value, cash included, is at or below 70% of its running peak. The peak is taken over every valuation the check uses and starts at the epoch's inception value. The check runs on every cycle, after the stop sweep and before the model is called, whatever the outcome of that cycle's call, and again at the end-of-day pass. A trigger flattens the book administratively and censors its decision series from that cycle (Tier 2, T2.3). A trigger at the end-of-day pass is recorded at the close, and the book is flattened at the next tick's first cycle, before the call; an overnight recovery does not undo a trigger. The flatten places at most one order per position per tick; until it completes, the book is not called, abstains at the cross-book barrier, keeps its stop sweep, and the flatten is retried each tick. A flatten due while the book is held by a reconciliation stop is never placed by a person; it executes at the first tick after reconciliation, before the call. A quantity below the venue's minimum sellable quantity is left in the book and listed. The cycle in which the flatten executes writes a row of the registered administrative class `DRAWDOWN_HALT`: the trigger's valuation, peak and source, the flatten's orders by order id, and any quantity left. It is not a decision.\n\n"
"### Phases\n"))

E.append(("P3", PRE,
"| **A — Paper** | 2026-04-09 → 2026-12-31 | $100K simulated |",
"| **A — Paper** | 2026-04-09 → 2026-12-31 | $100K simulated per book to 2026-11-05; $2,000 per book from 2026-11-06 on the venue-validation books and in the December validation month; DeepSeek v4-pro $100K throughout |"))

E.append(("P4", PRE,
"- **Data window required.** ≥ 200 pairwise (pair, tick) observations with ≥ 3 shared tickers, on live data. Stratified estimates require ≥ 50 observations per regime.\n",
"- **Data window required.** ≥ 200 pairwise (pair, tick) observations with ≥ 3 shared tickers, on live data. Stratified estimates require ≥ 50 observations per regime.\n"
"- **Interpretation limit: shared inputs.** Every arm receives the same market data and the same fetched news in each cycle. The news feed covers 59 of the 79 names on most cycles, and names without fetched news are shown with a neutral sentiment score (see \"News coverage\"). Cross-model agreement can therefore reflect shared attention to the same inputs, including how news and its absence are presented, rather than shared reasoning. RQ1 estimates agreement under these common inputs; it does not separate input-driven agreement from model-driven agreement. That separation, including any comparison of names with and without news, is exploratory.\n"))

E.append(("P5", PRE,
"(mark-to-market drift, before period-t trades).",
"(mark-to-market drift, before period-t trades). Where a stop or other forced exit executed in period t before the model's call, w_pre is taken after it: the holdings as the model's prompt presented them, at period-t prices, so that a forced exit enters neither w_pre nor the trade (Tier 2, T2.3)."))

E.append(("P6", PRE,
"For the pilot cohort it was verified on 2026-11-14 (O-2): four models (GPT-5.4, Gemini 3.1 Pro, Claude Sonnet 4.6, Claude Opus 4.6) honour temperature, with determinism not guaranteed even at temperature 0 (each Claude model's two temperature-0 answers differed in one of two runs), and two (Grok 4.20 Reasoning, DeepSeek v4-pro) silently ignore it. For the confirmatory cohort it is established by the December 2026 verification and has a third class, rejected: Anthropic documents an error for a non-default sampling parameter on its 5.5 models.",
"No temperature or other sampling parameter is sent to any arm in production, in either phase. For the pilot cohort, a probe on 2026-11-14 (O-2), under Anthropic API version 2023-06-01 and the clients then installed, found that four models (GPT-5.4, Gemini 3.1 Pro, Claude Sonnet 4.6, Claude Opus 4.6) honour temperature, with determinism not guaranteed even at temperature 0 (each Claude model's two temperature-0 answers differed in one of two runs), and that two (Grok 4.20 Reasoning, DeepSeek v4-pro) silently ignore it. The pilot's Claude arms were called on API version 2026-10-21 from the 12:00 ET tick of 2026-10-21 (§3.9); Anthropic's migration guide for that version removes `temperature`, `top_p` and `top_k`, and a probe on the production lock on 2026-12-13 returned an error for every value sent, as documented. For the confirmatory cohort, probes on the production lock on 2026-12-13 (`docs/ops/temperature_probe_2026-12-13/`) found: Claude Sonnet 5.5 and Claude Opus 5.5 reject `temperature` and `top_p` at any value, including 1 (HTTP 400, \"Extra inputs are not permitted\", API version 2026-10-21); GPT-6 Astra accepts temperature only at the default of 1; Grok 4.7 and Gemini 4 Argon accept values in a validated range from 0 to 2, and whether they honour them is not established, because the probe's input gave a single answer at the default."))

E.append(("P7", PRE,
"the number of trials — here, the **6 models + SPY = 7** strategies selected from.",
"the number of trials. The number of trials is the number of model books whose Sharpe is reported in the confirmatory window, plus SPY: the confirmatory books as recorded in the final cohort before the first confirmatory tick, plus the exploratory book. With five confirmatory books that is **5 + 1 + 1 = 7**; if the cohort is reduced to four under `docs/registrations/cohort_refresh_ruling.md` §3, it is 6. A fallback that replaces its target is not an additional trial."))

E.append(("P8", PRE,
"DeepSeek v4-pro, the exploratory arm, does not (`docs/registrations/rq6_harness_and_call_input_retention_ruling.md` §3). |\n",
"DeepSeek v4-pro, the exploratory arm, does not (`docs/registrations/rq6_harness_and_call_input_retention_ruling.md` §3). |\n"
"| **Reasoning** (all RQs) | Every confirmatory arm runs with reasoning on at its provider's default level (Per-Model API Configuration). No confirmatory analysis conditions on whether, or how much, a given call reasoned; reasoning counts are reported descriptively. |\n"))

E.append(("P9", PRE,
"**Gemini snapshot-identifier limitation.**",
"**Client libraries and API versions (Phase A).** Client libraries were installed unpinned on every run until the dependency lock of 2026-10-24; the ledger lists the major versions the unpinned installs crossed. The pilot's Claude arms (`claude-sonnet-4-6`, `claude-opus-4-6`) were called on Anthropic API version 2023-06-01 through the 11:30 ET tick of 2026-10-21, and on API version 2026-10-21 from the 12:00 ET tick of that day, when the unpinned install first resolved `anthropic` 2.0.0 (released 15:51:52Z). Requests sent no sampling parameters, documents or citations, so Anthropic's migration guide documents no change for them. The boundary is recorded because the configuration changed, not because an effect is known. It was crossed once: the install step was unchanged from 2026-08-18 to the lock, and no step cached an installed environment.\n\n"
"**Client retries and timeouts (Phase A).** Until 2026-09-17 the client timeout in force was: Anthropic and OpenAI SDK defaults, 600 s per attempt with two automatic retries; Gemini, the SDK default of 600 s with retries inside it to 2026-08-02, and from 2026-08-02 no client timeout, so that only Google's server deadline applied; xAI and DeepSeek, 120 s. From 2026-09-17 every arm used 300 s, cut where needed to the time left in the tick. The Anthropic and OpenAI clients kept their two automatic retries until 2026-11-29, so a call to those arms could run to about three times its per-attempt timeout; from 2026-12-01 no arm's client retries (`max_retries=0`, `retry_options=None`). Every pilot row classified as a timeout was tested against the timeout in force for its arm and period: a client-side timeout stands if it ran at least 90% of that timeout. No timeout was found to be a connection failure. Two rows are unresolved, because their recorded latency spans two attempts (Gemini, 2026-05-20 and 2026-07-07). Ten further failures are connections closed during the exchange (Gemini 4, Grok 1, DeepSeek 4; provider or network not separable) or a provider-edge failure (DeepSeek, 2026-09-09); they were never classified as timeouts.\n\n"
"**The drawdown halt before its fix.** Before the fix recorded in the ledger, the registered 30% drawdown halt did not operate on cycles in which the model's call failed, nor at the end-of-day pass; it operated only on cycles with a successful call. The code also measured it from the epoch's inception value, not from the running peak the prompts state. Position stops were unaffected, because their sweep runs before the call. No book in any phase was ever at or below its halt line on any row, under either definition: the deepest loss from inception was 5.3% and the deepest fall from a peak 8.9%.\n\n"
"**Forced exits on the venue.** The filter that keeps forced exits out of behavioural metrics was ruled on 2026-11-17 and built in December. No venue forced exit executed in Phase A, so no behavioural figure differs under the old and new filters.\n\n"
"**Launch window, 2026-04-09 to 2026-04-22.** Three defects are ledgered: a key move on 2026-04-09 (commit `6fb70567e` moved the 12:53 ET tick's rows, all made by `claude-opus-4-6`, and its state file from the `claude` key to the `claude_opus` key; not an identity splice); a routing defect from 2026-04-09 to its fix's first governed tick on 2026-04-22, under which Claude Opus's runs wrote their state to Claude Sonnet's state file, while every decision row stayed with its own model; and eight local commits that wrote book state outside the production workflow. The conservation audit of the pilot books is seeded at the last tick of 2026-04-22 and names 2026-04-09 to 2026-04-22 as unaudited; from the seed it replays to zero share and cash difference for all six books at every month-end through 2026-11-05. It drops 863 position remainders below 0.01 share, $13.78 net and $14.77 gross, of which 465 are exactly 0.0001 share, the footprint of a full-exit rounding defect fixed on 2026-11-10.\n\n"
"**Identical inputs before 2026-10-05.** Rows before 2026-10-05 carry no cycle identifier, so for them the identity of every arm's inputs within a tick rests on the code, not on a per-cycle record.\n\n"
"**News coverage by month (Phase A).** Ticks; ticks cut off after 60 names; ticks that got past the cutoff; other patterns, from the period before the fetch order and universe settled: April 207 / 158 / 7 / 42; May 258 / 187 / 51 / 20; June 270 / 173 / 81 / 16; July 283 / 281 / 1 / 1; August 257 / 248 / 5 / 4; September 272 / 267 / 5 / 0; October 286 / 282 / 2 / 2; November 250 / 243 / 7 / 0; December 140 / 136 / 4 / 0 (counted from 2026-04-10 21:23Z, the first tick after the universe grew to 75 names; December through 2026-12-15).\n\n"
"**Gemini snapshot-identifier limitation.**"))

E.append(("P10", PRE,
"The confirmatory arm's identifier, `gemini-4-argon`, is treated as carrying the same limitation unless the December 2026 verification shows that Google's API returns a dated build for it.",
"For `gemini-4-argon` the record now shows one case the response field does reveal: when Google routed requests for `gemini-4-argon` to `gemini-4-carbon` from 2026-12-15, every response named `gemini-4-carbon`, and the pipeline's identity check recorded each as an identity mismatch (§3.10). A silent repoint that kept the requested name would still not be detectable."))

E.append(("P11", PRE,
"and it carries the undated supersession risk this section first registered.",
"and it carries the undated supersession risk this section first registered.\n\n"
"**Identity event, `gemini-4-argon`.** Google deprecated `gemini-4-argon` on 2026-12-01 and announced that from 2026-12-15 requests to it would route to Gemini 4 Carbon (`gemini-4-carbon`); its pages later added that new projects cannot call `gemini-4-argon`, and removed its pricing. From the 14:00 ET slot of 2026-12-15 every response to the arm named `gemini-4-carbon`, and each was recorded as an identity mismatch, abstained and not executed. Before that slot the arm had validated sessions from 2026-12-07. `gemini-4-carbon` is outside the registered refresh rule: it was announced after the resolution date of 2026-10-26 and is past the limit for new arms. Under `docs/registrations/cohort_refresh_ruling.md` §3 the gate outcomes decide whether the Google arm enters Phase B on its registered fallback, `gemini-3.1-pro-preview`, or is excluded; the outcome is recorded in the ledger and the amendment log before the first confirmatory tick. The notice was missed for 14 days by the audit by hand; the identity check, not the audit, caught the change.\n\n"
"**OpenAI later releases.** OpenAI released GPT-6.2 Astra (2026-11) and GPT-6.3 Astra (2026-12-11, `gpt-6.3-astra`) after the resolution date of 2026-10-26. The arm stays `gpt-6-astra` under the registered rule; later releases never migrate an arm. The identifier returned on 2026-12-14 was `gpt-6-astra`. No retirement date was published as of 2026-12-14; OpenAI's past notice periods have run from about 20 days to six months, and a retirement inside the window truncates the arm."))

E.append(("P12", PRE,
"An **automated weekly monitor** — fetch, snapshot, diff, a ledger-ready entry on change, and a timestamped heartbeat on every run including empty ones — is registered as a December 2026 upgrade; until it lands, the by-hand cadence above is the mechanism of record.",
"An **automated monitor** — fetch, snapshot, diff, a ledger-ready entry on change, and a timestamped heartbeat on every run including empty ones — runs on every session day from 2026-12-16, for every confirmatory, fallback and exploratory identifier, and is the mechanism of record from that date. It saves each provider's deprecation page and changelog with its date and sha256; any notice reaches the project the same day, and a notice of under 8 days is ruled on by Research. For undated identifiers that point to a provider's latest version (`grok-4.7`, `deepseek-v4-pro`), a provider update under the same name is visible only if it changes the returned name or, for Grok, the fingerprint, which rotates; the monitor does not close that gap."))

E.append(("P13", PRE,
"*This is a personal research experiment. Not financial advice. Pre-registered on 2026-05-19; methodology locked.*",
"*This is a personal research experiment. Not financial advice. Pre-registered on 2026-05-19; frozen for deposit on 2026-12-20.*"))

# ---------- METHODOLOGY ----------
E.append(("M1", METH,
"is corrected here.\n3. **Reasoning style differences.**",
"is corrected here. **News coverage** is incomplete and is presented to the models in a way they cannot distinguish from neutral news; the pre-registration states it in full (`docs/PRE_REGISTRATION.md` §1, \"News coverage\"). In brief: the fetched news is identical across arms in every cycle; the provider's rate limit refuses requests after the 60th, so 19 names (LMT, UPS, LIN, APD, SHW, FCX, NEM, AMT, PLD, CCI, EQIX, NEE, DUK, SO, D, GLD, SLV, USO, CPER) receive news only when a slow fetch passes the limit; BRK-B receives none, because the request uses `BRK-B` where the provider lists `BRK.B`, a defect in the input pipeline; a name with no fetched news is shown with a sentiment score of +0.00; neither cause is corrected, because correcting either would change the inputs after the frame was frozen and validated.\n3. **Reasoning style differences.**"))

# ---------- TIER 2 (append-only amendment) ----------
T2_APPEND = (
"\n\n## Amendment 2026-12-16 — freeze splice, Part 1\n\n"
"The registered text above is **not edited**. This note adds to it, pre-deposit.\n\n"
"| # | Where | Addition |\n"
"|---|---|---|\n"
"| 1 | T2.3, instance (1) | The drawdown-halt flatten writes a row of the registered administrative class `DRAWDOWN_HALT`, in the cycle the flatten executes: the trigger's valuation, peak and source (an intraday cycle or the end-of-day pass), the flatten's orders by order id, and any quantity below the venue's minimum left in the book. It is not a decision. The book's decision series is censored from the trigger's cycle, and a book whose flatten is pending is not called. The halt's rule is stated in `docs/PRE_REGISTRATION.md` §1, \"Portfolio and risk rules\". |\n"
"| 2 | T2.3 | A forced exit is identified by the executor's stamp: a decision id of the `…-stop-…` form and the stamped reason. A model's own sale counts as behavioural whatever its reasoning text says. |\n"
"| 3 | RQ5, under T2.3 | RQ5's pre-trade weights are the holdings as the model's prompt presented them, after any stop or forced exit in that period, at that period's prices; a forced exit enters neither the pre-trade weights nor the trade. |\n"
"| 4 | RQ1 | Interpretation limit, shared inputs: every arm receives the same market data and the same fetched news in each cycle; the news feed covers 59 of the 79 names on most cycles, and names without fetched news are shown with a neutral sentiment score (`docs/PRE_REGISTRATION.md` §1, \"News coverage\"). Cross-model agreement can therefore reflect shared attention to the same inputs, including how news and its absence are presented, rather than shared reasoning. RQ1 does not separate the two; that separation is exploratory. The estimand, its test and its place in the family are unchanged. |\n"
)


def main(base, out):
    base, out = Path(base), Path(out)
    files = {}
    for f in (PRE, METH, T2):
        files[f] = (base / f).read_text(encoding="utf-8")
    pre_hash = {f: hashlib.sha256(t.encode()).hexdigest() for f, t in files.items()}
    log = []
    for eid, f, old, new in E:
        n = files[f].count(old)
        if n != 1:
            raise SystemExit(f"{eid}: anchor occurs {n} times in {f}")
        files[f] = files[f].replace(old, new)
        log.append({"id": eid, "file": f, "anchor_sha256": hashlib.sha256(old.encode()).hexdigest(),
                    "anchor_chars": len(old), "new_chars": len(new)})
    files[T2] = files[T2].rstrip("\n") + T2_APPEND
    # amendment-log row, inserted after the last 2026-11-21 row
    pre = files[PRE]
    key = "| 2026-11-21 | The Per-Model API Configuration table gains the confirmatory cohort"
    if pre.count(key) != 1:
        raise SystemExit("amendment-log anchor not unique")
    i = pre.index(key); j = pre.index("\n", i)
    row = ("\n| 2026-12-16 | Freeze splice, Part 1: status reads \"frozen for deposit\"; §1 gains the news-coverage disclosure and the portfolio and risk rules, including the drawdown halt from the running peak on every cycle and its administrative class `DRAWDOWN_HALT`; Phase A's capital is stated by epoch; RQ1 gains its shared-inputs interpretation limit; RQ5's pre-trade weights follow T2.3; RQ6's temperature facts are restated from the probes of 2026-12-13; §3.3 states the number of trials as a rule; §3.7 states that no confirmatory analysis conditions on reasoning; §3.9 gains the client, retry, timeout, halt, forced-exit, launch-window, input-identity and news-by-month disclosures; §3.10 gains the `gemini-4-argon` identity event and OpenAI's later releases; the lifecycle monitor is automated and daily from 2026-12-16. | Pre-deposit: facts established in December 2026 and rules made explicit before any confirmatory data exist. No estimand, test, threshold or family membership changes. |")
    files[PRE] = pre[:j] + row + pre[j:]
    for f, t in files.items():
        p = out / f; p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(t, encoding="utf-8")
    post_hash = {f: hashlib.sha256(t.encode()).hexdigest() for f, t in files.items()}
    print(json.dumps({"base": pre_hash, "post": post_hash, "bytes": {f: len(t.encode()) for f, t in files.items()},
                      "edits": log}, indent=1))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
