# RQ1 — The Cohort-Reduction Estimator, and a Finding About the Decision Domain

- **Artifact:** `docs/registrations/rq1_cohort_reduction_and_decision_domain.md` — governing text for §1 and §4 on landing. §3 was ratified by the hub on 2026-11-18 with one addition (the explicit-row companion), conditional on Operations reproducing its table from `compute_rq1`. **The condition was met on 2026-11-20 and §3 governs.** Zero markers.
- **Rev. 3, 2026-11-20.** Replaces `9340aa49…` (18,451 B). Records the reproduction. Operations' figures on the v3 window (300 permutations, seed 11): 402 observations and +0.0187 on the domain as first registered; 6,788 and +0.0164 on the carried-holdings domain. With records cut at the output budget excluded (`output_budget_equalization_ruling.md` §3): 340 and +0.0149; 6,567 and +0.0169; survivor set 1,967 and +0.0178. The differences from §3's table are in the third decimal and come from the permutation draws. Nothing else changes.
- **Rev. 2, 2026-11-18 (evening).** Replaces `dffe388d…` (16,548 B). Changes are confined to §3: the ratification and its condition, the companion sentence in the registered text, and the reason for it. §1, §2, §4, §5 and §6 are unchanged.
- **Ruled:** 2026-11-18 (Research). Census #36 and #38, the last two placeholders in the Tier 1 and Tier 2 payloads. Code read at origin `294857a`; every figure below is from the decision logs at that tree, computed by `rq1_domain_pilot.py` (sha256 `707dc36cf6b5502c…`, delivered with this file, 300 permutations, seed 11). The figures are pilot and validation data. They are exploratory and bind nothing.

## 0. Summary

1. **The cohort-reduction estimator is specified exactly (§1).** The registered statistic is already computed on whatever pairs are present at each tick. What was missing is the membership rule, the interpretation under changing membership, the companions that separate a composition effect from a time effect, and the bootstrap's stratification.
2. **The estimator does not rescue RQ1 as registered (§2).** Piloting it showed that under the registered decision domain two-thirds of RQ1's observations are the one within-vendor pair, and the pairs among the models that would survive the probable loss have almost none. Losing both Claude arms would leave RQ1 with nothing to compute.
3. **The cause is the decision domain, and it has a principled fix (§3).** The ruled-on set is read from explicit rows, and whether a model writes explicit HOLD rows is output style. The prompt defines an empty list as holding. Counting a carried holding with no listed action as HOLD makes all ten pairs estimable with near-equal weight.

## 1. The cohort-reduction estimator (registered)

**Notation.** For a shared-input tick *t*, **M(t)** is the set of confirmatory-cohort models with an estimable decision record at *t*. **P(t)** is the set of pairs from M(t) that share at least three tickers in the registered decision domain. **c(p, t)** is pair *p*'s action concordance at *t*.

**Membership.**

1. A model is in M(t) when it is in the confirmatory cohort at *t*, its call succeeded, and its window is estimable under the gates.
2. A forced change truncates: the model leaves M at the last tick before the change (retirement, an identity event, a gate failure that makes a window non-estimable). Truncate, never migrate. No model enters the confirmatory cohort inside the window; a replacement runs as an exploratory arm.
3. DeepSeek is exploratory-only and is never in M.

**The statistic is unchanged.** Observed concordance is the mean of c(p, t) over all N pair-tick observations, N = Σ_t |P(t)|. The null shuffles each model's action vector within each tick, over the models in M(t), and the grand mean is recomputed over the same observations. Excess = observed − null mean. This is the registered estimand, and it is what "the null recomputed for the reduced pair set" means: the null is always built from the pairs actually present.

**Why the test stays valid when membership changes.** The shuffle generates the null distribution conditional on each tick's present set and each model's action composition. Membership is set by provider retirement, API availability and the gates, none of which depends on which tickers two models agree on. So the permutation p is valid for any membership path. No confirmatory observation is discarded.

**What changes is the weighting, and it is stated.** The headline decomposes exactly:

> Excess = Σ_p (n_p / N) · E_p

where n_p is pair *p*'s observation count and E_p its own excess, with every pair's null taken from the same permutation draws so the table sums to the headline (checked on pilot data to 1e-16). Under a constant cohort the weights are near-equal. After a loss, surviving pairs gain weight. The headline is then the exposure-weighted mean pair excess of the cohort as observed, and is described that way.

**Mandatory companions whenever membership changes inside the window** (outside the FDR family, like the downsampled companion):

1. **The pair table** — n_p, observed, null and excess for every pair.
2. **The survivor-set excess** — the same statistic restricted to pairs among models present for the whole window, over the whole window, with its own permutation p and interval. Its composition is constant.
3. **The segment table** — for each constant-membership segment, the excess on that segment's full pair set and on the survivor pairs. Comparing all pairs with survivor pairs inside one segment shows the composition effect; comparing survivor pairs across segments shows the time effect. The two are never read off the headline.

**The family member and the decision rule are unchanged.** The BH-FDR member is the headline's permutation p; "Resolved-converge" and "Resolved-null" keep their registered definitions. A result under changed membership is reported as convergence in the cohort as observed, with the survivor-set result beside it.

**Interval.** The registered moving-block BCa interval on the excess, 5-day blocks, with the trading day as the resampling unit (a resampled day carries all its ticks and their pair sets) and the null recomputed in each replicate. **Blocks are drawn within constant-membership segments**, each segment keeping its own length, so every replicate has the data's membership path. A segment shorter than two blocks is carried intact, and that is disclosed.

**Minimum cohort.** RQ1 remains confirmatory while at least three cohort models remain. With two, a single pair cannot distinguish a cohort property from that pair's idiosyncrasy; the remaining window is reported for RQ1 as exploratory. The registered data requirement (≥ 200 pair-tick observations) applies to the confirmatory window as realized.

## 2. Finding — under the registered domain, RQ1 is mostly one pair

The registered operationalization computes each pair's concordance "over the tickers **both** ruled on", read from `raw_decisions`. The decision prompt makes HOLD rows optional (`src/prompt_builder.py:555–556` calls "An empty list (or all HOLDs)" a valid response). The models use that freedom differently:

| Model | Decisions listed per tick, Aug 3 – Oct 22 | What they are |
|---|--:|---|
| Claude Sonnet, Claude Opus | 6.8, 7.2 | almost all explicit HOLDs on holdings |
| GPT-5.4 | 3.8 | mostly explicit HOLDs |
| Gemini, Grok | 1.7, 1.5 | trades only; 12 and 2 HOLD rows in the whole window |

Two models that list only trades rarely share three listed tickers with anyone. The observation set follows:

| Window (five-model cohort) | Pair-tick observations | Sonnet–Opus | Claude–GPT (two pairs) | All seven other pairs |
|---|--:|--:|--:|--:|
| 2026-08-03 to 10-22 (v3, paper) | 402 | 267 (66.4%) | 124 (30.8%) | 11 (2.7%) |
| 2026-11-06 to 11-18 (v4, venue) | 120 | 49 (40.8%) | 63 (52.5%) | 8 (6.7%) |

**Three consequences.**

1. **The primary "cross-model" statistic is, in observation count, mostly the one within-vendor pair.** In the v3 window that pair's excess (+0.025) is five to ten times the Claude–GPT pairs' (+0.003, +0.005), so the headline (+0.019) is close to a within-vendor number.
2. **Who is in the statistic is decided by output style.** A model enters by writing HOLD rows. That is a formatting habit, not a trading decision.
3. **The probable loss ends RQ1.** With both Claude arms truncated at mid-window, the survivor pairs (GPT, Gemini, Grok) have **2 observations** in the v3 window and **3** in the validation window. The Anthropic 4.6 retirement floors sit about two months into Phase B. On the registered domain, RQ1's confirmatory window would in effect be those two months.

No published figure is wrong. The June and July pilot figures were computed as registered. What was never reported is which pairs they were computed on.

## 3. Ruling — the decision domain (ratified 2026-11-18, conditional on reproduction)

**Ruled: a model has ruled on a ticker at a tick when it lists an action for it, or carries a long position in it into the tick.** A carried position with no listed action is a HOLD. This is what the prompt already says an omission means.

**Registered text (replaces the ruled-on clause in the RQ1 Operationalization, `docs/PRE_REGISTRATION.md:61`):**

> A model's decision domain at a tick is every ticker for which it lists a BUY, SELL or HOLD in `raw_decisions`, plus every long position it carried into the tick; a carried position with no listed action is a HOLD, since the prompt defines an omitted position as held. SHORT and COVER rows, short holdings, and dust holdings (below $1 at the tick's mark) are outside the domain, as registered. Concordance for a pair is computed over the tickers in both domains (≥ 3 shared). The weight-correlation signal stays on explicitly listed rows, which state a `target_weight`; a carried position with no listed action states none, and none is imputed. The headline is computed on this domain; the same computation on the domain as first registered (explicitly listed rows only) is reported beside it as a companion, outside the FDR family.

**Why this and not something wider.** For a position, HOLD is a real choice against SELL, and the model saw the position in its state. For a ticker the model neither holds nor mentions, "no action" cannot be told apart from "not considered", so those cells stay out. The universe-wide alternative would fill every vector with shared inaction and bury the selection signal.

**What it does, on the same data** (exploratory):

| | Registered domain | Carried-holdings domain |
|---|---|---|
| v3 window: observations / pairs estimable | 402 / 3 with n > 5 | 6,788 / all 10, each 8–11% |
| v3 window: headline excess (p) | +0.019 (0.003) | +0.017 (0.003) |
| v3 window: pairwise excess range | +0.003 to +0.025 on the three pairs with n > 5 | +0.011 to +0.027 across ten |
| v3 window: Sonnet–Opus excess, rank | +0.025, highest of those three | +0.020, 2nd of 10 |
| v3 window, both Claude arms lost at mid-window: survivor-set | 2 observations | 1,967 observations, +0.018 (0.003) |
| validation window: observations | 120 | 1,048 |
| validation window: headline excess (p) | +0.079 (0.003) | +0.056 (0.003) |

The headline barely moves. What changes is that it becomes a ten-pair statistic, the within-vendor pair stops dominating, and §1's estimator has survivors to estimate.

**The explicit-row companion (hub ruling, 2026-11-18).** The statistic on the domain as first registered is kept and reported with its own null, excess and p every time the headline is, outside the FDR family. Two reasons. First, it shows the domain was not chosen for its answer: a reader can see both. Second, the carried domain is mostly inaction. In the v3 window, the share of compared cells in which at least one of the two models lists a non-HOLD action is 3.6% to 17.7% by pair, so 82% to 96% of compared cells are HOLD against HOLD, and the observed level (0.907) is mostly persistence. The excess is net of that, because the shuffle keeps each model's HOLD share. The companion is no cleaner on this point: on the three pairs that dominate it, the same share is 6.5% to 8.0%. It answers the first concern, not the second.

**The p values in the table are at the floor of the permutation count** (1/301 at 300 permutations). The hub's independent run at 100 permutations gives the carried-domain headline as +0.0163, p = 0.0099, which is its floor (1/101).

**Conditions before this governs.**

1. **Operations reproduces the table** from a committed implementation in `compute_rq1`, not from Research's script (pilot-first; the script is the specification to check against).
2. **It is an output-version event for Phase A's RQ1 figures.** They are recomputed under the new domain and dual-published where they move. The June and July figures in `rq1_estimand_amendment.md` stay as the record of the estimand's rationale, labelled with the domain they used.
3. **Analysis code only.** No order path, no prompt, no S1 cost.

**If Operations' reproduction misses Saturday 2026-11-21** (hub ruling): the deposit registers §1, discloses §2 with its table, and registers this §3 text as an amendment to be fixed before the first confirmatory tick on 2026-12-01. The deposit must not describe RQ1 as a cross-model statistic over ten pairs while it is computed on three. The disclosure, as a bullet after the RQ1 Operationalization:

> **Decision-domain disclosure (2026-11-18).** Under this operationalization a model enters a pair only on tickers it lists explicitly, and the prompt makes HOLD rows optional. In the pilot window 2026-08-03 to 2026-10-22, 267 of 402 pair-tick observations (66.4%) were the one within-vendor pair, and seven of the ten pairs had 11 observations between them (`docs/registrations/rq1_cohort_reduction_and_decision_domain.md` §2). An amendment that counts a carried long position with no listed action as a HOLD (§3 of that file) is to be fixed before the first confirmatory tick on 2026-12-01. Until it is, RQ1 is a statistic over the pairs that list overlapping tickers, and is not described as a ten-pair statistic.

## 4. Within-vendor decomposition — basis (registered; exploratory)

**Ruled: null-adjusted pairwise excesses, over a common window.** The rank of the Sonnet–Opus pair is taken among the pairwise excesses E_p, never among raw concordances: each pair has its own null, because each pair's action compositions differ, and a raw comparison would credit composition overlap to vendor. The comparison uses only ticks at which the within-vendor pair exists, so within-vendor and cross-vendor pairs are measured on the same days. It remains a characterization outside the FDR family, defined only while both Claude arms are in the cohort. With five confirmatory models the rank ceiling is 1 in 10.

One caution from §2: on the registered domain this decomposition compares one well-observed pair with two. It is meaningful only on a domain where the cross-vendor pairs are estimable.

## 5. Resolved texts

The exact anchors are in the companion splice file (not committed). The first two clear the placeholders. The third is a restatement that must change in the same landing: `docs/PRE_REGISTRATION.md`, "Per-RQ degradation", still says RQ1's handling of a cohort reduction is an open item and that no estimator is claimed.

**#36 — Tier 1, "Segmentation and gating":**

> handled by the pre-registered cohort-reduction estimator (`docs/registrations/rq1_cohort_reduction_and_decision_domain.md` §1): RQ1 is computed on the pair sets present at each tick, with the null recomputed on them and a survivor-set companion reported whenever membership changes.

**#38 — Tier 2, RQ1 entry:**

> Refinements, registered (`docs/registrations/rq1_cohort_reduction_and_decision_domain.md`): the cohort-reduction estimator on the null-adjusted basis — the statistic is computed on the pair sets present at each tick, the null is recomputed on them, the headline decomposes exactly into pair-tick-weighted pairwise excesses, and a pair table, a survivor-set companion and a segment table are reported whenever cohort membership changes inside the window (§1); the within-vendor decomposition is on null-adjusted pairwise excesses over a common window, exploratory (§4).

**`PRE_REGISTRATION.md`, "Per-RQ degradation"** (replaces the paragraph's last two sentences):

> RQ1's handling of a mid-window cohort reduction is the registered cohort-reduction estimator (`docs/registrations/rq1_cohort_reduction_and_decision_domain.md` §1): the statistic is computed on the pair sets present at each tick, with the null recomputed on them; the headline is then the exposure-weighted mean pair excess of the cohort as observed; and a pair table, a survivor-set excess and a segment table are reported whenever membership changes inside the window. RQ1 remains confirmatory while at least three cohort models remain.

**If §3 is ratified, two more** (given in the splice file as a conditional set): the ruled-on clause of the RQ1 Operationalization takes §3's registered text, and the Decision-unit row of the definitions table gains one sentence saying that for RQ1 a carried long position with no listed action is a HOLD.

## 6. Implementation gaps this exposed

1. **The interval in code is not the registered one.** `compute_rq1` bootstraps the observed concordance over pair-tick observations in insertion order (`ci_action_concordance`). The registered interval is on the excess, over 5-day blocks of trading days, with the null recomputed per replicate. §1's stratification is specified against the registered interval, which is not yet built.
2. **No pair table exists in the output.** §1 requires it.
3. **`_ACTION_CODE` silently drops SHORT and COVER rows**, which is the registered exclusion; the dust exclusion of `ghost_position_ruling.md` §⑦ is not implemented in `compute_rq1`.

All three are analysis code, due before the first confirmatory computation.

## Provenance

- 2026-08-03: the estimand amendment listed the cohort-reduction estimator and the within-vendor basis as open items.
- 2026-11-14: the deposit census assigned #36 and #38 to Research for 2026-11-18, with a fallback.
- 2026-11-18: estimator specified. Piloting it on the v3 window and the validation window showed the observation set is dominated by the within-vendor pair and that survivor pairs are not estimable; the cause traced to explicit-row domains and the prompt's optional HOLD; the carried-holdings domain piloted on the same data; both ruled as above.
- 2026-11-18 (later): added the weight-correlation sentence to §3, the fallback disclosure text, and the "Per-RQ degradation" restatement to §5.
- 2026-11-18 (evening): the hub reproduced the pilot independently on origin's data and ratified §3, conditional on Operations' reproduction from `compute_rq1` by 2026-11-21, adding the explicit-row statistic as a companion outside the FDR family. Rev. 2 records it.
- 2026-11-20 (rev. 3): Operations reproduced the table from `compute_rq1`; the hub declared the domain correction the deposit state.
