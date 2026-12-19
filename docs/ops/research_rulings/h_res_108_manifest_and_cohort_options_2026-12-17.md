# H-RES-108 — The Cohort Options Ruling, the Deposit Manifest, and the Collision Rate

- **Status:** Research's rulings of 2026-12-17 on H-RES-108. §1 answers question 1, and no Part 2c is needed. §2 is the manifest's file list, delivered ahead of Saturday. §3 is the collision-rate check. §4 records a read of the lane `review/freeze-splice-2026-12-18` at `6e589705d`. §5 answers the two sweep items left to Research. Zero markers.
- **Basis:** the final four (PRE `4b6f027f…`, METHODOLOGY `876473fc…`, spec `6f43ed04…`, Tier 2 `8f5275b4…`) and Tier 1 `cc1eee74…`, read on the lane tree; Operations' build sweep of 2026-12-17; `deposit_base_and_seed_rulings_2026-12-14.md` §1.4; `v1_json_binding_ruling.md`; `h_res_76_78_rulings_2026-12-14.md` §1.1.

## 1. `cohort_options_ruling_2026-11-21.md`: excluded, process only

**It does not govern the cohort.** It is the record of the three options put to the hub on 2026-11-21. The governing text is `docs/registrations/cohort_refresh_ruling.md` (`f6aa5f8c…`, §3.11). Its header names the options ruling by hash (rev. 2, `396bc133…`) and says it "stays outside the tree as the record of the three options considered". §1 to §6 of the refresh ruling restate each condition the hub ratified: the resolution date; the Google slot; the trigger; the supersessions; the 15 sessions; the hollow Claude fallback; the reasoning definition, including "or the level the API itself reports"; the allowance and timeout rules; and no server fallback, `REFUSAL` and the tokenizer.

No Part 2c. PRE stays `4b6f027f…`. The file goes on the manifest's not-deposited list (§2.4, item 1), so the hash the refresh ruling cites resolves.

The copy Research holds is rev. 2, `396bc1332d457448a0b244d0b7e8db667691986b9b6c136449df2fccbcfe9baa`, 24,201 B. A shorter copy, 18,074 B (`39c189d9…`), came back to Research among the uploads of 2026-12-04. It is neither rev. 2 nor rev. 1 (`5e0db68e…`, 18,578 B). It is not deposited and is not cited.

## 2. `docs/DEPOSIT_MANIFEST.md` — what the generator emits

### 2.1 Form

1. **The header** gives:
   - the repository URL;
   - the statement that every hash is of the file in the tree at the commit that adds this manifest;
   - the generator's path and sha256;
   - the generation time in UTC;
   - a count and byte total for each section.

   The manifest does not list itself. The OSF form names its commit.
2. **Rows** are `Path | Bytes | sha256`: full 64-character hashes, sorted by path within each section, LF line endings.
3. **The generator is deterministic and read-only** except for the manifest. Run twice on one tree, it writes identical files. On any failed check (§2.3) it writes nothing and exits non-zero.

### 2.2 Attached, by section

The counts below are those of the lane at `6e589705d`. The generator states the counts at the deposit commit.

| § | Section | Files | Source of the list |
|--:|---|--:|---|
| 1 | Registered texts | 5 | fixed (below) |
| 2 | Machine-readable derivations | 2 | fixed (below) |
| 3 | Incorporated registrations, PRE §3.11 | 36 | read from PRE's §3.11 table |
| 4 | Incorporated rulings and records, PRE §3.12 | 48 | read from PRE's §3.12 table |
| 5 | Files the registered texts rely on | 15 | fixed (below) |
| 6 | Evidence directories, every file | 698 | 13 directories, walked |
| | **Total** | **804** (38,428,151 B on the lane) | |

**Section 1. Each file must equal its expected hash, or the generator fails:**

| Path | Expected sha256 |
|---|---|
| `docs/PRE_REGISTRATION.md` | `4b6f027fa5d8d405ed34224dee0e2728872b8b9ecb7f89b4c750b36d70fb40b5` |
| `docs/METHODOLOGY.md` | `876473fcb7ccd58f220cb8c63ffd90ebe74e50db284fd2e567768b324defc3f1` |
| `docs/RQ5-RQ6-specification.md` | `6f43ed0411c25ae03cd6d4150989d0f8fd284ea2d05ac62dfe7a2735133faa2b` |
| `docs/prereg/tier1_novel_sections.md` | `cc1eee7433cedc29e1e83520d02301d7c1748506167a764778a30cf9e6834c3f` |
| `docs/prereg/tier2_novel_sections.md` | `8f5275b46766de771bcf4bc89a1f22d446a8021087529da35933e6f5c60462a6` |

If a dated correction replaces any of these before filing (for example, if a lane misses filing), the expected value changes by that correction's receipt and nowhere else.

**Section 2.**
- `data/pre_registration/v1.json`: the expected hash is a required argument to the generator, and is the value Research signs off after the field-by-field check. Without it the generator does not run. Main's `925a2741…` is the pre-patch base and must not appear in the manifest.
- `data/pre_registration/prompt_golden_reference_v4.json`: the reference against which the rendered-prompt hash check runs (ledger, frozen commit `00557e557`). `1e43d9c9…` on the lane.

**Section 5. Fixed list.** An expected hash is enforced where one is registered or ruled. Otherwise the file is taken at the deposit commit.

| Path | Expected sha256, where fixed | Why it is attached |
|---|---|---|
| `docs/Gemini-selection-bias-characterization-and-per-RQ-handling.md` | `8720013eea43513430431f895064b5fb3d69f9fc8d564f74981a138577570e00` | deposit base (ruling of 2026-12-14) |
| `scripts/check_incorporated_registrations.py` | `e802dba24b55630cd1c9b2e44d5a1ab2e3e1a1078fb8cae43cd07171ee6237c1` | a reader reruns §3.11's check (H-RES-76 to 78, §1.1) |
| `scripts/phase_a_integrity_ledger.json` | at the deposit commit | the texts cite its entries throughout |
| `prompts/v4.txt` | `fbba04e1a558bab43cb35a52a22f5935dc16e5ddbf9e514889fdcc56f331e703` | the frozen v4 prompt; this hash is registered in the v4 component-2 amendment and the ledger |
| `config/settings.json` | at the deposit commit (`2c5ecd90…` on the lane) | the configuration that runs Phase B (2026-12-14 ruling, §1.3) |
| `config/universe.json` | at the deposit commit | the 79-asset universe and the news fetch order (PRE §1) |
| `requirements.txt` | at the deposit commit | the client pins behind the configuration table |
| `docs/broker/broker_confirmations_2026-08.md` | at the deposit commit | the source of Tier 2's D-series venue facts. Redacted under the hub's rule of 2026-08-19 |
| `docs/ops/freeze_material_2026-12/replay_calls.csv` | `f7d5ee2296e75e8813eabd4f89674e813bb765ab4d93eca6bbf19824d62ab2b0` | the replay record's evidence (2026-12-14 ruling, §3.2). It matches Research's copy, so it is deposited as itself |
| `docs/ops/freeze_material_2026-12/raw_usage_hashes.txt` | at the deposit commit | same |
| `docs/ops/freeze_material_2026-12/replay_summary.redacted.json` | at the deposit commit | same |
| `docs/ops/freeze_material_2026-12/shakedown_per_call_2026-12-01_04.csv` | at the deposit commit | derived file accepted 2026-12-14 (§3.1) |
| `docs/ops/freeze_material_2026-12/shakedown_per_call_2026-12-01_04.README.md` | at the deposit commit | its provenance header |
| `docs/ops/freeze_material_2026-12/build_shakedown_per_call.py` | at the deposit commit | its builder |
| `docs/ops/config_verification_2026-12-17/build_record.py` | at the deposit commit | the builder of the §3.12 verification record |

**Section 6. Evidence directories,** each one cited by a registered text or by an incorporated file. Every file is listed, recursively, dotfiles included:

| Directory under `docs/ops/` | Files | Cited by |
|---|--:|---|
| `provider_pages_2026-11-21/` | 14 | `cohort_refresh_ruling.md` (dated copies of the pages read that day) |
| `provider_pages_2026-12-15/` | 29 | PRE §3.10; MANIFEST must be `351afbf89f7143d83433592f204817ea73dd9be6d8650fe0812308c317c1306b` |
| `provider_pages_2026-12-16/` | 28 | PRE §3.10; MANIFEST must be `b4587ff6a965146c022cfbcb5c5ef6f49d6299b3c9e6684993122ae6b5c20451` |
| `provider_pages_2026-12-17/` | 28 | PRE §3.10; MANIFEST must be `dd94ad3ababa13712d42db5cbd30e9c13dcef9bb1a1853708f61f2ad7cff800d` |
| `anthropic_docs_2026-11-18/` | 3 | `claude_pin_class_ruling.md` |
| `anthropic_fable5_launch_2026-11-18/` | 2 | Tier 2; `chain3_placeholder_resolutions.md` |
| `o2_2026-11-14/` | 4 | `api_configuration_verification.md`; PRE's temperature columns |
| `o3_2026-11-16/` | 2 | `rossi_review_rulings.md` |
| `adapter_probes_2026-11-21/` | 15 | `calibration_outcomes_record_2026-11-26.md` |
| `xai_redirect_probe_2026-11-22/` | 4 | the fingerprint-rotation and xAI follow-up rulings |
| `calibration_2026-11-25/` | 38 | `calibration_outcomes_record_2026-11-26.md` |
| `grok_cap_demo_2026-11-26/` | 2 | `grok_cap_and_argon_reasoning_ruling_2026-11-27.md` |
| `temperature_probe_2026-12-13/` | 529 | PRE §2 (RQ6) and the configuration table; METHODOLOGY |

### 2.3 Checks: fail closed, write nothing

1. **Expected hashes:** sections 1 and 2, every fixed value in section 5, and the three MANIFEST hashes in section 6.
2. **The §3.11 and §3.12 tables.** Every row's file exists and matches its hash; the counts are 36 and 48; and `scripts/check_incorporated_registrations.py` exits 0 on the tree with "36 rows, 36 files, 0 problems".
3. **Directory MANIFESTs.** Where a section 6 directory has a `MANIFEST.json` with per-file hashes, every listed file matches.
4. **Hash closure.** Every full 64-hex hash in the five registered texts belongs to some attached file. On the lane: 85 distinct hashes in the final four, and all resolve.
5. **Citation closure.** Every repository path the five registered texts cite, in backticks or in a link, is either attached or covered by §2.4. Paths with an ellipsis and URLs are skipped. A cited directory is covered if it prefixes an attached file. On the lane the only unclassified path was `docs/MODEL_CHANGELOG.md`, and §2.4 now lists it.
6. **Secrets.** Run `scripts/check_saved_pages_for_keys.py`, or its equivalent, over every attached file against every `.env` value of 16 or more characters: raw, base64- and percent-encoded. Also run a key-shape scan. Report only the path and the variable name, never a value. A key-shaped string that belongs to a provider's own page front-end is listed by path, as the probe MANIFEST already does. Any match against our own values is a stop.

### 2.4 Not deposited

The generator emits this list as given, each entry with its reason. It adds the hash of every listed file in the tree, so the record is complete without attaching the file.

| # | Path or rule | sha256 | Reason |
|--:|---|---|---|
| 1 | `cohort_options_ruling_2026-11-21.md`, rev. 2, 24,201 B; not in the tree, held by Research | `396bc1332d457448a0b244d0b7e8db667691986b9b6c136449df2fccbcfe9baa` | Record of the three options considered on 2026-11-21. Governing text: `docs/registrations/cohort_refresh_ruling.md` §1–§6, which names it by this hash |
| 2 | `docs/ops/research_rulings/dashboard_lane_scope_ruling_2026-12-09.md` | `f1e47d4200a6b105e45cb367d010959185a3faa9abeb4e53ba154f009c42fea1` | Public presentation only (PRE §3.12, last sentence) |
| 3 | `docs/ops/research_rulings/epoch_label_wording_2026-12-10.md` | `354dd27b4ccddc8ea05622e7be43976617e1b75ac245d2665d86fee7dda4ce9e` | same |
| 4 | `docs/ops/research_rulings/epoch_label_wording_amendment_2026-12-10.md` | `2bc7b74ce58e9fb347cde3f14ce46aa9509eb70cff4fc7a86d8a38d1e838b4c1` | same |
| 5 | `docs/ops/research_rulings/h_res_61_monthly_builder_rulings_2026-12-12.md` | `cda3f2f71c1fbaad29f7d9788e1dc12368ec8efceb7cafd2ec89a01f46e01001` | same |
| 6 | `docs/ops/research_rulings/deposit_base_and_seed_rulings_2026-12-14.md` | `8f550821547a3ee6c77766c0c72d0e7fdc48e9841fd23833e545566479eff983` | Assembly of the deposit (PRE §3.12, last sentence). Its seed ruling is carried by `h_res_59_60_64` and `h_res_65`, both incorporated |
| 7 | `docs/ops/research_rulings/selection_bias_and_v1_json_bases_2026-12-14.md` | `18d3bb4c1ff3884a0ff7f96148f4b86f53ec620ecb2ba4d9f4ccd70603d21c13` | Assembly of the deposit |
| 8 | `docs/ops/freeze_splice_2026-12/`, all 11 files | each, from the tree | Assembly. Their effect is the registered texts. Byte-identical to Research's delivered files |
| 9 | `docs/ops/freeze_inputs_2026-12-17/freeze_splice_part2_inputs_2026-12-17.md` | from the tree (`73a252d9…`) | Assembly input. Its facts are in PRE and in the section 6 pages |
| 10 | `docs/RQ5-RQ6-spec-completion.md`, `docs/RQ6-forced-change-reconciliation-package.md`, `docs/RQ6-rationale-correction.md`, `docs/RQ5-pilot-window-and-Phase-A-data-integrity.md` | each, from the tree | Working packages whose content was spliced into the registered texts (H-RES-84 for the first two). The texts name them as history or as a pointer, and the spliced text governs |
| 11 | `CORRECTIONS.md`, `README.md`, `docs/BACKTEST_HARNESS_SCOPE.md`, `docs/RESEARCH_QUESTIONS.md`, `docs/MODEL_CHANGELOG.md`, `docs/RQ2-paper-leg-contamination.md`, `docs/broker/broker_selection_research.md`, `docs/v4_landing_checklist.md`, `prompts/v2.txt`, `reports/monthly/2026-05/data_layer.json` | each, from the tree | Named as the source of a past check or as a living document. Available at the deposit commit |
| 12 | Rule: `data/trades/`, `data/performance/` | none | Append-only logs: pilot data and exploratory. Fixed by the commit, not attached |
| 13 | Rule: `src/`, `tests/`, `scripts/` except the checker, `.github/` | none | Code is deposited by the commit, not attached. The two builders in section 5 are the only exceptions, because each regenerates an attached file |

### 2.5 Order

The manifest is generated **last**, on the tree that will be filed:

1. Friday's splice lane.
2. The `v1.json` patch, after Research's check.
3. The weekend ledger commit (§3).
4. The halt and filter lanes with their ledger entries, outside market hours.

If any listed file changes after generation and before filing, the manifest is regenerated and Research re-checks it the same day. Research checks it against the Part 2b receipt and this list.

### 2.6 Upload packaging: the hub's call

The attached set is 804 files, 698 of them in the 13 evidence directories, and the filer uploads by hand. Research's preference is to upload:
- sections 1 to 5 (106 files) as individual files;
- each evidence directory as one `git archive` tar of the deposit commit.

If archives are used, the manifest adds a section listing each archive's sha256, and the per-file rows stay as they are, so that a reader can check either way. Nothing in the registration depends on the choice.

## 3. Collision rate: confirmed, no deposit text states a measured rate

1. **PRE, METHODOLOGY and the spec** state no collision rate.
2. **Tier 2 states one figure,** in the barrier paragraph: "~7.7% of trading cycles carry a same-symbol opposite-side collision, long-only, measured over the Phase A record". That is the pre-test exposure figure, measured before the barrier existed. It is not November's realized rate. It is also the ledger's exposure line, so text and ledger agree.
3. **That is correct as registered.** `spike_rulings_parity_wash_barrier.md` rev. 5, §3 rule 3 (§3.11, `d1048d8f…`) says: "The measured rate is a month-end ledger fact, not registered text." No edit.
4. **Two items for the ledger, not the text.** Both go in this weekend's ledger commit (sweep A5):
   - **November's realized rate (sweep A8) is overdue since 2026-11-30.** It needs no new data, only the registered recipe:
     - denominator: order-sending cycles;
     - before `57c8fd8`: the decision-log reconstruction (0 contended of 50, 11-06 to 11-13, preliminary);
     - from `57c8fd8`: the `BARRIER_DELAYED` records;
     - the boundary between the two sources stated.

     The 7.7% is cited beside it only with its own denominator, or as "a pre-test figure of unrecorded basis" (R-2 §4).
   - **November's `WASH_REJECT_POST_BARRIER` count, in the same entry.** Spike §2 registers that "any nonzero count in the November validation month is a barrier defect and feeds the partition branch-gate". The sweep doesn't say whether it was counted. A zero is a line in the ledger. A nonzero count is a Go/No-Go item, and it should reach the hub before 12-22.

The lifecycle-monitor wording matches the build state, as you say.

## 4. The lane at `6e589705d`: read

The lane was read from origin and its tree extracted. Nothing was pushed.

- **The final four** hash `4b6f027f…`, `876473fc…`, `6f43ed04…` and `8f5275b4…`. Tier 1 is unchanged at `cc1eee74…`. `v1.json` is still main's `925a2741…`, as it should be before the patch.
- **The tables.** All 84 rows of §3.11 and §3.12 match the tree, and the checker gives 36 rows, 36 files and 0 problems.
- **Hashes.** The 85 distinct full hashes in the final four all resolve to files in the tree. The three page-capture MANIFESTs match PRE.
- **The splice materials.** The 11 committed files are byte-identical to Research's deliveries, and the Part 2 inputs file is `73a252d9…`, as received.
- **The eight rulings.** The three halt-lane rulings land in this lane (`6e58970`), which is right, since PRE cites them. `review/drawdown-halt-2026-12-15` at `a489cf200` carries the same three, byte-identical (`64fdd7ec…`, `0c102d0b…`, `7bb5ef2c…`), so its later merge adds nothing for them and cannot conflict.

## 5. Sweep items left to Research

1. **A9 (RQ1's effective sample size and the end-of-day companion) does not block the freeze.** Both are analysis outputs registered in `rossi_review_rulings.md` §3, and no deposit sentence says they are built. They are due before the first RQ1 figure computed on Phase B data, which means built in January, ahead of January's report.
   - From the December pilot report on, a published RQ1 figure carries its effective sample size, or the report says it was not computed.
   - Published pilot figures are not reopened.
2. **A10 (dust-only cells outside RQ1's domain) has the same timing and the same reason.** PRE §2 already registers dust holdings as outside the domain, at line 77. The code must apply that before the first Phase B RQ1 computation. Pilot RQ1 figures computed without it are exploratory, and the first report that applies the test says so.
3. **A11 to A13 change no deposit sentence.** Tier 1 claims certifications only as the registry states them, May to July. They go to the 12-22 list.

The go-live list (question 3) is noted for 12-22.
