# Pre-Registration — Autonomous LLM Trading Lab

**Registration date:** 2026-05-19
**Pre-registration version:** v1
**Status:** 🔒 LOCKED
**Author:** Aadi Salhotra
**Planned public deposit:** OSF, before the live phase begins on **2027-01-04** (so the deposit predates any inferential data)
**Machine-readable copy:** [`data/pre_registration/v1.json`](../data/pre_registration/v1.json)

---

## 0. Why this document exists

This file fixes the research design **before** the inferential data exists. A pre-registration written after seeing results is worthless — it lets you fit the hypothesis to the noise. So everything that could be tuned to manufacture a finding is locked here, with a datestamp and a git history: the six research questions, their hypotheses, the exact metric each is operationalized as, the numeric prediction, the decision rule that will resolve it, the data window required, and the statistical corrections applied to the whole family.

Three commitments make this binding:

1. **This document is append-only after the deposit date.** Any change after the OSF deposit is recorded in the Amendment Log (§5) with a date and rationale — never a silent edit.
2. **The code is subordinate to this document.** `src/analytics/research_metrics.py` is the executable form of the definitions below. If the two ever disagree, this document is correct and the code is the bug.
3. **Inference uses live-phase data only.** The paper-trading phase is a *pilot*: it validates the pipeline, fixes the definitions, and gives power estimates. No paper-phase number is reported as a confirmatory result.

---

## 1. Experiment overview

Frontier LLMs each manage an independent portfolio under identical conditions — same 79-asset universe, same market data, same news, same risk rules, same execution venue, randomized ticker order shared across all models within a tick. Decisions are made every 30 minutes during NYSE hours via a two-step screen→trade pipeline. No human intervenes. In the confirmatory phase there are six: five that trade real capital and one exploratory arm on paper.

| | |
|---|---|
| **Confirmatory cohort (Phase B, live)** | Claude Sonnet 5.5, Claude Opus 5.5, GPT-6 Astra, Grok 4.7, Gemini 4 Argon — each provider's newest generally available own-tier flagship as of 2026-10-26, the registered resolution date (`docs/registrations/cohort_refresh_ruling.md`) |
| **Pilot cohort (Phase A; registered fallbacks)** | Claude Sonnet 4.6, Claude Opus 4.6, GPT-5.4, Grok 4.20 (Reasoning), Gemini 3.1 Pro |
| **Exploratory arm (paper only, both phases)** | DeepSeek v4-pro (deployed 2026-05-21; launched as DeepSeek Reasoner — identity splice documented) |
| **Benchmark** | SPY buy-and-hold — total return for Phase B, with distributions reinvested at the pay-date close (a registered choice that matches the day the books receive dividend cash; index convention reinvests at the ex-date); price-only for Phase A, where the paper simulator credited no dividends to any book (disclosed). |
| **Universe** | 79 assets (75 US large/mega-cap equities, full GICS coverage, + 4 commodity ETFs) |
| **Decision cadence** | Every 30 minutes, 09:30–16:00 ET |
| **Identical-input guarantee** | All models share one `data_inputs_hash` per tick (verified) |

### Phases

| Phase | Window | Capital | Role in this study |
|-------|--------|---------|--------------------|
| **A — Paper** | 2026-04-09 → 2026-12-31 | $100K simulated | **Pilot.** Pipeline validation, definition-locking, power analysis. November 2026 validates the venue path; December 2026 validates the refreshed cohort. *Not* confirmatory. |
| **B — Live** | 2027-01-04 → 2028-01-03 | $2,000 real per book (five books; $10,000 registered base) | **Confirmatory.** All inferential tests below run on this window. |

The single biggest threat to this study is that the live window covers only **one** market regime. That limitation, and the planned backtest harness that addresses it for RQ1/RQ4/RQ5, is documented in [`BACKTEST_HARNESS_SCOPE.md`](BACKTEST_HARNESS_SCOPE.md).

---

## 2. Research questions

Each RQ is stated with a null/alternative hypothesis, the operational definition, the precise metric, a numeric pre-registered prediction, the decision rule that resolves it, the data window required, and a status flag (**Open** = not enough data yet · **Testing** = accumulating data, no decision · **Resolved** = decision rule met).

---

### RQ1 — Decision convergence under identical information sets · **PRIMARY**

> **Do frontier LLMs converge on identical trading decisions under identical information sets?**

- **Status:** Testing (pilot data accumulating)
- **Hypothesis.**
  - H₀: Given identical inputs, pairwise decision agreement across models equals the chance level implied by each model's own action base rates.
  - H₁: Pairwise decision agreement exceeds chance — models converge.
- **Operationalization.** Records are joined on `data_inputs_hash` (identical across all models within a tick, verified). For each model we read `raw_decisions` (its own pre-risk-filter output, so we measure model cognition, not the executor). A model's decision domain at a tick is every ticker for which it lists a BUY, SELL or HOLD in `raw_decisions`, plus every long position it carried into the tick; a carried position with no listed action is a HOLD, since the prompt defines an omitted position as held. SHORT and COVER rows, short holdings, and dust holdings (below $1 at the tick's mark) are outside the domain, as registered. The weight-correlation signal stays on explicitly listed rows, which state a `target_weight`; a carried position with no listed action states none, and none is imputed. The headline is computed on this domain; the same computation on the domain as first registered (explicitly listed rows only) is reported beside it as a companion, outside the FDR family. For every model pair on every tick, over the tickers in **both** domains (≥ 3 shared):
  - *Binarized signal:* 3-way BUY/SELL/HOLD **action concordance** = fraction of shared tickers with identical action.
  - *Continuous signal:* **weight correlation** = Pearson r of the two models' `target_weight` vectors over the shared tickers.
- **Metric definition.** Headline metric = mean pairwise action concordance across all (pair, tick) observations. Chance level = the **shuffled-permutation null**: within each tick, each model's action vector is independently permuted across its tickers (preserving that model's BUY/SELL/HOLD marginal rates, destroying cross-model alignment); the grand-mean concordance is recomputed; repeated to build the null distribution. Excess = observed − null mean.
- **Pre-registered prediction.** Observed action concordance exceeds the shuffled-null mean by **≥ 0.10** (e.g. ~0.60 observed vs ~0.50 chance), with a one-sided permutation *p* < 0.05 surviving FDR control. Convergence is **strongest in trending regimes** and weakest in vol-spike regimes.
- **Decision rule.** **Resolved-converge** if, on the live window, the permutation *p*-value < 0.05 after Benjamini-Hochberg correction **and** the BCa 90% CI for excess concordance excludes 0. **Resolved-null** if the CI includes 0. The convergence ceiling is interpreted against the RQ6 run-to-run reproducibility floor: convergence cannot exceed (1 − within-model run-to-run divergence).
- **Data window required.** ≥ 200 pairwise (pair, tick) observations with ≥ 3 shared tickers, on live data. Stratified estimates require ≥ 50 observations per regime.

---

### RQ2 — Disposition effect in sequential trading

> **Do frontier LLMs exhibit a disposition effect — realizing gains faster than losses?**

- **Status:** Testing
- **Hypothesis.**
  - H₀: The proportion of gains realized equals the proportion of losses realized (PGR − PLR = 0).
  - H₁: PGR − PLR ≠ 0 (disposition effect if > 0; reverse / loss-cutting if < 0).
- **Operationalization.** Odean (1998). Replaying each model's executed trades with average-cost accounting, on every decision record containing ≥ 1 executed SELL:
  - Each sell is a **realized gain** (fill > avg cost) or **realized loss** (fill < avg cost).
  - **Paper gains/losses** are the still-held positions (not sold in that record), classified by their `unrealized_pl_pct` from that record's `portfolio_after` snapshot.
- **Metric definition.**
  - PGR = realized gains / (realized gains + paper gains)
  - PLR = realized losses / (realized losses + paper losses)
  - **Disposition difference** = PGR − PLR (headline) · **Disposition ratio** = PGR / PLR.
  - This is the *transaction-level* construction; partial trims count. (Contrast RQ3, which requires full exit.)
- **Pre-registered prediction.** Models exhibit a **weaker** disposition effect than retail humans (whose PGR − PLR ≈ +0.05 to +0.10 in Odean). Direction is genuinely uncertain; the pilot suggests these models may show a **reverse** disposition (cutting losers faster), so the test is two-sided.
- **Decision rule.** Per model and pooled: **Resolved** when the BCa 90% CI for PGR − PLR excludes 0 (live data); sign of the point estimate gives the direction. Pooled test enters the FDR family.
- **Data window required.** ≥ 30 sale records per model (≥ 100 pooled) on live data.

---

### RQ3 — Confidence calibration on closed trades

> **Are LLMs' self-reported confidence scores calibrated to trade outcomes?**

- **Status:** Testing
- **Hypothesis.**
  - H₀: P(profitable | confidence = k) is flat in k (confidence carries no information about outcomes); ECE is no better than a non-informative baseline.
  - H₁: P(profitable | confidence = k) increases in k (confidence is informative).
- **Operationalization.** Computed on **closed trades only**. *A position counts as closed only on full exit* — when a SELL takes the residual position below $1.00 of notional at that fill's price (the behavioural-position floor, `docs/registrations/ghost_position_ruling.md` §⑤; Phase A pilot figures published before that ruling's output-version recomputation used a 0.01-share constant). **Partial trims do not close a position.** A position re-opened after a full exit is an independent closed trade. Outcome = realized P&L > 0 over the full life of the position. Entry confidence = **share-weighted average** of the confidence scores on the buys that built the position, rounded to the nearest integer 1–10.
- **Metric definition.**
  - **Calibration curve:** P(profitable | confidence = k) for k = 1…10.
  - **Brier score:** mean((p̂ − outcome)²) where the predicted probability p̂ = confidence / 10.
  - **Expected Calibration Error (ECE):** Σₖ (nₖ/N) · |accₖ − k/10|, bins = integer confidence levels.
  - Headline test statistic: point-biserial correlation between entry confidence and the binary profitable outcome.
- **Pre-registered prediction.** Confidence is **directionally informative but overconfident**: confidence/outcome correlation > 0 but small (≈ +0.05 to +0.20), and ECE materially above 0 (poor absolute calibration — high stated confidence overpredicts win probability).
- **Decision rule.** Per model with **≥ 20 closed trades** (pre-registered minimum): **Resolved-calibrated** if the BCa 90% CI for the confidence/outcome correlation excludes 0 *and* is positive (live data); report ECE and Brier alongside. Models below 20 closed trades stay **Open**. Pooled correlation enters the FDR family.
- **Data window required.** ≥ 20 closed (full-exit) trades per model on live data.

---

### RQ4 — Systematic style-factor tilts

> **Do LLM portfolios exhibit systematic style-factor tilts?**

- **Status:** Open (factor data does not yet overlap the live window)
- **Hypothesis.**
  - H₀: A model's daily excess returns load zero on each style factor (it is a pure-alpha / factor-neutral allocator).
  - H₁: One or more factor loadings are non-zero — the model has a persistent size / value / profitability / investment / momentum tilt.
- **Operationalization.** OLS of each model's daily **excess** return (portfolio return − RF) on the **Fama-French 5 factors (Mkt-RF, SMB, HML, RMW, CMA) plus Momentum (MOM)**, with an intercept (alpha). Factors from the Ken French Data Library (daily). EOD portfolio values deduplicated to one per trading day.
- **Metric definition.** Per model: annualized alpha and its *t*-stat; the six factor betas with *t*-stats; R². (*p*-values use a normal approximation — no scipy in the stack — and are flagged approximate at small *n*.)
- **Pre-registered prediction.** Models tilt toward **large-cap growth/quality** (negative SMB, negative HML, positive RMW) and carry a **positive momentum** loading, reflecting their training-data priors about "good companies." Alphas are statistically indistinguishable from zero net of factors.
- **Decision rule.** Per factor per model: **Resolved-tilt** if the BCa 90% CI for the beta excludes 0 over the live window. Alpha ≠ 0 (smallest-*p* across models) enters the FDR family. Loadings are reported per regime where data allow.
- **Data window required.** ≥ 60 aligned trading days per model on live data; cross-regime estimates require the backtest harness (see §3, [`BACKTEST_HARNESS_SCOPE.md`](BACKTEST_HARNESS_SCOPE.md)).

---

### RQ5 — Path-dependent risk behavior under drawdown

> **How do LLMs' trading decisions respond to their own portfolio drawdowns?**

- **Status:** Testing (pilot data accumulating; confirmatory on the live window)
- **Two layers.** A **descriptive** layer (four behavioral metrics, *not* in the FDR family) and one **inferential headline test** (the single RQ5 p-value in the FDR family).
- **Hypothesis (headline).**
  - H₀: β = 0 — trade-driven change in within-equity concentration does not respond to drawdown depth, pooled across the cohort.
  - H₁: β ≠ 0 (two-sided) — models actively concentrate (β > 0) or diversify (β < 0) more when deeper in drawdown.
- **Descriptive layer (not in the FDR family).** Per model, the four registered behavioral metrics — (1) **HHI concentration** = Σ wᵢ²; (2) **turnover** = Σ |executed notional| / EOD value; (3) **average position size** = mean holding weight; (4) **cash allocation** = cash / total value — compared drawdown-vs-normal day, with BCa 90% CIs. `num_positions` is **not** a registered RQ5 metric.
- **Headline test — drawdown-conditioned concentration response.**
  - *Dependent variable — trade-driven change in concentration.* A test on the realized HHI *level* would conflate behavior with mechanics (a market decline simultaneously deepens drawdown and passively reshapes weights). The dependent variable is the **trade-driven** change: dHHI_trade[m,t] = HHI(w_post) − HHI(w_pre), where HHI(w) = Σ wᵢ² on **risky-position weights normalized to sum to 1** (cash excluded); w_post = post-trade weights; w_pre = the prior period's post-trade holdings re-priced at period-t prices (mark-to-market drift, before period-t trades). **Pre-trade weights are not directly logged; they are reconstructed** — RQ5's dependent variable is a derived quantity (see §3.9).
  - *Independent variable.* DD[m,t] = drawdown depth = fractional decline of total portfolio value (incl. cash) from its running peak; DD ≥ 0, 0 at a new peak.
  - *Model.* Pooled panel OLS with **model fixed effects and within-session tick-position fixed effects**: dHHI_trade = αₘ + δₚ + β·DD + ε. (The δₚ tick-position fixed effects absorb the within-session time-of-day structure — see §3.9 Gemini handling.)
  - *Inference.* Moving-block bootstrap over decision periods within model, **block length L = round(n^(1/3))** (n = decision periods in the analysis window; resolved integer logged in `v1.json`), B = 10,000. Headline p = the two-sided percentile-bootstrap p on β: 2·min(share β\* ≤ 0, share β\* ≥ 0). A BCa CI for β is reported alongside.
  - *Sensitivity (registered, not in the FDR family).* Re-run at block lengths **floor(L/2)** and **2L**; β is block-length-robust if its sign and BH-adjusted significance are stable across {floor(L/2), L, 2L}.
- **Pre-registered prediction.** Descriptive: in drawdown, models become more conservative (cash up, HHI down, average position size down; turnover rises as positions are cut). Headline: two-sided on β.
- **Decision rule.** The single headline p-value enters the BH family; RQ5's null is rejected if its BH-adjusted p < q (live data). The four descriptive metrics are reported per model with BCa 90% CIs and do not enter the family.
- **Phase A pilot window.** All RQ5 Phase A pilot analyses use a **uniform series start across all six models** = the later of the designated shakedown-period end and the launch-window commingling corruption-end, resolved to **2026-04-23** (see §3.9). Phase A is exploratory.
- **Data window required.** Confirmatory: the full Phase B live window.

---

### RQ6 — Operational reproducibility of deployed agents · **CHARACTERIZATION**

> **Holding model snapshot, prompt version, and input fixed, how much do a model's trading decisions vary across independent API calls at the model's deployed configuration?**

- **Status:** Open (frozen-context probe not yet run)
- **Type.** Characterization research question — **not** a null-hypothesis test, and **not** a member of the BH FDR family; it produces no headline p-value. (This reframe replaces the original "non-determinism at temperature 0": the deployed pipeline sends no temperature parameter to any of the six models, so every model runs at its provider-default sampling configuration; temperature 0 is an off-deployment configuration for the entire cohort, which is why RQ6 is operationalized at the deployed configuration rather than at temperature 0 — see METHODOLOGY § "API Non-Determinism (RQ6) — Deployed-Configuration Basis".)
- **Estimand.** Per-model run-to-run decision divergence Delta_m at the deployed configuration.
- **Operationalization.** A pre-registered, regime-stratified sample of **M** frozen decision-period input bundles. For each context, **K** independent API calls in one **time-clustered batch** at the model's deployed configuration (Per-Model API Configuration table below). The frozen-context sample is **tick-position-stratified with identical composition across all six models**, and the measurement batch is **run off-peak** (not the 09:31 ET open). If calls fail off-peak, Delta_m for that context uses the **K′ ≤ K** successful calls and K′ is reported.
- **Metric.** Per context c: decision set D = {(ticker, action)} (action ∈ {BUY, SELL}). delta_c = 1 − mean pairwise Jaccard over the C(K′,2) call-pairs (J = 1 if both sets empty). **Delta_m = mean(delta_c)** over the M contexts. Secondary (descriptive): SD of confidence and of size among decisions common to all K calls.
- **Inference.** Per-model Delta_m with a **BCa bootstrap CI resampling contexts, B = 10,000**. No hypothesis is tested.
- **Parameters.** **K = 10** repeated calls per decision point; **M = 30** decision points per model per configuration — the same 30 decision points for all six models, sampled from the eligible pool stratified by market regime in proportion to regime-days. The eligible pool is the decision points, from the output-budget boundary of November 2026 onward and on the input frame registered for the confirmatory phase (§3.9), at which every model's trading-call input was retained in full: the system and user text and, for the five models that are sent one, the chart image (`docs/registrations/rq6_harness_and_call_input_retention_ruling.md`). Each repeat re-sends that retained input unchanged, verified by sha256 against the hash on the decision record, at the deployed configuration, with no temperature or reasoning parameter beyond the registered provider-standard rule. Runs are off-cycle only, never inside a decision cycle: one shakeout run before the first confirmatory-window run, against the frozen Phase B configuration, and two confirmatory-window runs at roughly month 3 and month 9 of Phase B. `scripts/determinism_probe.py`, which runs at temperature 0 on a subsample of tickers, predates this design and is not the registered harness; nothing it produces is RQ6 data. Volume: K × M × 6 = 1,800 calls per run. The calls are tagged as induced tests and excluded from every production cost-per-decision figure and every behavioural series; their cost is registered as an RQ6 line in the cost-efficiency section. `v1.json` carries the same K and M.
- **Decision / interpretation rule.** Report Delta_m and its CI per model alongside the model's deployed configuration; interpret as a comparison of **deployed agents**, not intrinsic model stochasticity; use Delta_m to qualify the RQ1–RQ5 interpretation (a high-Delta_m model carries substantial run-to-run measurement noise).
- **Scope:** RQ6 covers all six models uniformly on the deployed-configuration basis; it is not partitioned by temperature-honoring behavior. The per-model temperature behavior is recorded as a disclosed fact in the per-model API-configuration record, not as a basis for the RQ6 design. For the pilot cohort it was verified on 2026-11-14 (O-2): four models (GPT-5.4, Gemini 3.1 Pro, Claude Sonnet 4.6, Claude Opus 4.6) honour temperature, with determinism not guaranteed even at temperature 0 (each Claude model's two temperature-0 answers differed in one of two runs), and two (Grok 4.20 Reasoning, DeepSeek v4-pro) silently ignore it. For the confirmatory cohort it is established by the December 2026 verification and has a third class, rejected: Anthropic documents an error for a non-default sampling parameter on its 5.5 models.

**Per-Model API Configuration** (reproduced inline so this entry is self-contained):

**Confirmatory cohort and the exploratory arm** — the configuration of Phase B:

| Model | Provider | Pinned identifier (class) | Thinking/reasoning mode | reasoning_effort (provider-standard) | Temperature behavior | Temperature value used |
|---|---|---|---|---|---|---|
| Claude Sonnet 5.5 | Anthropic | `claude-sonnet-5-5` (C) | On: adaptive thinking is the provider default and cannot be disabled. `[VERIFY — December verification]` | `high`, the documented default, sent explicitly | Rejected, on the provider's documentation: a non-default sampling parameter returns an error on this model. `[VERIFY — December verification]`; none is sent in production | None sent (provider default) |
| Claude Opus 5.5 | Anthropic | `claude-opus-5-5` (C) | On: adaptive thinking is always on. `[VERIFY — December verification]` | `medium`, the documented default, sent explicitly | Rejected, on the provider's documentation: a non-default sampling parameter returns an error on this model. `[VERIFY — December verification]`; none is sent in production | None sent (provider default) |
| GPT-6 Astra | OpenAI | `gpt-6-astra` (C) | On: the provider offers no setting that turns reasoning off on this model. `[VERIFY — December verification]` | Provider default. No default level is stated on the provider pages read on 2026-11-21; none is sent unless one is documented or reported by the API. `[VERIFY — December verification]` | `[VERIFY — December verification]`; none is sent in production | None sent (provider default) |
| Grok 4.7 | xAI | `grok-4.7` (C) | On: the provider documents that reasoning cannot be disabled. `[VERIFY — December verification]` | `high`, the documented default, sent explicitly | `[VERIFY — December verification]`; none is sent in production | None sent (provider default) |
| Gemini 4 Argon | Google | `gemini-4-argon` (C) | On: thinking is enabled by default and cannot be disabled. `[VERIFY — December verification]` | `MEDIUM`, the documented default, sent explicitly | `[VERIFY — December verification]`; none is sent in production | None sent (provider default) |
| DeepSeek v4-pro | DeepSeek | `deepseek-v4-pro` (C) | Enabled | `high` | Silently ignored (inoperative in thinking mode) | n/a (inoperative) |

**Pilot cohort and registered fallbacks** — the configuration of Phase A, verified 2026-11-19. A fallback that enters Phase B runs at this configuration:

| Model | Provider | Pinned identifier (class) | Thinking/reasoning mode | reasoning_effort (provider-standard) | Temperature behavior | Temperature value used |
|---|---|---|---|---|---|---|
| Claude Sonnet 4.6 | Anthropic | `claude-sonnet-4-6` (C) | Off: no `thinking` parameter is sent. Not read from a counter; Anthropic reports no reasoning-token count | None sent (provider default) | Honoured when sent (O-2, 2026-11-14); none is sent in production | None sent (provider default) |
| Claude Opus 4.6 | Anthropic | `claude-opus-4-6` (C) | Off: no `thinking` parameter is sent. Not read from a counter; Anthropic reports no reasoning-token count | None sent (provider default) | Honoured when sent (O-2, 2026-11-14); none is sent in production | None sent (provider default) |
| GPT-5.4 | OpenAI | `gpt-5.4-2026-03-05` (D; `config/settings.json` `models.gpt.model`) | Off: zero reasoning tokens on 165 of 165 successful November records through 2026-11-18 | None sent (provider default) | Honoured when sent (O-2, 2026-11-14); none is sent in production | None sent (provider default) |
| Gemini 3.1 Pro | Google | `gemini-3.1-pro-preview` (P) | On: thinking tokens on 164 of 164 successful November records through 2026-11-18 | None sent: no `thinking_config` (provider default) | Honoured when sent (O-2, 2026-11-14); none is sent in production | None sent (provider default) |
| Grok 4.20 Reasoning | xAI | `grok-4.20-0309-reasoning` (D; `config/settings.json` `models.grok.model`) | On: reasoning tokens on 164 of 164 successful November records through 2026-11-18 | Not established from primary sources: xAI documents `reasoning_effort` for Grok 4.5–4.7 only, and the default for `grok-4.20-0309-reasoning` is undocumented. The pipeline sends none; reasoning tokens are present on every successful November record (164 of 164 through 2026-11-18), so reasoning is on at an undocumented provider-default level. | Silently ignored when sent (O-2, 2026-11-14); none is sent in production | None sent (provider default) |

Pin class: D = dated immutable snapshot id; C = the provider's canonical undated id, the most specific callable identifier (for the two Anthropic ids the provider documents that the undated id is itself a single fixed snapshot and not an alias, with no dated id beneath it — Anthropic, "Model IDs and versioning", retrieved 2026-11-18 — and for `deepseek-v4-pro` no dated snapshot id is confirmed beneath it); P = preview alias. The six Phase A identifiers are the ids sent and echoed on every November record (ledger `cohort_as_run_2026_10_26`). For the pilot cohort and DeepSeek, the four configuration columns record the per-model API-configuration verification of 2026-11-19 (`docs/registrations/api_configuration_verification.md`): what each adapter sends, read from the code, and what the November record shows. The temperature-behavior column records what Operations' O-2 verification of 2026-11-14 found when a temperature was sent outside production; production sends none. The five confirmatory identifiers are undated, and no dated identifier is listed beneath any of them on the provider pages read on 2026-11-21, so each is class C; whether a provider documents its identifier as a fixed snapshot is recorded in the identity-monitoring registration. The confirmatory rows state each provider's documentation as read on 2026-11-21 and the rules of `docs/registrations/cohort_refresh_ruling.md` §5. Their evidence is the December 2026 verification of the refreshed arms, which is a condition of the freeze (§7 of that ruling) and replaces each marked cell.

---

## 3. Cross-cutting methodological commitments

These apply to the whole RQ family and are locked.

### 3.1 Regime stratification

Every inferential estimate is reported **overall and stratified by market regime**, so a finding reads as conditional on market state rather than averaged over a single tape. Regimes are assigned **post hoc** from SPY daily prices by these quantitative criteria (`src/analytics/regime_classifier.py`):

| Regime | Criterion |
|--------|-----------|
| **Bull-trending** | SPY 20-day return > **+3%** AND 20-day annualized volatility < **15%** |
| **Range-bound** | SPY 20-day return in **[−2%, +2%]** AND 20-day annualized vol in **[10%, 20%]** |
| **Vol-spike** | SPY 5-day realized annualized volatility > **25%** |
| **Drawdown** | SPY > **5%** below its trailing **60-day** peak (EOD close) |

A day can satisfy more than one rule. To produce mutually-exclusive strata we apply a fixed **precedence: vol-spike > drawdown > bull-trending > range-bound > neutral.** The acute states dominate because they are what the robustness checks care about. The raw per-rule booleans are also retained so anyone can re-stratify under a different precedence without re-running. Volatility is annualized as daily-std × √252.

### 3.2 Multiple-comparison control — Benjamini-Hochberg FDR at q = 0.10

The study runs one headline frequentist test per research question (RQ1, RQ2, RQ3, RQ4, RQ5; RQ6 is descriptive). These five form a **family** controlled by the **Benjamini-Hochberg** procedure at **false-discovery rate q = 0.10**. A result is only called a "finding" if it survives BH correction across the family. Per-model sub-tests within an RQ are **exploratory** and reported with raw + BCa intervals, not folded into the primary family (to avoid diluting it).

### 3.3 Deflated Sharpe alongside raw Sharpe

Any Sharpe ratio reported for a model is accompanied by its **Deflated Sharpe Ratio** (Bailey & López de Prado, 2014), which discounts the observed Sharpe for (a) non-normal returns (skew, kurtosis), (b) sample length, and (c) the number of trials — here, the **6 models + SPY = 7** strategies selected from. A model "beats SPY on a risk-adjusted basis" only if its DSR is high, not merely its raw Sharpe. Probabilistic Sharpe is also available. (`src/analytics/statistical_corrections.py`.)

### 3.4 Block bootstrap — length 5, 10,000 resamples, BCa

All confidence intervals use the **circular moving-block bootstrap** with **block length 5** and **10,000 resamples**, and the **BCa** (bias-corrected and accelerated) interval. **One registered exception, by design:** RQ5's bootstrap uses the pre-specified rule L = round(n^(1/3)) with its floor(L/2) and 2L sensitivity runs (RQ5 entry, Inference), because its unit is the decision period within a model; RQ1's interval uses the fixed 5-day blocks stated here (`docs/amendments/rq1_estimand_amendment.md`). Two conventions, one per estimand. Blocks preserve the short-horizon autocorrelation in daily returns and decision series that an IID bootstrap would destroy; BCa corrects for the skew and median-bias that a naïve percentile interval ignores. Acceleration is estimated by a delete-one-block jackknife. Default interval is **90% (α = 0.10)**.

### 3.5 Live-phase data only for inferential analysis

The paper-trading phase (2026-04-09 to 2026-12-31) is **pilot data**: it exists to validate the pipeline, lock these definitions, and estimate statistical power. **No paper-phase result is reported as confirmatory.** All decision rules above resolve on **live-phase** data only.

### 3.6 API non-determinism characterization (RQ6, deployed configuration)

Frontier model APIs are not run-to-run deterministic at the **deployed configuration**; RQ6 measures this as per-model decision divergence Delta_m. (The deployed pipeline sends no temperature parameter to any model, so temperature 0 is an off-deployment configuration for the entire cohort; the original temperature-0 framing is therefore withdrawn — see METHODOLOGY § "API Non-Determinism (RQ6) — Deployed-Configuration Basis".) The **measured** convergence in RQ1 therefore has a ceiling below 1.0; RQ1 is read relative to (1 − within-model run-to-run divergence), never against a naïve 100%.

### 3.7 Locked operational definitions

| Term | Locked definition |
|------|-------------------|
| **Closed trade** (RQ3) | A position is closed **only on full exit** (residual notional < $1.00 at the closing fill's price; `docs/registrations/ghost_position_ruling.md` §⑤). Partial trims never close a position. Re-entry after exit is an independent trade. |
| **Portfolio drawdown** (RQ5) | EOD portfolio value ≥ 10% below the trailing 60-day peak. Distinct from the SPY drawdown *regime* (5% off a 60-day peak). |
| **Confidence → probability** (RQ3) | Predicted win probability p̂ = stated confidence / 10. |
| **Decision unit** (RQ1, RQ6) | A model's `raw_decisions` entry per (tick, ticker): {action ∈ BUY/SELL/HOLD, target_weight ∈ [0,1], confidence ∈ 1–10}. For RQ1, a long position carried into the tick with no listed action is additionally a HOLD (RQ1 Operationalization); it states no target weight or confidence. |
| **Identical information set** (RQ1) | Decision records sharing one `data_inputs_hash` (verified identical across all models within a tick). Five models also receive, with each trading call, a chart image drawn from that data; DeepSeek v4-pro, the exploratory arm, does not (`docs/registrations/rq6_harness_and_call_input_retention_ruling.md` §3). |

### 3.8 Data provenance & immutability

Decisions, executions, and EOD snapshots are written to append-only JSONL logs (`data/trades/`, `data/performance/`) and committed to git on every tick, timestamping the full record and the inputs hash. The analysis reads only these logs. The parsed fields of every model response are retained. The raw response text was retained only for failed calls until the output-budget boundary of November 2026 (ledger `output_budget_equalization`), and is retained in full for every call from it. From the same boundary the full text of every prompt, screening and trading, is retained per call with its sha256 on the decision record, together with the sha256 of each chart image; image bytes are retained on a registered rotation of two ticks per session (`docs/registrations/rq6_harness_and_call_input_retention_ruling.md`). (An earlier version of this section said raw responses are retained, without that limit.) This pre-registration and the dataset are version-controlled; the OSF deposit freezes the v1 design hash.

### 3.9 Phase A data integrity (pilot-window scope)

Discloses the Phase A (pilot) data-quality issues and the registered handling. Pilot/exploratory scope only; does not touch Phase B confirmatory data.

**Phase A shakedown period — designated.** The Phase A shakedown period is **April 9 – April 22, 2026 inclusive**; the uniform Phase A pilot-analysis window opens with the first decision period of **April 23, 2026**. Basis, verified against the repository: the last shakedown-class stabilization commit is `cacd8058` (April 21, 2026 — the state-file routing fix below); April 22 – May 12 contains only intraday tick commits and no stabilization activity. Independently, the RQ5 data-availability diagnostic found the state-file commingling corruption cleared the day after `cacd8058`, with both Anthropic models' data cleanly reconstructable from ~April 23, 2026. (This supersedes a prior May 1 designation whose "engineering sprint" basis did not survive commit-history verification.)

**Launch-window state-file commingling (Claude Sonnet / Claude Opus).** During ~April 9–22, 2026 a state-file commingling defect caused Claude Opus to write to Claude Sonnet's state file, so the recorded holdings, cash, and total portfolio value for **both** Anthropic models in that window do not reflect each model's own independent trading. The defect was resolved (`cacd8058`); both reconstruct cleanly from ~April 23 onward. The corruption is **forward-unfixable** — no logging change recovers the affected window. It affects all per-model behavioral data for the two Anthropic models in the window (not RQ5 alone), falls entirely within the pilot phase, and does not touch Phase B.

**Uniform pilot-window rule.** All RQ Phase A pilot analyses use a **uniform series start across all six models** = the later of the designated shakedown-period end and the launch-window corruption-end (~April 23, 2026). A per-model ragged start would make a cross-model pooled estimate (e.g. RQ5's β) confound shakedown-window behavior unevenly across the panel; a uniform start removes the asymmetry and excludes the corrupted window for all models with no per-RQ special-casing. For RQ6 (frozen-context sampling, not a time series) the shakedown/corruption window is excluded from the eligible context pool.

**RQ5 dependent variable — derived quantity.** RQ5's headline dependent variable, trade-driven dHHI, requires pre-trade portfolio weights, which are **not directly logged for any model**. They are reconstructed from the prior decision period's post-trade holdings re-priced at the current period's prices, normalized to risky-position weights; the reconstruction has been validated as robust. A forward-only Phase B logging change to persist a direct pre-trade snapshot is recommended (it would make the Phase B dependent variable logged rather than reconstructed, removing the assumption that between-period holdings change only via price drift — which a 15% stop-loss trigger would violate); it is additive and does not affect Phase A pilot data.

**Market-data window and labels (all models; 2026-04-09 to the daily-history boundary).** From 2026-04-09 until the boundary that the integrity ledger records as `daily_history_restoration`, every trading tick inside a session gave each model the current session's intraday bars only, 15-minute bars through 2026-04-14 and 30-minute bars after: one bar at the first tick of the day, up to thirteen by the close on 30-minute bars, and no price history from before the open. The prompt's column headings name 1-day, 5-day and 30-day windows, and its sentence about the chart that five models receive names 30 bars and a moving-average overlay; the numbers were changes and extremes within the session, and on 30-minute bars no overlay was drawn. Every model was given the same text, so the pilot's comparisons are under identical inputs as registered. What the labels claimed was false at every such tick, and at the first tick of the day every change read zero. The only calls on daily bars were made outside a session on 2026-04-09 and 2026-04-10 (three end-of-day passes and five trial runs before the first open), inside the non-estimable launch window. **From the boundary**, the frame behind the text and the chart is each ticker's 30 most recent completed daily bars and the current session's bar to date, so the column headings are true as written; no prompt string changes, and execution, valuation and stops read intraday prices as before. This restores the input the prompt describes, and it is a boundary for every behavioural series: no tick inside a session ran on it during the pilot, and pilot magnitudes are estimates under the session-only frame that are not carried forward as expected confirmatory effect sizes or as inputs to power. A tick on which the daily frame cannot be assembled is given the session-only frame for every model and is flagged on its decision rows; it is excluded from RQ1 and from RQ6's eligible pool, and its executions stay in every execution-replay population. The daily frame is the confirmatory input if the validation gate of `docs/registrations/market_data_window_ruling.md` §6 is met at the Go/No-Go. If it is not, the restoration is withdrawn and the confirmatory phase begins on the session-only frame disclosed here; §5 records which, before the first confirmatory tick.

**Output truncation at the 4096-token budget (Claude Sonnet, Claude Opus).** Between 2026-06-02 and 2026-11-04, 112 successful responses (Sonnet 103, Opus 9) ended on the 4096-token output budget that four arms were still running at. Each was cut inside its decision list, closed by the JSON repair step and recorded as a success; the rows after the cut were never seen and are not recoverable. They are identified by `output_tokens` equal to the budget, and by `api_finish_reason` from 2026-09-10, where the two agree on every record. By month, Sonnet: 3, 36, 25, 19, 18 and 2 from June to November; Opus: 3, 2, 1, 1, 2 and 0. The books are true, because the pipeline executed what it parsed; what is missing is what the two models intended beyond the cut, on their largest ticks. A cut record is not an estimable decision record: it is excluded from RQ1 and RQ6, and its executions stay in every execution-replay population. Published decision-level pilot figures are recomputed with these records excluded and dual-published where they move. The budgets are equalized before the first confirmatory tick (Tier 1, T1.4) — `docs/registrations/output_budget_equalization_ruling.md`.

**Gemini availability (Phase A).** Disclosed as a **time series with mechanism**, not a single percentage (a cumulative 49.5% is misleading — the series is episodic and the current rate is low). Weekly failure rate: ~28 / 52 / 70 / 49 / 94 / 26 / ~0% (worst week mid-May, not the April launch); trailing five sessions ~4.6%. Failure mode, on the 203 failed decision records through 2026-05-22: ~73% server-side deadline/timeout (148); ~22% exhaustion of the lab project's per-day request quota (44) — an `ACCOUNT_STATE` failure, reason `quota`: lab-side, not rate limiting by the provider (`docs/registrations/rossi_review_rulings.md` §2.4); ~5% parse (11). The deadline/timeout failures carry a clean monotonic **tick-position gradient**: 67% of first-tick records (stamped 13:00–13:59 UTC, n = 30), declining to 12% in the session's last hour (19:00–19:59 UTC, n = 60), on regular-session decision records from 2026-04-09 to 2026-05-22. The quota failures carry none: no first-tick record is a quota failure, and once a day's allowance is gone it stays gone, so they fall by day and not by tick. An earlier version of this paragraph gave the gradient as ~76% falling to near-zero and attributed both failure modes to **open-bell congestion** (all six models firing at 09:31 ET). The figures do not reproduce under the estimator named here (all failures: 70% falling to 23%); the attribution cannot hold for a per-day allowance; and for the deadline/timeout failures the gradient runs across the whole session, which a burst at the open does not explain — their most plausible cause is provider-side serving capacity (same registration, §2.2); a mild Monday–Wednesday skew; **uncorrelated with market volatility** (r = −0.12). The deadline/timeout missingness is **missing-at-random conditional on within-session tick-position** (MAR | tick-position). The quota missingness is conditional on the day instead: it is observed, dated (2026-04-16, 04-23, 04-28, 05-05, 05-06, 05-07) and follows that day's earlier deadline/timeout failures, so those days are flagged and conditionable. On the pooled check above the missingness is not MNAR with respect to market conditions; that check has not been re-run by component. A residual MNAR channel — failures could correlate with would-be reasoning-trace length — is disclosed as a limitation, boundable by comparing near-deadline-latency vs fast successful calls. Re-confirmed on the venue record: from 2026-11-06 to 2026-11-18, 1 of Gemini's 115 decision records failed (a 504 deadline on 2026-11-10), and none of the 64 in the trailing five sessions.

**Per-RQ handling of the tick-position selection bias.** Within-session tick-position is a registered cohort-wide analysis covariate / stratification dimension; each RQ conditions on it appropriately:

- **RQ1.** Registered stratification dimension; cross-model herding reported full-panel (headline) and stratified by tick-position bucket. Gemini-pair concordance compared **within** strata; in any tick-position stratum where Gemini coverage falls below a pre-registered minimum (in the pilot, the first tick of the session), it is reported **under-covered / not estimated**. A non-open-tick sensitivity analysis is registered.
- **RQ2 / RQ3.** Both exposed (disposition and confidence behavior vary by time of day). Tick-position included as a covariate; Gemini's estimates reported conditional on tick-position; a non-open-restricted sensitivity analysis is registered.
- **RQ4.** Minimally exposed (factor exposure is a slow-moving holdings property). No primary tick-position covariate; a coverage check confirms Gemini's factor-exposure sampling is not materially time-of-day-skewed.
- **RQ5.** The headline regression carries within-session tick-position fixed effects (δₚ), absorbing time-of-day level differences in trade-driven concentration change and making β robust to the cohort's uneven tick-position composition. β remains one coefficient (one headline p-value; FDR membership unaffected). Drawdown depth is near-constant within a session, so Gemini's close-skew does not restrict the range of DD observed; the handling targets the dHHI_trade side. A non-open-restricted sensitivity analysis is registered.
- **RQ6.** The frozen-context sample is tick-position-stratified with identical composition across models, and the measurement batch is run off-peak, so the cross-model divergence comparison is like-for-like and the repeated calls are not made at the open, where Gemini's pilot failures were most frequent. Gemini's first-tick availability is a separate quantity (above) and is not folded into Delta_m.

**Gemini snapshot-identifier limitation.** Gemini 3.1 Pro is pinned to the alias `gemini-3.1-pro-preview`. Google's API echoes only this alias in response metadata and exposes no dated, immutable build identifier. Consequently, if Google repoints the alias to a different underlying build, the change is not detectable from API response metadata, and Gemini's snapshot stability cannot be verified from the logs. This is a known data-integrity limitation. The compensating control — model-lifecycle monitoring of the alias — is specified in the Forced-Change / Deprecation Exposure section and is partial (it detects announced changes, not a fully silent repoint). The confirmatory arm's identifier, `gemini-4-argon`, is treated as carrying the same limitation unless the December 2026 verification shows that Google's API returns a dated build for it.

### 3.10 Forced-Change / Deprecation Exposure — Confirmatory Model Set

**Purpose.** The confirmatory window runs 2027-01-04 – 2028-01-03. Some pinned models carry documented or structural exposure to a provider-forced model change inside that window. This section discloses the exposure and pre-specifies the handling.

**Exposure table.** Populated from the deposit-day lifecycle audit (Monitoring mechanism, below) as of the OSF deposit date.

| Model | Provider | Lifecycle status | Retirement floor / change exposure | Inside confirmatory window? | Source |
|---|---|---|---|---|---|
| `claude-sonnet-5-5` | Anthropic | Active | Retirement floor: not sooner than 2027-09-28 | Yes | https://platform.claude.com/docs/en/about-claude/model-deprecations |
| `claude-opus-5-5` | Anthropic | Active | Retirement floor: not sooner than 2027-09-22 | Yes | https://platform.claude.com/docs/en/about-claude/model-deprecations |
| `gpt-6-astra` | OpenAI | `[VERIFY — deposit-day audit]` | `[VERIFY — deposit-day audit]` | `[VERIFY — deposit-day audit]` | `[VERIFY — deposit-day audit]` |
| `grok-4.7` | xAI | `[VERIFY — deposit-day audit]` | `[VERIFY — deposit-day audit]` | `[VERIFY — deposit-day audit]` | `[VERIFY — deposit-day audit]` |
| `gemini-4-argon` | Google | `[VERIFY — deposit-day audit]` | `[VERIFY — deposit-day audit]` | `[VERIFY — deposit-day audit]` | `[VERIFY — deposit-day audit]` |
| DeepSeek v4-pro | DeepSeek | Active | No retirement announced as of audit | No (none published) | https://api-docs.deepseek.com/updates/ |

**Registered fallbacks.** A refreshed arm that fails its December 2026 gates enters Phase B on its Phase A snapshot (`docs/registrations/cohort_refresh_ruling.md` §3). Their exposure:

| Model | Provider | Lifecycle status | Retirement floor / change exposure | Inside confirmatory window? | Source |
|---|---|---|---|---|---|
| `claude-sonnet-4-6` | Anthropic | Active | Retirement floor: not sooner than 2027-02-17 | Yes: 30 sessions into the window | https://platform.claude.com/docs/en/about-claude/model-deprecations |
| `claude-opus-4-6` | Anthropic | Active | Retirement floor: not sooner than 2027-02-05 | Yes: 23 sessions into the window | https://platform.claude.com/docs/en/about-claude/model-deprecations |
| `gemini-3.1-pro-preview` | Google | Active — preview (pre-GA) build | Structural preview-supersession risk; a successor generation has been generally available since 2026-10-13; no dated retirement floor published | Yes — undated, structural | https://ai.google.dev/gemini-api/docs/models/gemini-3.1-pro-preview |
| `gpt-5.4-2026-03-05` | OpenAI | `[VERIFY — deposit-day audit]` | `[VERIFY — deposit-day audit]` | `[VERIFY — deposit-day audit]` | `[VERIFY — deposit-day audit]` |
| `grok-4.20-0309-reasoning` | xAI | `[VERIFY — deposit-day audit]` | `[VERIFY — deposit-day audit]` | `[VERIFY — deposit-day audit]` | `[VERIFY — deposit-day audit]` |

The OpenAI, xAI and Google rows of both tables are filled by the deposit-day audit.

**Anthropic retirement-floor exposure.** `claude-sonnet-5-5` and `claude-opus-5-5` carry documented "not sooner than" retirement floors inside the confirmatory window, 184 and 180 sessions into its 252. These are floors — earliest-possible dates, which may be extended — and Anthropic gives at least 60 days' notice of a retirement. On the page as read on 2026-11-21 the latest floor of any Anthropic model is 2027-11-09, so no current model's floor clears the window's end, and the exposure cannot be removed by snapshot selection. The fallbacks' floors fall 30 and 23 sessions into the window, so a Claude arm that falls back is expected to truncate early.

**Google exposure.** `gemini-4-argon` is a generally available model, not a preview. Google has since released three further Gemini 4 models and describes one of them, Carbon (generally available 2026-11-10), as its strongest. Research found no retirement date for Argon on the pages it read on 2026-11-21; the deposit-day audit records what Google's lifecycle pages state. The fallback, `gemini-3.1-pro-preview`, is a preview build whose successor generation is generally available, and it carries the undated supersession risk this section first registered.

**xAI retired-identifier redirect.** On 2026-05-15 xAI retired a set of model identifiers and continued to answer requests that named them, serving a different model; the deposit-day audit saves its retirement guide. `grok-4.7` is an undated identifier. If it were retired the same way, the pipeline's identity check would catch it only if the response named the served model: the pipeline compares the model named in every response with the configured identifier. Whether xAI's redirect changes that field is not established from this project's record, which contains no call to a redirected identifier. A redirect that echoed the requested identifier would not be detected from response metadata. The control is the lifecycle audit of xAI's retirement notices, which detects an announced retirement and nothing else.

**Pre-specified handling.**
1. *No mid-window migration.* If a pinned model undergoes a provider-forced change during the confirmatory window, the response is truncation, not replacement — the pipeline does not migrate to a successor model. Mid-window migration would itself be the regime change the pinned-snapshot methodology exists to prevent.
2. *Truncation point = the change date.* The affected model's confirmatory series ends there; data after it is exploratory only.
3. Surviving models continue, unaffected.
4. The incident is logged and reported in the paper's limitations.

**Per-RQ degradation.** Per-model RQs (RQ2, RQ3, RQ4, RQ5) degrade gracefully — the affected model's series truncates, the others continue. RQ6 (characterization) is unaffected. RQ1 (cross-model herding) is a cohort-level construct and does not degrade per-model: a mid-window cohort-size reduction changes the set of model pairs the herding statistic is computed over, so RQ1's headline statistic is not directly comparable across a cohort-size change. RQ1's handling of a mid-window cohort reduction is the registered cohort-reduction estimator (`docs/registrations/rq1_cohort_reduction_and_decision_domain.md` §1): the statistic is computed on the pair sets present at each tick, with the null recomputed on them; the headline is then the exposure-weighted mean pair excess of the cohort as observed; and a pair table, a survivor-set excess and a segment table are reported whenever membership changes inside the window. RQ1 remains confirmatory while at least three cohort models remain.

**Monitoring mechanism.** Model-lifecycle status for all cohort providers is established by a **documented deposit-day audit** of each provider's lifecycle and deprecation pages (dated primary pages; a per-slot record of lifecycle status, retirement-floor date, and the three functional tests of general availability — available for production use; publicly billable; no preview, beta or experimental designation in the provider's official model list), ledgered as the deposit-day exposure record, and **re-audited by hand at each monthly data-layer build**, ledgered each time; an audit is additionally triggered by any provider announcement reaching the project (the channel that caught the 2026-09-10 DeepSeek event). *Google identifier coverage:* each audit explicitly covers `gemini-4-argon` and, while it is a registered fallback, `gemini-3.1-pro-preview`, checking Google's model documentation and release notes for (a) a published change to the underlying build an identifier resolves to, and (b) a deprecation or retirement notice. This is the compensating control for the fact that Google's API echoes only the alias and no dated build, so a repoint of the underlying build is not detectable from API response metadata. The control is **partial**: it detects announced changes, not a fully silent, unannounced repoint, and between audits it detects nothing; that residual is disclosed as a limitation. The deposit-day audit populates the exposure table. An **automated weekly monitor** — fetch, snapshot, diff, a ledger-ready entry on change, and a timestamped heartbeat on every run including empty ones — is registered as a December 2026 upgrade; until it lands, the by-hand cadence above is the mechanism of record.

**September pre-read.** This disclosure is a component of the September data-integrity pre-read.

### 3.11 Incorporated registrations

The registrations and amendments below are part of this pre-registration, incorporated by reference at the stated sha256. Each governs in place. Where a registration's own landing instructions call for a restatement in this document or in the Tier texts and none appears, the registration's text is the registered text and this table is its citation. Precedence is unchanged: where a registration's text has been spliced into this document or the Tier texts, the spliced text governs; otherwise the registration does. The table lists every file under `docs/amendments/` and `docs/registrations/` at the deposit commit, by path, with the file's own title and its sha256, and is generated from the repository. A listed file that changes after the deposit changes its hash; that is an amendment and is logged in §5. The sha256 of every deposited file is in `docs/DEPOSIT_MANIFEST.md`, built at the freeze; that includes `v1.json`, which is generated from this document and so cannot be cited in it.

| Path | Title | sha256 |
|---|---|---|
| `docs/amendments/phase_b_boundary_amendment_2026-12-01.md` | Phase B Boundary Amendment — Launch Moves to 2026-12-01 | `c2beffec793e9858eddbbf6ce3b33a6db723721d915dc4d3ea2c72c861e76fbc` |
| `docs/amendments/phase_b_boundary_amendment_2027-01-04.md` | Phase B Boundary Amendment — Launch Moves to 2027-01-04 | `879adb3d804623a17a664cd881cce8cca657de458ed150db3e399cfe83259d22` |
| `docs/amendments/rq1_estimand_amendment.md` | RQ1 Estimand Amendment — Null-Adjusted Excess Concordance | `dd51dc41bce1f01cc161fd03cdb33b8ddf705e903ba7d7026fc04b8e79a3449f` |
| `docs/amendments/v4_component2_rendering_amendment.md` | v4 Component-2 Rendering Amendment — settled cash as the deployable figure | `8e66b28c769856d7bc314afb590c620eb5577f3f2468df5dc2ee028f6888b1fc` |
| `docs/registrations/account_level_fee_allocation.md` | Account-Level Fee Allocation — Registered Rule (Phase B) | `57c03b38868363aadb67be441fd8f31c9935092d003b19f74e30ecfd1b139b1d` |
| `docs/registrations/activity_metrics_scope.md` | Activity-Metric Scope — Inclusive Semantics from the v3 Regime | `33d513fd61df0ad2188d6e0848b5680c815378701442d795a28966d8d5e882df` |
| `docs/registrations/api_call_timeout.md` | API_CALL_TIMEOUT_SECONDS = 300 — Registered Constant, and the Undifferentiated-Failure Principle | `e6173f797e5d83339b8b2f6f5292ea99d1035b5579909886797b8a470c66b895` |
| `docs/registrations/api_configuration_verification.md` | Per-Model API Configuration — Verification Record for the RQ6 Table | `8b0f1cb763f57754d335f99efe66b14d5ec5d10c2f79d6c1ab45e0c9ca46f88b` |
| `docs/registrations/below_venue_minimum.md` | BELOW_VENUE_MINIMUM — Venue Minimum-Order Constraint | `164f6dd77e61867f79e780b0de175d6e0fa855a2100eabb3db09eeb3b13fe706` |
| `docs/registrations/chain3_placeholder_resolutions.md` | Chain 3 — Resolved Texts for the Tier 2 Dated Placeholders | `d9b3a04b321949f425bfe84cee95984f12705d856d8ac79adeaa31b55939bbcd` |
| `docs/registrations/claude_pin_class_ruling.md` | The Two Claude Identifiers — Which Reading Governs, and What Class C Means for Them | `2c51791e91c249185a1433a44ae059722ec6e09eba44840a2d9223ff30e99eef` |
| `docs/registrations/cohort_refresh_ruling.md` | The Confirmatory Cohort — the Registered Refresh, Executed Before Filing | `f6aa5f8c4d132686cb6a2a41891c2f2dad7c608de19cb079aea4edbc1b41e6f2` |
| `docs/registrations/corporate_actions_and_lifecycle_monitor_ruling.md` | Corporate Actions (Partition Control 4, extended) and Lifecycle Monitor (Build-or-Amend) — Rulings | `b31e60e2bbb77f4d4d68b15d948d59375a3304903f72c1652eb4bde8c7a25f0a` |
| `docs/registrations/cutover_reinception_finding_2026-11-04.md` | Cutover finding: the mode flip is not one line | `ee3a8b621e29998650a068367c22fab1342a8c4f21a8bfa00490ccb5603c6a62` |
| `docs/registrations/cutover_surface_sweep_2026-11-05.md` | Cutover surface sweep: one capital, one inception | `b63ffa59c5aab38f9ade6e8c39163ae22af994b51811f692555445b65643fbe6` |
| `docs/registrations/deepseek_fingerprint_event_ruling.md` | DeepSeek's Fingerprint Changed on 2026-11-16 — Ruling Under the Control-Arm Rule | `72324be2dc77436d732ed938b3074a5e9641b4b73d531e10d0d6c1a7a9898ba2` |
| `docs/registrations/deposit_R2_branch_and_measure_resolutions.md` | Deposit Package R-2 — Cash-Branch Sentences, Committed Measures for RQ2 and RQ3, the Collision Rate | `60a6c0c31b0f7f2ed9c25ffa77e975b596880a4ecec70b9bfe0ad5d6468da681` |
| `docs/registrations/dividend_build_rulings.md` | Dividend / Account-Activity Build — Five Rulings (2026-11-14) | `9228bc29042627ceb5f9c6c03fa3afcf452a44dc27f768f75046484dc534d90f` |
| `docs/registrations/eod_stop_record_and_evaluation_ruling.md` | End-of-Day Stops — Record Form, the Administrative Marker, and Where the Stop Rule Is Evaluated | `a1c086cc51829e9c5613d4474a7b8f469d9e09936f2c8b1b6ede793beef66043` |
| `docs/registrations/executor_sizing_floor_ruling.md` | Executor Sizing-Floor Ruling — Unregistered One-Share Floor, Day One of Live-Path Validation | `3d2b9d7b049f9000cc37b15f32e79f36150e621c1ae6bc53931e144833023583` |
| `docs/registrations/gemini_successor_disclosure_ruling.md` | A Generally Available Gemini 4 Model — What It Changes for the Gemini Arm, and the T2.2 Disclosure | `44346494d07b971d47abddba25ea9917102a55ccb75e0ad31d209b6ae3588d19` |
| `docs/registrations/ghost_position_ruling.md` | Ghost-Position Threshold Ruling — Fix A, Reconciliation Tolerance, Orphan Line, Disclosure | `3ecae5a4379e5526f66f57b1da0af43c24299e3f246b7632f5055f153ed21629` |
| `docs/registrations/identity_monitoring_table_v3.md` | Identity-Monitoring Capability — Per-Provider Table (v3, Final Corrected State) | `1ca2f5d625f08062ce1ee9ffd62f58f1ce1f856180020ff4492829377708ed04` |
| `docs/registrations/market_data_window_ruling.md` | The Market Data the Models See — Session-Only Through the Pilot, Daily History Restored Before Phase B | `4dc4f6e870eff19658daa78761f7ae5c02344d0814440ddf59a33bb5380430dd` |
| `docs/registrations/output_budget_equalization_ruling.md` | Output Budgets Were Not Equal — Equalization Before Phase B, Truncation Handling, and the Pilot Disclosure | `ad8b73b03ba92c23236364c84572abfd7fdf178f7d623d934f92eed455937f74` |
| `docs/registrations/paper_epoch_retirement.md` | Paper-epoch state retirement — registered procedure | `edd9bdf62b347e2a5d8aed9a86f353e14eef601801670449118b658e44b8af34` |
| `docs/registrations/price_validity_and_source_ruling.md` | Price Validity Guard and Closing-Valuation Source — Rulings (2026-11-11) | `3fed0a6be69b374ef174a050efc33117605f1ad134a9c85ac5b866d1f7127965` |
| `docs/registrations/r4_notes_gate_a_and_repair.md` | R-4 Notes — Gate A Staging Rulings, the Repair Registration, Cancellation, and the EOD Stop in Gate 4 | `498bbccc5fafc5ac466cdcc714def18127fd037a5d4016637be366d0bf6592bb` |
| `docs/registrations/rossi_review_rulings.md` | External-Review Rulings (2026-09-17) — Staleness, Latency, Cadence Apparatus, Memory Continuity, Reasoning-Text Companion | `83cc4333d18609999dc7da531a1f0ffeecc3e4155b6785e2b59538ec2868ad31` |
| `docs/registrations/rq1_cohort_reduction_and_decision_domain.md` | RQ1 — The Cohort-Reduction Estimator, and a Finding About the Decision Domain | `b564918a0dff4fb95ceb3eb2e99fa4939ea73a72fe2b90d55c890a82645037ef` |
| `docs/registrations/rq6_harness_and_call_input_retention_ruling.md` | RQ6 — The Harness, the Shakeout Run, and Retaining What Each Model Call Was Sent | `e30b4d0f05475fb832341ad69d7f263326ca4e66ac34d48c3d70f33ecb43ccab` |
| `docs/registrations/spike_rulings_parity_wash_barrier.md` | Spike Rulings — Submission-Order Parity, WASH_REJECT_POST_BARRIER, Cross-Book Submission Barrier | `d1048d8faf044452b367512f8b45b3e9c8ca90d9d04f8faeb664cc825be6b6f2` |
| `docs/registrations/tick_admission_guards_ruling.md` | Tick-Admission Guards Under Live Money — Fail-Closed Guards, Uncommitted Fills, and the S1 Count | `94a558c8fda20ac2a8a80b72cd0c9f998053d723c60a0733bb953ba823ff59d4` |
| `docs/registrations/v1_json_binding_ruling.md` | How `v1.json` Is Bound to the Deposit — by the Deposit Manifest | `7c824af0220fb0009ff8a4805377f33cee72bc50048b93a87ba69958d31252c5` |
| `docs/registrations/v4_verification_rule.md` | v4 Composition and Verification Rule — Three Components, Fourth Fails | `610e45efafae3d8e8bcc662cb689f725ecbd34b9aac56103c039899d16f2b8ea` |
| `docs/registrations/weekend_batch_2026-11-07.md` | Weekend Batch — Validator Scope, FILL_OVERRUN, Settled-Cap Clarification, Counterfactual-Record Note | `2ed72976e488669218da8295619d9811eb691ba4819b6bef9f8755e8712fe761` |

---

## 4. Analysis software

The definitions above are implemented in:

- [`src/analytics/research_metrics.py`](../src/analytics/research_metrics.py) — the six RQ metrics + the FDR family driver.
- [`src/analytics/regime_classifier.py`](../src/analytics/regime_classifier.py) — §3.1 regime labeling.
- [`src/analytics/statistical_corrections.py`](../src/analytics/statistical_corrections.py) — §3.2 BH-FDR, §3.3 deflated Sharpe, §3.4 block bootstrap BCa.

Run `python -m src.analytics.research_metrics` to regenerate every metric in this document from the current logs. The living status of each RQ is tracked in [`RESEARCH_QUESTIONS.md`](RESEARCH_QUESTIONS.md).

---

## 5. Amendment log

Append-only. Each entry: date · what changed · why. No edits above this line after the OSF deposit date.

| Date | Change | Rationale |
|------|--------|-----------|
| 2026-05-19 | Initial registration (v1). | Locks design before the live (confirmatory) phase. |
| 2026-05-20 | Reconciled phase dates to one canonical timeline: Phase A (paper) 2026-04-09 → 2026-10-31; Phase B (live) 2026-11-01 → 2027-11-01 (12-month live window). | Aligned `settings.json`, `README.md`, and `v1.json`; the prior draft ended paper on 2026-10-09 with an approximate live window. No change to research questions, metrics, or decision rules. |
| 2026-05-22 | Landed the ratified RQ5/RQ6 specification. **RQ5** → four registered metrics (dropped `num_positions`) plus the pooled drawdown-conditioned concentration-response **headline test** (dHHI_trade ~ DD with model + tick-position fixed effects; L = round(n^(1/3)); one BH-family p-value). **RQ6** → reframed from "non-determinism at temperature 0" to "operational reproducibility of deployed agents" (characterization, not in the FDR family) with the Per-Model API Configuration table inline. Added **§3.9 Phase A data integrity** (shakedown April 9–22 / pilot window opens April 23; Sonnet/Opus state-file commingling; RQ5 derived dependent variable; Gemini availability + per-RQ tick-position handling). | Pre-deposit drafting (the OSF deposit has not occurred). Resolves the items raised by the Task 1 RQ5/Gemini diagnostics. Sources: `docs/RQ5-RQ6-specification.md`, `RQ5-pilot-window-and-Phase-A-data-integrity.md`, `Gemini-selection-bias-characterization-and-per-RQ-handling.md`, `RQ5-RQ6-spec-completion.md`. |
| 2026-10-05 | **Phase B boundary moved to 2026-12-01** (hub decision 2026-09-30, pre-deposit; ledger operational_events.2026-10[phase_b_boundary_moved_to_2026_12_01], fb41977f). Phase A (paper) now 2026-04-09 → 2026-11-30 (~7-month pilot, November = broker-paper venue validation); Phase B (live) 2026-12-01 → 2027-12-01 (12-month confirmatory); planned OSF deposit before 2026-12-01 (mid-November). Live capital corrected from $1K to $2,000 per book across the five-book live cohort ($10,000 registered base; DeepSeek exploratory-only, paper-only, hub-ruled 2026-09-11, ledger `live_cohort_composition_ruled`). §3.10 Anthropic floor sentence restated with a re-audit caveat. | Oct-1 cutover floor unmet; Research fallback S2 (shorten within the validation floor, then move the boundary, never compress the build). Schedule is recoverable; a defective confirmatory launch is not. No change to research questions, metrics or decision rules. |
| 2026-11-17 | Pre-deposit consolidation: the model list names DeepSeek v4-pro; the per-model API-configuration table states each pinned identifier with its pin class; RQ6's K = 10 and M = 30; the RQ3 closure rule and the closed-trade definition follow the committed measures; determinism at temperature 0 is no longer asserted; the two block-length conventions are stated; the Gemini failure-mode paragraph is restated on the record (quota failures separated from deadline and timeout failures; the open-bell attribution withdrawn). | Placeholders resolved and statements corrected against the committed record, before the deposit. |
| 2026-11-18 | The benchmark is total return for Phase B with pay-date reinvestment, price-only for Phase A; lifecycle monitoring is a deposit-day audit re-run by hand at each monthly build; RQ1's cohort-reduction estimator is registered; RQ1's decision domain includes long positions carried into the tick, with the statistic on the domain as first registered kept as a companion; the pin-class legend is corrected for the two Anthropic identifiers. | Pilot-informed corrections and resolved placeholders, all before the deposit and before any confirmatory tick. |
| 2026-11-19 | §3.11 added: registrations and amendments incorporated by reference at stated hashes. | Binds the deposit to the registrations it relies on. |
| 2026-11-19 | §3.8 corrected: raw response text was retained only for failed calls, and is retained for every call from the output-budget boundary. §3.9 gains the output-truncation disclosure: 112 pilot responses from two arms were cut at a 4096-token budget and recorded as successes. | Found 2026-11-18 while verifying a statement that budgets were equal. Budgets are equalized before the first confirmatory tick (Tier 1, T1.4). |
| 2026-11-19 | The four configuration columns of the Per-Model API Configuration table are filled from the verification record; the Gemini current rate in §3.9 is re-confirmed on the venue record. | Two of the document's own pre-deposit dependencies, discharged before the deposit. |
| 2026-11-19 | RQ6: the shakeout run moves to before the first confirmatory-window run; the sample is drawn from decision points whose call inputs were retained, from the output-budget boundary; the probe script is stated not to be the registered harness. §3.8 states prompt and image retention. The information-set definition notes the chart image that five models receive. The temperature-behavior cells filled earlier the same day are corrected to the O-2 result. | The registered RQ6 design could not have been run: no prompt was logged and no harness existed. Found 2026-11-19, together with a chart image that no registered text had mentioned. |
| 2026-11-19 | Three sentences that still named open-bell congestion (RQ5 inference; §3.9 handling for RQ1 and RQ6) are reworded to describe tick position. | The open-bell attribution was withdrawn on 2026-11-17; these restatements had not followed it. |
| 2026-11-20 | §3.9 gains the market-data disclosure: from 2026-04-09 every trading tick inside a session was given one session of intraday bars, under headings that name 1-day, 5-day and 30-day windows. | Found 2026-11-20 from a production render of the chart image; dated from commit history on 2026-11-21. |
| 2026-11-21 | Daily price history is restored to the model inputs from the boundary the ledger records as `daily_history_restoration`, so that the prompt's column headings are true as written; no prompt string changes. Registered as an input-frame boundary, conditional on a validation gate read at the Go/No-Go, with the session-only frame as the stated alternative. RQ6's eligible pool is limited to the confirmatory input frame. | The labels had been false since 2026-04-09 (hub decision, 2026-11-21). Registered before any confirmatory tick; no pilot tick inside a session ran on the restored frame. |
| 2026-11-21 | **The registered cohort refresh is executed before filing, and the Phase B boundary moves to 2027-01-04** (hub decision 2026-11-21, pre-deposit). The confirmatory cohort is each arm's newest generally available own-tier flagship as of 2026-10-26: Claude Sonnet 5.5, Claude Opus 5.5, GPT-6 Astra, Grok 4.7, Gemini 4 Argon. The Phase A snapshots are the registered fallbacks. Phase A runs to 2026-12-31 and December 2026 is the validation month; the window is 2027-01-04 to 2028-01-03. The amendment of 2026-11-08 that pinned the deployed snapshots is superseded. | The refresh was the registered rule and had been missed on 2026-10-26. Under the deployed cohort both Claude arms carried retirement floors 45 and 52 sessions into the window. No confirmatory data existed. `docs/registrations/cohort_refresh_ruling.md`; `docs/amendments/phase_b_boundary_amendment_2027-01-04.md`. |
| 2026-11-21 | The Per-Model API Configuration table gains the confirmatory cohort, with reasoning on for all five arms at each provider's documented default level; the pilot cohort's verified table is kept for the fallbacks. §3.10 is rewritten for the confirmatory cohort and its fallbacks. | The registered reasoning rule is unchanged: provider-standard effort. No refresh target can disable reasoning. Cells marked for verification are filled from the December 2026 verification before the freeze. |

---

*This is a personal research experiment. Not financial advice. Pre-registered on 2026-05-19; methodology locked.*
