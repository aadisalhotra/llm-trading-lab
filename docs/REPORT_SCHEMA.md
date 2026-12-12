# Monthly Report Data-Layer Schema (FIXED)

**Status:** canonical target for the monthly `data_layer.json`. `schema_version: 1.0`.
First record: `reports/monthly/2026-05/data_layer.json` (back-filled by
`scripts/backfill_may_data_layer.py`). **Uncommitted** pending sign-off.

## Why this exists

The quarterly report aggregates three monthly `data_layer.json` files by a
**mechanical diff** that assumes every month carries the **same fields**,
populated or explicitly `null` (populate-or-null) — never added/dropped per
month. This file is the fixed target every month must match.

**Field names are the layer's existing names** (canonical). The one rename
adopted at schema close: `leaderboard[].cumulative_return → cumulative_return_inception`.

Four-tier model **data-confidence taxonomy** (`leaderboard[].data_confidence`,
`profiles[].status`, RQ2/RQ3 per-model `trust_flag`):

| Tier (leaderboard/RQ) | profiles.status | Meaning | May models |
|---|---|---|---|
| `estimable` | `estimable_primary` | Clean book; primary figures. | GPT, Grok |
| `exploratory_completeness` | `performance_only` | Estimable but missingness-limited. | Gemini |
| `exploratory_model_splice` | `provisional_model_splice` | Two snapshots blended. | DeepSeek |
| `non_estimable_corrupt_book` | `non_estimable` | Book corrupt; decision metrics suppressed. | Sonnet, Opus |

> Grok/Gemini are `estimable` for the **point return** but `raw_basis_sensitive`
> for **daily-risk** (Sharpe/vol/DD) — see `performance[].risk_basis` and
> `gate_scope_refinement`.

---

## 1. `report_meta`

| Field | Rule | Notes |
|---|---|---|
| `schema_version` | populate | `"1.0"`. |
| `period`, `period_label`, `regime`, `phase`, `prompt_version`(+`_note`) | populate | |
| `pilot_exploratory` | populate | |
| `data_window` | populate | `{calendar_month{...}, inception_anchor{inception_date, inception_capital_usd, note}}`. |
| `risk_free_rate` | populate | **Object** `{value: 0.0368, as_of: "2026-04-09"}` (inception-pinned; not a bare scalar). |
| `risk_free_rate_note`, `methodology_notes.risk_free_rate` | populate | As-of 2026-04-09. (Exact FRED 4/9 confirm = separate erratum check.) |
| `pinned_snapshots[model]` | populate | `{display_name, provider, configured_model, cohort, may_snapshots[], snapshot_stable}`. `may_snapshots[]` = list of `{snapshot_id, first_date, last_date, n_success}` — multi-snapshot models carry **distinct entries** (DeepSeek: `v4-flash` 2026-04-24→2026-05-21, `v4-pro` 2026-05-21→2026-05-29). |
| `spy_benchmark` | populate | `{ticker, inception_anchor_date, inception_value, month_end_value, cumulative_return_since_inception, monthly_return, descriptive_sharpe: 6.11, note}`. |
| `regime_summary`, `source_commit`, `generated_at_utc`, `generator`, `bootstrap_config`, `methodology_notes` | populate | |
| `prompt_version_stamps` | populate (from **July 2026**) | `{records, stamped, counts{version: n}, note}` — the per-record stamp-count verification behind the derived regime label (July: 1638/1638 v3). Month-gated. |
| `data_window.calendar_month.market_regime` | populate (from **July 2026**) | `{dominant, counts{label: days}, trading_days_classified, source}` — the month's regime classification from the frozen-cache classifier (July: range_bound, all trading days). Month-gated. |
| `provenance` | populate | `{generated_at_commit, integrity_refs, note}`. `generated_at_commit` = HEAD at build (build-time). |
| `source_commit` (release gate) | populate | **MANDATORY RELEASE GATE.** Emitted `null` by the builder (it cannot know, pre-commit, the commit that reproduces the report). After the data layer commits, reconcile: `HASH=$(git log -1 --format=%H -- reports/monthly/<MONTH>/data_layer.json)` → write `HASH` into `report_meta.source_commit`, then commit. A published monthly layer with a `null` `source_commit` is a release-gate failure. |

## 2. `leaderboard[]` (6 models + `spy_benchmark` row)

| Field | Rule | Notes |
|---|---|---|
| `model`, `rank` | populate | SPY `rank: null` (benchmark, not ranked). |
| `monthly_return` | populate | (existing name; not renamed). |
| `cumulative_return_inception` | populate | Inception-anchored continuity (← renamed from `cumulative_return`). |
| `cumulative_return_clean` | populate | `{value, source: raw\|defab\|not_estimable\|benchmark, confidence, model_spliced}`. GPT raw 0.0766 · DeepSeek raw 0.0586 `model_spliced:true` · Gemini defab 0.0494 · Grok defab 0.0459 · Sonnet/Opus `value:null` not_estimable · SPY 0.0637 benchmark. |
| `spy_relative_alpha` | populate | (existing name). SPY `0.0`. |
| `data_confidence` | populate | Four-tier value; SPY `"benchmark"`. |

## 3. `performance[]` (6 models + `spy_benchmark` row)

| Field | Rule | Notes |
|---|---|---|
| `monthly_return`, `volatility`, `max_drawdown`, `sharpe`, `trade_count`, `win_rate`, `turnover`, `avg_hold_days` | populate or null | **Unchanged at back-fill** (additive only). `max_drawdown` is EOD, May-confined. |
| `risk_basis` | populate | `raw` (GPT) · `raw_basis_sensitive` (Grok, Gemini) · `spliced` (DeepSeek) · `non_estimable` (Sonnet, Opus) · `benchmark` (SPY). |
| `spy_benchmark` row | populate | `sharpe: 6.11` = the descriptive Sharpe (also in `report_meta.spy_benchmark.descriptive_sharpe`); trade/turnover/hold fields `null` (passive). |

## 4. `charts`

| Field | Rule | Notes |
|---|---|---|
| `equity_curve` `{anchor, series, caption}` | populate | Series incl. `spy_benchmark`. **Re-anchored (Phase-A convention):** `anchor` is `{clean_window_start, clean_window_base_date, index_base, excluded_window, note}`; the displayed curve starts at `clean_window_start` (read from the ledger) and indexes off the `clean_window_base_date` close — the 4/9–4/22 launch/shakedown window is excluded, consistent with `cumulative_return_clean`. The inception-anchored cumulative return is unchanged (`leaderboard.cumulative_return_inception`). `caption` is the verbatim chart disclosure. |
| `equity_curve_carries_shakedown_fabrication` | populate | `false` — re-anchored curves never span the shakedown window. Retained as a standing invariant: a `true` value is a regression and halts the builder (`_self_validate`). |
| `underwater` `{anchor, series}` | populate | |
| `correlation_matrix` | populate | `{models, action_concordance, weight_correlation, n_shared_ticks, methodology_ref}`. `n_shared_ticks` (existing name) = per-pair shared-tick count. |

## 5. `cross_model_behavioral`

| Field | Rule | Notes |
|---|---|---|
| `rq1` | populate | `{primary: {status:"not_estimable", reason:"single_pair_cohort", deferred_to:"phase_b"}, exploratory_pairwise: {<numeric concordance block>, reasons: {gemini:"completeness", deepseek:"model_splice", claude:"corrupt_book", claude_opus:"corrupt_book"}}}`. The numeric concordance scalar lives at `rq1.exploratory_pairwise.observed_action_concordance`. |
| `cross_model_episode_register` | populate | Cohort-wide behavioral episodes; **`[]`** for May (none formally on record; the 2026-05-26 systemic outage lives under `data_integrity.incidents`). |
| `per_model_trade_activity`, `per_model_reversal_churn_rate`, `definition_refs`, `window`, `pilot_exploratory` | populate | |
| `short_activity` | populate (from **July 2026**) | v3/shorting-regime addition (month-gated; May/June grandfathered without it). `{per_model{short_opens, covers, n_short_executions, short_decision_share, n_closed_shorts, short_realized_pnl, short_hit_rate, short_wins, short_losses, avg/max_short_exposure_pct, avg/max_utilization_vs_cap, short_cap_pct, mean/max_eod_gross_exposure_pct, mean/min_eod_net_exposure_pct, mean_eod_gross_hhi}, open_at_month_end{model: [{ticker, shares, weight, gross_weight, unrealized_pl_pct}]}, last_short_activity_date{model: date\|null}, window, pilot_exploratory, regime_ref, canonical_definition_ref, definition_notes}`. Fixed per-model field set — zero-activity models emit zeros/nulls/empty lists. `open_at_month_end` reads the month's last EOD `portfolio_after` snapshot (the frozen state record). Source: `src/analytics/short_metrics.py` + `portfolio_after` exposure snapshots. **`notable_short_fills`** (optional, hub-designated per month): `{designation, selection, source, fills[{model, date, timestamp, ticker, side, shares, fill_price, notional, order_id, target_weight_after, summary}]}` — a registered surgical merge (like hub-approved profile text), materialized from the decision-log execution records by `scripts/populate_notable_short_fills.py` (mechanical selection rule per month; source-checked against the block's own certified aggregates; never transcribed from report prose). July 2026: Gemini's four largest short-side COVER fills by dollar value. |

## 6. `profiles[]` (per model)

**Interpretive-shape normalization (ruled 2026-07-31).** Two interpretive
shapes exist in committed layers: May's `strengths[]`/`weaknesses[]` bullet
arrays, and June's `evidence`/`read`/`note` strings. **June's shape is
canonical from 2026-06 onward; May is grandfathered.** Rationale: the June
shape separates mechanically checkable facts (`evidence` — a dense
metric-grounded string) from interpretation (`read`) and status
meta-explanation (`note`), which is the epistemic structure the reports
actually use; May's committed layer is frozen and pinned byte-for-byte by the
reproduce-May regression, so it cannot be migrated.

- **From July 2026** every profile carries **all seven** interpretive keys
  populate-or-null: `style_tag`, `risk_posture_tag`, `strengths` (legacy,
  `null`), `weaknesses` (legacy, `null`), `evidence`, `read`, `note`. The
  builder emits them `null`; `evidence`/`read` (and the tags) are authored in
  the Reports chat for estimable / performance-shown models and are **forced
  `null` for `non_estimable`** (book-derived claims, uncertifiable on a
  phantom book); `note` survives suppression — it explains it.
- **May 2026 (grandfathered):** `strengths[]`/`weaknesses[]` populated for
  estimable models; `evidence`/`read`/`note` **absent** (predate the shape).
- **June 2026 (grandfathered as committed):** the new keys appear only where
  authored (`evidence`+`read` on gpt; `evidence` on gemini/grok/deepseek;
  `note` on claude/claude_opus) — absent ≠ null on the rest. Normalization is
  enforced (builder + `_schema_validate`) from the July build.
- **Quarterly aggregator rule:** treat a key absent in a grandfathered month
  as `null` — the union of keys across months is the canonical field set.

| Field | Rule | Notes |
|---|---|---|
| `model`, `display_name`, `cohort` | populate | |
| `status` | populate | Four-tier (`estimable_primary` / `performance_only` / `provisional_model_splice` / `non_estimable`). |
| `decision_completeness` | populate | `api_success / records`; Gemini 0.5681. |
| `style_tag`, `risk_posture_tag` | nullable | Authored in Reports chat. `risk_posture_tag` is a **retained schema field** but populate-or-null: non-null for estimable / performance-shown models, `null` for `non_estimable_corrupt_book` models (a book-derived deployment/cash claim is uncertifiable on a phantom book). The field surviving ≠ populated for all. |
| `strengths`, `weaknesses` | nullable (legacy) | May's interpretive shape — populated in May only; `null` from June onward (retained schema fields). |
| `evidence`, `read`, `note` | nullable (canonical from 2026-06) | `evidence` = metric-grounded factual string; `read` = interpretation; `note` = status meta-explanation (survives non-estimable suppression). Absent in May (grandfathered); partial in June (as committed); required populate-or-null from July. |
| `evidence_metrics` | populate or null | **Sonnet/Opus:** `rq2_disposition_difference`/`rq3_confidence_outcome_corr` = `null` (not published). DeepSeek RQ values retained but flagged exploratory via `status`. |
| `notable_events` | populate | Objective extraction; empty arrays where none. |
| ~~`data_caveat`~~ | **dropped** | Subsumed by `status`. |

## 7. `methodology_data_integrity_rq`

### `data_integrity`
`incidents[]`, `per_model_failure_rate`, `missing_tick_count`,
`missing_ticks_by_date`, `healthy_ticks_per_day_modal`, `notes` — all populate.

**Incidents sourcing (from July 2026):** `incidents[]` is the ledger's
`operational_events[<month>]` carried **verbatim** (in-situ verification blocks
included); `[]` when the month has none. May/June carry the frozen May-era list
(grandfathered as committed).

**`completeness_segmentation` (from July 2026):** populate-or-empty `{}`. For
each single-model operational event with an `effective` boundary date, the
builder computes `{model, boundary_effective, pre_fix{window,records,api_success,completeness},
post_fix{...}, ledger_ref, note}`. The inclusion gate stays whole-month (no
retroactive repair); the segmentation is the documented regime point (first
instance: `gemini_budget_equalization`, effective 2026-07-28).

### `known_caveats`
- `state_integrity`: `bugs[]` (`launch_day_clobber` 2026-04-09 fix d2e862ca all six; `cross_model_commingling` 2026-04-10/21 fix cacd8058 Sonnet+Opus); `per_model_fabrication{count,gross_usd}`; `audit{runs,clean_after,clean_runs,anomalies}`; `persistence{stock_persists_for, carried_forward, scope, consequence}`; `clean_window_figures_source{model: raw\|defab\|not_estimable}`.
- `model_identity.deepseek_model_splice`: `{alias, transitions[{date,to,note}], off_spec_window, detection, performance_status, decision_based_status}`.
- `model_identity.deepseek_v4_ga_boundary` (from **July 2026**): the ledger's
  `integrity_events.deepseek_v4_ga_boundary` carried **verbatim** (7/20 GA, no
  pre-launch snapshot — disclosed gap; alias echo unchanged; 7/24 legacy-alias
  hard stop clean). Present in every layer from the GA month onward.

### `inclusion_gates`
`{completeness_min: 0.80, uncorrupted_book: true, model_identity_stable: true, passing: ["gpt","grok"]}`. The passing cohort is under the **stable** key `passing` (fixed schema — never month-prefixed; month identity lives in `report_meta.period`).

### `gate_scope_refinement`
Note: gates certify **point-return** estimability, not **daily-risk-path**
estimability when residual phantom sits in a volatile name (September pass).

### `rq_update`
- `point_estimates.RQ1..RQ3` + `accumulating_inputs.RQ4..RQ6`, each carrying
  `status`, headline value, `canonical_definition_ref`, `window`, `pilot_tag`.
  RQ1 `status:"not_estimable"`; RQ2/RQ3 `status:"estimable_partial_cohort"`.
- `RQ2`/`RQ3` `per_model[*].trust_flag` ∈ the four-tier taxonomy.
- `direction_segmentation` (from **July 2026**): the before-go-live-ratified
  RQ2/RQ3 long-vs-short segmentation, additive + exploratory. `{per_model{model:
  {long,short: {n_closed, hit_rate, avg_realized_pnl, confidence_outcome_corr}}},
  pooled{long,short}, window, pilot_exploratory, short_side_exploratory,
  windowing_note, canonical_definition_ref, regime_ref}`. The canonical
  long-only RQ2/RQ3 pipelines are unchanged; this block uses
  `short_metrics.closed_trades_by_direction` (full-history replay, exit-date
  month attribution).
- `fdr_note` — populate.

## 8. Epoch layers (from the August 2026 layer)

Reports' spec (hub H-OPS-100) with Research's `epoch_label_wording_2026-12-10.md`
section 3 and its amendment, and `h_res_61_monthly_builder_rulings_2026-12-12.md`.
From `EPOCH_RULE_FROM` (2026-08), the first month without a published layer, a
layer's rows are **(book, epoch) pairs**: a layer built from now on is built by
the current builder under every ruling in force (H-RES-61 section 4). Published
layers (May to July) are not rebuilt; the legacy path remains only for their
reproduce gates.

- **Row key.** Every per-model map and list (`leaderboard`, `performance`,
  `charts.equity_curve.series`, `charts.underwater.series`, `profiles`, the RQ
  and behavioural blocks) is keyed by the epoch key `book@start..end` (`end`
  empty while open), e.g. `claude@2026-11-06..2026-12-04`. The shared readers
  return only that epoch's records and closes (`src/analytics/epoch_keys.py`), so
  no figure crosses an epoch boundary.
- **Epochs** come from the ledger's closure and handover entries
  (`scripts/monthly_epochs.py`), each cross-checked against its state file; each
  epoch's inception value is `starting_capital` for its mode (the snapshots'
  internal-paper epoch from 2026-12-07 at the registered book capital).
  `report_meta.data_window.epochs` lists them; `inception_anchor` is null.
- **Roles** are the builder's own mapping, not `models.*.cohort`: Confirmatory
  arms, Registered fallbacks, Pilot arms, Exploratory arm. `profiles[].cohort`
  carries the role.
- **Labels**, on every leaderboard row, performance row, profile and epoch
  block, are Research's verbatim: the amendment's for open epochs, the original
  file's for closed ones.
- **SPY anchors** (H-RES-61 sections 1 and 6; `h_res_59_60_64_rulings_2026-12-12.md`
  section 2.1, which replaces `h_res_57_rulings_2026-12-11.md` section 1 item 1).
  On 2026-04-09 each book's anchor is the `benchmark_value` at its first
  qualifying tick: the earliest tick committed by the production workflow on CI,
  cron or manual, from which the book's committed state descends; a local run
  never qualifies. Read by code from the git history
  (`monthly_epochs.first_tick_anchor`; the full history is required), each
  candidate passing section 2.1's three proofs: (1) the workflow's git identity
  and commit form, subject time agreeing with the author date; (2) in main's
  history; (3) the book's state descends from it: the row is still in the book's
  trades file on main, blamed to the tick (following renames), and the tick's
  state write is in the book's state-file history (`--follow`). Each anchor
  records its proofs and the candidates refused. Later epochs use the ledger's
  anchor for their start. The withdrawn 680.40 is never used. A book no tick
  qualifies for stops the build (`AnchorUnproven`).
  `report_meta.spy_benchmark.book_anchors` lists each row's anchor with its tick.
- **leaderboard[]**: `model` (epoch key), `book`, `group`, `label`, `epoch`
  {key, start, end, status, venue, inception_value_usd, label, label_source,
  rank_group, spy_anchor {date, benchmark_value, tick_utc, tick_commit, source}},
  `rank_group`, `rank`, `monthly_return` (the calendar month inside the epoch:
  from the epoch's inception value when it starts in the month, else from its
  last close before the month), `cumulative_return_epoch` (epoch to date, to the
  epoch's inception value; never ranked), `spy_relative_alpha_epoch` (against
  SPY from the book's own anchor), `spy_epoch`, `cumulative_return_clean` (the
  clean window applies only to the epochs that began 2026-04-09;
  `source: not_applicable` elsewhere), `data_confidence`, and on an epoch from
  2026-04-09 `spy_comparison` (h_res_59_60_64 section 2.3): `from_epoch_start`
  and `clean_window` (from the book's first qualifying tick of 2026-04-23, book
  and SPY both based there), each {from, tick_utc, tick_commit, spy_anchor,
  book_base, book_return, spy_return, alpha}, and `leads` (null in the layer:
  Reports says which figure leads, in prose). One SPY row per
  (group, epoch) table, keyed `spy_benchmark|<group>|<start>`, anchored at the
  epoch's earliest admitted tick.
- **leaderboard_tables[]** (H-RES-61 section 2): one per (group, epoch):
  `group`, `epoch_start`, `epoch_end`, `label`, `rank_group`, `ranked_by`
  (`monthly_return` on a ranked table, null otherwise), `columns`
  (`["monthly_return", "cumulative_return_epoch"]`, the month's return and the
  epoch-to-date return), `rows` (epoch keys in table order), `spy_row`,
  `spy_anchor`, `books_started_later` [{book, tick_utc, tick_commit,
  benchmark_value}] and `note` naming them.
- **Ranks** only within one `rank_group` (one role, one epoch, one book size):
  the confirmatory arms' broker-paper epoch and the fallbacks' internal-paper
  epoch from 2026-12-07, and a pilot epoch in a month that is its own
  (h_res_59_60_64 section 4: August to October the paper epoch's five arms;
  November the paper epoch to 2026-11-05 and the venue epoch from 2026-11-06,
  each its own group; from December a closed pilot epoch beside current ones is
  unranked). By `monthly_return` descending, never by a cumulative figure.
  DeepSeek (the Exploratory arm) is shown, unranked, labelled exploratory.
- **Curves** are indexed to 100 at each book's inception value in its epoch, at
  the book's first admitted tick, with an `inception` point when the epoch starts
  in the month; points are the month's closes inside the epoch. Underwater is
  against the running peak from the epoch's inception value. Caption: H-RES-61
  section 7, verbatim.
- **Phase-A statuses** (corrupt book, clean-window start, book splices) carry
  only to the epoch they arose in, the one that began at the experiment's start;
  a re-incepted book is a new book.
- **Model and configuration facts** (H-RES-61 section 3) apply by date to
  whichever book the model drove, across epoch boundaries:
  `data_integrity.regime_facts[<epoch key>]` lists each fact in force on the
  row's dates in the month (the DeepSeek identity splice, the Anthropic API
  version, the SDK retry regime, client-timeout events), each with
  `in_force_from` / `in_force_until` (exclusive) or `date`, and its source. The
  Anthropic API-version change is dated by the first production tick after the
  release (`monthly_epochs.first_tick_after`: cycle 20261021T160312Z, tick
  commit e59723ba5), not by the release time, so its bounds are UTC timestamps
  and 2026-10-21 carries both versions. The 300 s cohort timeout of 2026-09-17
  is not emitted until it is ledgered (H-OPS-114 item 3). The
  identity gate reads the splice as such a fact. `fingerprint_transitions` counts
  inside each epoch, seeded from the book's earlier rows.
- **report_meta.published_figures_note** (H-RES-61 section 4), in the first
  newly built layer only: `date`, `basis`, `published_layers`, `statement`,
  `anchor_withdrawal` (each published figure that used 680.40, with its value on
  the per-book anchors and the change) and `current_builder` (every other
  numeric figure the current builder gives differently, beyond float noise of
  1e-12 relative, with the change). Reports writes the text and attributes each
  figure to its ruling.
- **Validator** (`_epoch_validate`): every row carries a ruled label; no rank
  group mixes roles, epochs or book sizes; ranks are 1..n by the month's return;
  nothing is ranked outside a group; no chart point lies outside its epoch; every
  row sits in a table; each table shows both columns and a ranked one names
  `monthly_return`; later-starting books are noted; the first newly built layer
  carries the note.
