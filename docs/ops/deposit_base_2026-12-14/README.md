# Deposit bases, 2026-12-14

This lane lands the deposit base of every deposit document. It follows Research's
`deposit_base_and_seed_rulings_2026-12-14.md` (sha256 `8f550821…`) §1,
`h_res_76_78_rulings_2026-12-14.md` (`9c8576cb…`) §1 and
`selection_bias_and_v1_json_bases_2026-12-14.md` (`18d3bb4c…`), under hub
H-OPS-125, H-OPS-127, H-OPS-128 and H-OPS-129.

**How a base is defined.** The base is a hash, not a branch. For each file it is
the last verified post-splice hash in Research's chain (ruling §1.1). For the
eight files §1.1 names, the hash is the one §1.1 gives. For every other
registration and amendment, it is the hash that the base `PRE_REGISTRATION.md`
(`7a262ace…`) lists in §3.11, its table of incorporated registrations.

**The check.** On this tree, `scripts/check_incorporated_registrations.py` reports
`36 rows in the table, 36 files in the tree, 0 problems`.

**Line endings.** The root `.gitattributes` turns off line-ending conversion
for the deposit paths only. Each stored blob, and each file as checked out,
therefore hashes to its base. Without it, a checkout with `core.autocrlf` turns
the files into CRLF and every hash on disk breaks.

**Not here.** `docs/DEPOSIT_MANIFEST.md` is generated after the freeze splice
(ruling §1.4).

## The bases

45 paths: the 39 of the deposit census, plus 6 the census missed (the four
amendments, `gemini_successor_disclosure_ruling.md` and
`market_data_window_ruling.md`, all listed in the base PRE's table).

22 files land here. 12 of them were missing from main:
- 11 registrations;
- the checker script.

The other 10 replace main's copies. On main, those 10 are earlier links of the
verified chain. Every landed file was asserted equal to its base hash before it
was written.

**Where each copy came from.**
- **batch 2 / batch 3:** the deposit batches of 2026-11-19, which never landed.
- **11-18 batch:** the deposit batch of 2026-11-18.
- **11-26 splice working set:** the PI's saved copies of 2026-11-21, which are
  the inputs and outputs of the 11-23 to 11-26 splices.
- **Downloads:** a file Research issued, saved under the name shown.

| Path | Base sha256 | Bytes | Base from | Found and matched in | On this branch |
|---|---|--:|---|---|---|
| `config/settings.json` | `2c5ecd90802fe471de080859820a1612221d0896b0f8faef6aeac7961992ea28` | 19,521 | ruling | base = main (ruling §1.3) | unchanged |
| `data/pre_registration/v1.json` | `925a27411a1e4e275524aa54556627d4b8a94be63baf8c09a1127418f2c26520` | 21,810 | ruling | base = main for now; regenerated at the freeze (selection_bias_and_v1_json_bases §2) | unchanged |
| `docs/Gemini-selection-bias-characterization-and-per-RQ-handling.md` | `8720013eea43513430431f895064b5fb3d69f9fc8d564f74981a138577570e00` | 8,614 | ruling | base = main (selection_bias_and_v1_json_bases §1; 11-17 consolidated splice post-splice hash) | unchanged |
| `docs/METHODOLOGY.md` | `2acf48a093bb03610dd54ec24dccf619174ecc30a34542a7a1e2e27f695bf2f0` | 18,038 | §1.1 | rebuilt (below) | landed here |
| `docs/PRE_REGISTRATION.md` | `7a262acef2427b8027e273053298ebda90eed8d9e65b7144de76241a193c7d84` | 72,448 | §1.1 | rebuilt (below) | landed here |
| `docs/RQ5-RQ6-specification.md` | `592164601008657da63721312b6b95fab40e448a3c274ebb640b9da9cfbf9021` | 20,252 | §1.1 | 11-26 splice working set | landed here |
| `docs/amendments/phase_b_boundary_amendment_2026-12-01.md` | `c2beffec793e9858eddbbf6ce3b33a6db723721d915dc4d3ea2c72c861e76fbc` | 8,223 | base PRE table | main | unchanged (main holds the base) |
| `docs/amendments/phase_b_boundary_amendment_2027-01-04.md` | `879adb3d804623a17a664cd881cce8cca657de458ed150db3e399cfe83259d22` | 4,445 | §1.1 | main, 11-26 splice working set, Downloads `phase_b_boundary_amendment_2027-01-04.md` | unchanged (main holds the base) |
| `docs/amendments/rq1_estimand_amendment.md` | `dd51dc41bce1f01cc161fd03cdb33b8ddf705e903ba7d7026fc04b8e79a3449f` | 6,591 | base PRE table | main, Downloads `rq1_estimand_amendment.md` | unchanged (main holds the base) |
| `docs/amendments/v4_component2_rendering_amendment.md` | `8e66b28c769856d7bc314afb590c620eb5577f3f2468df5dc2ee028f6888b1fc` | 8,073 | base PRE table | main | unchanged (main holds the base) |
| `docs/prereg/tier1_novel_sections.md` | `cc1eee7433cedc29e1e83520d02301d7c1748506167a764778a30cf9e6834c3f` | 33,266 | §1.1 | 11-26 splice working set | landed here |
| `docs/prereg/tier2_novel_sections.md` | `94f326cc2bb0748aa2886c08a3e89347b84743a62b893e76197b22ba68d03141` | 87,296 | §1.1 | 11-26 splice working set | landed here |
| `docs/registrations/account_level_fee_allocation.md` | `57c03b38868363aadb67be441fd8f31c9935092d003b19f74e30ecfd1b139b1d` | 7,293 | base PRE table | batch 2 | landed here |
| `docs/registrations/activity_metrics_scope.md` | `33d513fd61df0ad2188d6e0848b5680c815378701442d795a28966d8d5e882df` | 4,948 | base PRE table | main | unchanged (main holds the base) |
| `docs/registrations/api_call_timeout.md` | `e6173f797e5d83339b8b2f6f5292ea99d1035b5579909886797b8a470c66b895` | 8,308 | base PRE table | main, 11-18 batch, Downloads `api_call_timeout (1).md` | unchanged (main holds the base) |
| `docs/registrations/api_configuration_verification.md` | `8b0f1cb763f57754d335f99efe66b14d5ec5d10c2f79d6c1ab45e0c9ca46f88b` | 10,483 | base PRE table | 11-26 splice working set | landed here |
| `docs/registrations/below_venue_minimum.md` | `164f6dd77e61867f79e780b0de175d6e0fa855a2100eabb3db09eeb3b13fe706` | 3,035 | base PRE table | main, Downloads `below_venue_minimum.md` | unchanged (main holds the base) |
| `docs/registrations/chain3_placeholder_resolutions.md` | `d9b3a04b321949f425bfe84cee95984f12705d856d8ac79adeaa31b55939bbcd` | 11,150 | base PRE table | Downloads `chain3_placeholder_resolutions (7).md` | landed here |
| `docs/registrations/claude_pin_class_ruling.md` | `2c51791e91c249185a1433a44ae059722ec6e09eba44840a2d9223ff30e99eef` | 8,820 | base PRE table | batch 2, Downloads `claude_pin_class_ruling (1).md` | landed here |
| `docs/registrations/cohort_refresh_ruling.md` | `f6aa5f8c4d132686cb6a2a41891c2f2dad7c608de19cb079aea4edbc1b41e6f2` | 16,057 | §1.1 | main, Downloads `cohort_refresh_ruling.md` | unchanged (main holds the base) |
| `docs/registrations/corporate_actions_and_lifecycle_monitor_ruling.md` | `b31e60e2bbb77f4d4d68b15d948d59375a3304903f72c1652eb4bde8c7a25f0a` | 10,769 | base PRE table | batch 2, Downloads `corporate_actions_and_lifecycle_monitor_ruling (1).md` | landed here |
| `docs/registrations/cutover_reinception_finding_2026-11-04.md` | `ee3a8b621e29998650a068367c22fab1342a8c4f21a8bfa00490ccb5603c6a62` | 11,725 | base PRE table | main | unchanged (main holds the base) |
| `docs/registrations/cutover_surface_sweep_2026-11-05.md` | `b63ffa59c5aab38f9ade6e8c39163ae22af994b51811f692555445b65643fbe6` | 5,847 | base PRE table | main | unchanged (main holds the base) |
| `docs/registrations/deepseek_fingerprint_event_ruling.md` | `72324be2dc77436d732ed938b3074a5e9641b4b73d531e10d0d6c1a7a9898ba2` | 6,126 | base PRE table | batch 3 | landed here |
| `docs/registrations/deposit_R2_branch_and_measure_resolutions.md` | `60a6c0c31b0f7f2ed9c25ffa77e975b596880a4ecec70b9bfe0ad5d6468da681` | 10,300 | base PRE table | main, 11-18 batch, Downloads `deposit_R2_branch_and_measure_resolutions.md` | unchanged (main holds the base) |
| `docs/registrations/dividend_build_rulings.md` | `9228bc29042627ceb5f9c6c03fa3afcf452a44dc27f768f75046484dc534d90f` | 8,060 | base PRE table | batch 2, Downloads `dividend_build_rulings (1).md` | landed here |
| `docs/registrations/eod_stop_record_and_evaluation_ruling.md` | `a1c086cc51829e9c5613d4474a7b8f469d9e09936f2c8b1b6ede793beef66043` | 13,331 | base PRE table | main, 11-18 batch, Downloads `eod_stop_record_and_evaluation_ruling (1).md` | unchanged (main holds the base) |
| `docs/registrations/executor_sizing_floor_ruling.md` | `3d2b9d7b049f9000cc37b15f32e79f36150e621c1ae6bc53931e144833023583` | 11,904 | base PRE table | main, Downloads `executor_sizing_floor_ruling (2).md` | unchanged (main holds the base) |
| `docs/registrations/gemini_successor_disclosure_ruling.md` | `44346494d07b971d47abddba25ea9917102a55ccb75e0ad31d209b6ae3588d19` | 5,720 | §1.1 | 11-26 splice working set, Downloads `gemini_successor_disclosure_ruling.md` | landed here |
| `docs/registrations/ghost_position_ruling.md` | `3ecae5a4379e5526f66f57b1da0af43c24299e3f246b7632f5055f153ed21629` | 23,037 | base PRE table | batch 2, Downloads `ghost_position_ruling (2).md` | landed here |
| `docs/registrations/identity_monitoring_table_v3.md` | `1ca2f5d625f08062ce1ee9ffd62f58f1ce1f856180020ff4492829377708ed04` | 9,227 | base PRE table | batch 3 | landed here |
| `docs/registrations/market_data_window_ruling.md` | `4dc4f6e870eff19658daa78761f7ae5c02344d0814440ddf59a33bb5380430dd` | 19,716 | base PRE table | 11-26 splice working set | landed here |
| `docs/registrations/output_budget_equalization_ruling.md` | `ad8b73b03ba92c23236364c84572abfd7fdf178f7d623d934f92eed455937f74` | 14,065 | base PRE table | Downloads `output_budget_equalization_ruling (1).md` | landed here |
| `docs/registrations/paper_epoch_retirement.md` | `edd9bdf62b347e2a5d8aed9a86f353e14eef601801670449118b658e44b8af34` | 12,566 | base PRE table | main | unchanged (main holds the base) |
| `docs/registrations/price_validity_and_source_ruling.md` | `3fed0a6be69b374ef174a050efc33117605f1ad134a9c85ac5b866d1f7127965` | 4,750 | base PRE table | main, Downloads `price_validity_and_source_ruling.md` | unchanged (main holds the base) |
| `docs/registrations/r4_notes_gate_a_and_repair.md` | `498bbccc5fafc5ac466cdcc714def18127fd037a5d4016637be366d0bf6592bb` | 12,932 | base PRE table | batch 2, Downloads `r4_notes_gate_a_and_repair (1).md` | landed here |
| `docs/registrations/rossi_review_rulings.md` | `83cc4333d18609999dc7da531a1f0ffeecc3e4155b6785e2b59538ec2868ad31` | 29,259 | base PRE table | main, 11-18 batch, Downloads `rossi_review_rulings (1).md` | unchanged (main holds the base) |
| `docs/registrations/rq1_cohort_reduction_and_decision_domain.md` | `b564918a0dff4fb95ceb3eb2e99fa4939ea73a72fe2b90d55c890a82645037ef` | 19,161 | base PRE table | Downloads `rq1_cohort_reduction_and_decision_domain (2).md` | landed here |
| `docs/registrations/rq6_harness_and_call_input_retention_ruling.md` | `e30b4d0f05475fb832341ad69d7f263326ca4e66ac34d48c3d70f33ecb43ccab` | 10,590 | base PRE table | 11-26 splice working set | landed here |
| `docs/registrations/spike_rulings_parity_wash_barrier.md` | `d1048d8faf044452b367512f8b45b3e9c8ca90d9d04f8faeb664cc825be6b6f2` | 12,640 | base PRE table | main, 11-18 batch, Downloads `spike_rulings_parity_wash_barrier (6).md` | unchanged (main holds the base) |
| `docs/registrations/tick_admission_guards_ruling.md` | `94a558c8fda20ac2a8a80b72cd0c9f998053d723c60a0733bb953ba823ff59d4` | 37,507 | base PRE table | main, 11-18 batch, Downloads `tick_admission_guards_ruling (3).md` | unchanged (main holds the base) |
| `docs/registrations/v1_json_binding_ruling.md` | `7c824af0220fb0009ff8a4805377f33cee72bc50048b93a87ba69958d31252c5` | 2,107 | base PRE table | batch 3, Downloads `v1_json_binding_ruling.md` | landed here |
| `docs/registrations/v4_verification_rule.md` | `610e45efafae3d8e8bcc662cb689f725ecbd34b9aac56103c039899d16f2b8ea` | 6,843 | base PRE table | main, Downloads `v4_verification_rule.md` | unchanged (main holds the base) |
| `docs/registrations/weekend_batch_2026-11-07.md` | `2ed72976e488669218da8295619d9811eb691ba4819b6bef9f8755e8712fe761` | 6,588 | base PRE table | main, Downloads `weekend_batch_2026-11-07 (1).md` | unchanged (main holds the base) |
| `scripts/check_incorporated_registrations.py` | `e802dba24b55630cd1c9b2e44d5a1ab2e3e1a1078fb8cae43cd07171ee6237c1` | 3,502 | ruling | batch 2 (Research's issue of 11-18, h_res_76_78 §1.1) | landed here |

## The rebuilt PRE and METHODOLOGY

The final forms of `docs/PRE_REGISTRATION.md` and `docs/METHODOLOGY.md` were
never saved: no file and no git object had their hashes. They were rebuilt on
2026-12-14 by reapplying Research's verified splices to the verified starting
copies, using `rebuild_pre_methodology.py` in this folder.

Each anchor was asserted to occur exactly once before it was replaced. Table
rows were placed in path order. Every link hashes as Research's tables state.

**`docs/PRE_REGISTRATION.md`**

1. **Start:** `1ca38ba3c3629eb20e540c951c270fb6aabd14ea3c1e16ce7cd99aaecb6be117`,
   64,592 B. This is the 11-26 splice's stated base, from the 11-26 splice
   working set.
2. **`deposit_splice_2026-11-26.md`** (`3fad0b264b08f40d75a7db2e89522b03e99521e9ca25f8f2fc1448c45b5663fd`,
   53,618 B): edits P1 to P14 and the three table rows of its §3. The result is
   `d7c869ac6959ddbf8b1eb2289ddb94fc7d1718d667d156a62d12e2c3f54eb430`, 72,448 B,
   the splice's stated post-splice hash.
3. **`deposit_splice_2026-11-26_addendum_R2.md`** (`671f336a6c864b8b53a0aabb16014074aca3d8694e4a38fd322847b0ee7786e5`,
   1,355 B): one table row. The result is
   `7a262acef2427b8027e273053298ebda90eed8d9e65b7144de76241a193c7d84`, 72,448 B,
   the base.

**`docs/METHODOLOGY.md`**

1. **Start:** `54c5d53967133b8869d176d93fa712699b31f9183a214b324b27ba615cf13570`,
   14,498 B. This is the 11-26 splice's stated base, from the 11-26 splice
   working set.
2. **`deposit_splice_2026-11-26.md`:** edits M1 to M12. The result is
   `2acf48a093bb03610dd54ec24dccf619174ecc30a34542a7a1e2e27f695bf2f0`,
   18,038 B, the stated post-splice hash and the base.

Research accepted both as the bases (`h_res_76_78` §1.2). The ledger records
the rebuild.

## The four paths with no stated hash in the base table

- **`config/settings.json`:** base = main (ruling §1.3). It carries the
  $90,000.00 restatement of 2026-12-12. Batch 2's copy is discarded.
- **`docs/Gemini-selection-bias-characterization-and-per-RQ-handling.md`:**
  base = main, `8720013e…`, 8,614 B. That is the post-splice hash of Research's
  consolidated splice of 2026-11-17, which landed in `33a6b4a7a`.
  Reapplying that splice's edits G1 and G2 to its stated base `479f7654…`
  gives main's file byte for byte (`selection_bias_and_v1_json_bases` §1).
- **`data/pre_registration/v1.json`:** base = main for now, `925a2741…`,
  21,810 B.
  - Its last changes were `12399f296` and `953d61a3b`, both on 2026-11-17.
  - No code loads it.
  - No deposit document or record cites its hash.
  - It is regenerated as a listed freeze step after the freeze splice
    (`selection_bias_and_v1_json_bases` §2). See `docs/ops/v1json_regeneration/`.
- **`scripts/check_incorporated_registrations.py`:** batch 2's copy,
  `e802dba2…`, 3,502 B, the file Research issued on 2026-11-18. It is a deposit
  file, listed in `DEPOSIT_MANIFEST.md` and not in PRE's table, because it is
  the tool a reader reruns to verify the table (`h_res_76_78` §1.1).

## Main's edits to deposit documents

`main_commits_to_deposit_paths.csv` lists every commit on main, to `b283097f6`,
that touched a deposit path. For each, it gives the resulting blob's sha256.
`status` is `verified` when that hash appears in one of Research's splice or
batch-manifest tables, and `NOT IN CHAIN` otherwise.

- **Documents under `docs/` since the consolidated splice.** No commit after
  `33a6b4a7a`, the consolidated splice of 2026-11-17, changed a deposit
  document under `docs/` outside a verified splice. Wherever main differs from
  a base, main holds an earlier link of the chain.
- **The two commits after the splice.** `12399f296` and `953d61a3b`
  (2026-11-17) changed `data/pre_registration/v1.json`. They are the
  regeneration the splice called for in its §5 item 2; v1.json is covered
  above.
- **`config/settings.json`.** It changed many times; its base is main's copy.
- **Out-of-chain edits from 2026-11-10 to 2026-11-16.** Seven commits made
  them, and each was superseded by a later verified link.
  - `e2fed53b8` and `c1a12138b`: Tier 2 and spike rulings. Superseded by
    Tier 2's verified `3ec5024f1` and by `1287a63ed`.
  - `19e695ce2` (`chain3_placeholder_resolutions.md`, `7ed28afb…`) and
    `1a26fd712` (`ghost_position_ruling.md`, `3e15d30f…`): earlier landings
    that batch 2's reissues superseded. Neither is a base (`h_res_76_78`
    §1.4).
  - `3ec5024f1`, `5a8b2aa1d` and `04131d7a7`: Rossi rulings and admission
    guards. Superseded by `1287a63ed` (2026-11-17), which landed the verified
    revisions.
- **History before the chain.** The earlier `NOT IN CHAIN` rows are the files'
  history before Research's chain began.
