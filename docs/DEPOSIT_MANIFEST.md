# Deposit manifest

- **Repository:** https://github.com/aadisalhotra/llm-trading-lab
- **Hashes:** every sha256 is of the file in the tree at the commit that adds this manifest.
- **Source commit of the archives (C):** `0533e72addba07ce30bc9f19d35f04bf4e8be422`. The commit that adds this manifest is the next one, and it changes only `docs/DEPOSIT_MANIFEST.md`, so every other file is the same at both.
- **Generator:** `scripts/build_deposit_manifest.py`, sha256 `4429113e5069c35d1be185d907fd90cf39d19438e316bdfde32993f49d72edf6`.
- **Specification:** `docs/ops/research_rulings/h_res_108_manifest_and_cohort_options_2026-12-17.md`, sha256 `4e1a1140b1d5684b1939f62c4de39bfa3374e6b5d591de1a14bc9abfc473cae0`; `docs/ops/research_rulings/h_res_109_upload_set_conditions_2026-12-17.md`, sha256 `9f607c96616367a318d8aafcfd27bede374611da323eb22e2dc3cdb7c5df169d`; `docs/ops/research_rulings/h_res_110_assembly_entries_and_barrier_ledger_wording_2026-12-17.md`, sha256 `126f7ab3713492835bbb30792d90cc8b6a9279cc2e9842dffd335421e6dfb013`; with the rulings of `docs/ops/research_rulings/h_res_116_may_report_and_key_exemption_2026-12-19.md`, `docs/ops/research_rulings/h_res_117_manifest_generator_review_2026-12-19.md`, `docs/ops/research_rulings/h_res_120_check_7_first_parent_2026-12-19.md`.
- **Generated:** 2026-12-20T15:31:38Z, with git version 2.53.0.windows.2. All bytes are read from git objects at C.
- **Secret check:** every attached file was compared with the values of this project's credentials file. One variable is exempt, by name: `ALPACA_BASE_URL`, the venue's public endpoint, which is not a credential. Its value is asserted to be one (https URL, host on alpaca.markets, no userinfo, no query string: passed). Any other match would have stopped the generator.
- This manifest does not list itself. The OSF form names its commit.

| Section | Files | Bytes |
|---|--:|--:|
| 1. Registered texts | 5 | 284,560 |
| 2. Machine-readable derivations | 2 | 76,047 |
| 3. Incorporated registrations, PRE section 3.11 | 36 | 402,196 |
| 4. Incorporated rulings and records, PRE section 3.12 | 48 | 295,054 |
| 5. Files the registered texts rely on | 15 | 914,641 |
| 6. Evidence directories, every file | 698 | 36,508,254 |
| **Total** | **804** | **38,480,752** |

## Upload set

Ten files are uploaded. Nine are listed here, in upload order; this manifest is uploaded after the 7 single files and before the archives. Archive `deposit_registrations_and_rulings.tar` holds sections 3 to 5 (99 files), and `deposit_evidence.tar` holds section 6 (698 files), each built uncompressed with `git -c core.autocrlf=false -c core.eol=lf archive --format=tar`.

| File | Source | Bytes | sha256 |
|---|---|--:|---|
| `METHODOLOGY.md` | `docs/METHODOLOGY.md` | 22973 | `876473fcb7ccd58f220cb8c63ffd90ebe74e50db284fd2e567768b324defc3f1` |
| `PRE_REGISTRATION.md` | `docs/PRE_REGISTRATION.md` | 114035 | `4b6f027fa5d8d405ed34224dee0e2728872b8b9ecb7f89b4c750b36d70fb40b5` |
| `RQ5-RQ6-specification.md` | `docs/RQ5-RQ6-specification.md` | 24225 | `6f43ed0411c25ae03cd6d4150989d0f8fd284ea2d05ac62dfe7a2735133faa2b` |
| `tier1_novel_sections.md` | `docs/prereg/tier1_novel_sections.md` | 33266 | `cc1eee7433cedc29e1e83520d02301d7c1748506167a764778a30cf9e6834c3f` |
| `tier2_novel_sections.md` | `docs/prereg/tier2_novel_sections.md` | 90061 | `8f5275b46766de771bcf4bc89a1f22d446a8021087529da35933e6f5c60462a6` |
| `prompt_golden_reference_v4.json` | `data/pre_registration/prompt_golden_reference_v4.json` | 23046 | `1e43d9c949e8940b983f8738b65b94cd6e638dabad95c7922d2bcf3cf6e33196` |
| `v1.json` | `data/pre_registration/v1.json` | 53001 | `fe9e52c3a776cefc43a21f7ea3d346ab34dd8bf79e61f0f28993d45236063681` |
| `deposit_registrations_and_rulings.tar` | `git archive` of C | 1699840 | `6272c0cd59185b716703491f8aa7295700dc10ec0585aea5b6b1c6aca9c6f241` |
| `deposit_evidence.tar` | `git archive` of C | 37048320 | `5607cd8cf8098df33ff5bc38ed6c5f08b419820795fca25e5bda8eaaa6555aee` |

## 1. Registered texts

5 files, 284,560 bytes.

| Path | Bytes | sha256 |
|---|--:|---|
| `docs/METHODOLOGY.md` | 22973 | `876473fcb7ccd58f220cb8c63ffd90ebe74e50db284fd2e567768b324defc3f1` |
| `docs/PRE_REGISTRATION.md` | 114035 | `4b6f027fa5d8d405ed34224dee0e2728872b8b9ecb7f89b4c750b36d70fb40b5` |
| `docs/RQ5-RQ6-specification.md` | 24225 | `6f43ed0411c25ae03cd6d4150989d0f8fd284ea2d05ac62dfe7a2735133faa2b` |
| `docs/prereg/tier1_novel_sections.md` | 33266 | `cc1eee7433cedc29e1e83520d02301d7c1748506167a764778a30cf9e6834c3f` |
| `docs/prereg/tier2_novel_sections.md` | 90061 | `8f5275b46766de771bcf4bc89a1f22d446a8021087529da35933e6f5c60462a6` |

## 2. Machine-readable derivations

2 files, 76,047 bytes.

| Path | Bytes | sha256 |
|---|--:|---|
| `data/pre_registration/prompt_golden_reference_v4.json` | 23046 | `1e43d9c949e8940b983f8738b65b94cd6e638dabad95c7922d2bcf3cf6e33196` |
| `data/pre_registration/v1.json` | 53001 | `fe9e52c3a776cefc43a21f7ea3d346ab34dd8bf79e61f0f28993d45236063681` |

## 3. Incorporated registrations, PRE section 3.11

36 files, 402,196 bytes.

| Path | Bytes | sha256 |
|---|--:|---|
| `docs/amendments/phase_b_boundary_amendment_2026-12-01.md` | 8223 | `c2beffec793e9858eddbbf6ce3b33a6db723721d915dc4d3ea2c72c861e76fbc` |
| `docs/amendments/phase_b_boundary_amendment_2027-01-04.md` | 4445 | `879adb3d804623a17a664cd881cce8cca657de458ed150db3e399cfe83259d22` |
| `docs/amendments/rq1_estimand_amendment.md` | 6591 | `dd51dc41bce1f01cc161fd03cdb33b8ddf705e903ba7d7026fc04b8e79a3449f` |
| `docs/amendments/v4_component2_rendering_amendment.md` | 8073 | `8e66b28c769856d7bc314afb590c620eb5577f3f2468df5dc2ee028f6888b1fc` |
| `docs/registrations/account_level_fee_allocation.md` | 7293 | `57c03b38868363aadb67be441fd8f31c9935092d003b19f74e30ecfd1b139b1d` |
| `docs/registrations/activity_metrics_scope.md` | 4948 | `33d513fd61df0ad2188d6e0848b5680c815378701442d795a28966d8d5e882df` |
| `docs/registrations/api_call_timeout.md` | 8308 | `e6173f797e5d83339b8b2f6f5292ea99d1035b5579909886797b8a470c66b895` |
| `docs/registrations/api_configuration_verification.md` | 10483 | `8b0f1cb763f57754d335f99efe66b14d5ec5d10c2f79d6c1ab45e0c9ca46f88b` |
| `docs/registrations/below_venue_minimum.md` | 3035 | `164f6dd77e61867f79e780b0de175d6e0fa855a2100eabb3db09eeb3b13fe706` |
| `docs/registrations/chain3_placeholder_resolutions.md` | 11150 | `d9b3a04b321949f425bfe84cee95984f12705d856d8ac79adeaa31b55939bbcd` |
| `docs/registrations/claude_pin_class_ruling.md` | 8820 | `2c51791e91c249185a1433a44ae059722ec6e09eba44840a2d9223ff30e99eef` |
| `docs/registrations/cohort_refresh_ruling.md` | 16057 | `f6aa5f8c4d132686cb6a2a41891c2f2dad7c608de19cb079aea4edbc1b41e6f2` |
| `docs/registrations/corporate_actions_and_lifecycle_monitor_ruling.md` | 10769 | `b31e60e2bbb77f4d4d68b15d948d59375a3304903f72c1652eb4bde8c7a25f0a` |
| `docs/registrations/cutover_reinception_finding_2026-11-04.md` | 11725 | `ee3a8b621e29998650a068367c22fab1342a8c4f21a8bfa00490ccb5603c6a62` |
| `docs/registrations/cutover_surface_sweep_2026-11-05.md` | 5847 | `b63ffa59c5aab38f9ade6e8c39163ae22af994b51811f692555445b65643fbe6` |
| `docs/registrations/deepseek_fingerprint_event_ruling.md` | 6126 | `72324be2dc77436d732ed938b3074a5e9641b4b73d531e10d0d6c1a7a9898ba2` |
| `docs/registrations/deposit_R2_branch_and_measure_resolutions.md` | 10300 | `60a6c0c31b0f7f2ed9c25ffa77e975b596880a4ecec70b9bfe0ad5d6468da681` |
| `docs/registrations/dividend_build_rulings.md` | 8060 | `9228bc29042627ceb5f9c6c03fa3afcf452a44dc27f768f75046484dc534d90f` |
| `docs/registrations/eod_stop_record_and_evaluation_ruling.md` | 13331 | `a1c086cc51829e9c5613d4474a7b8f469d9e09936f2c8b1b6ede793beef66043` |
| `docs/registrations/executor_sizing_floor_ruling.md` | 11904 | `3d2b9d7b049f9000cc37b15f32e79f36150e621c1ae6bc53931e144833023583` |
| `docs/registrations/gemini_successor_disclosure_ruling.md` | 5720 | `44346494d07b971d47abddba25ea9917102a55ccb75e0ad31d209b6ae3588d19` |
| `docs/registrations/ghost_position_ruling.md` | 23037 | `3ecae5a4379e5526f66f57b1da0af43c24299e3f246b7632f5055f153ed21629` |
| `docs/registrations/identity_monitoring_table_v3.md` | 9227 | `1ca2f5d625f08062ce1ee9ffd62f58f1ce1f856180020ff4492829377708ed04` |
| `docs/registrations/market_data_window_ruling.md` | 19716 | `4dc4f6e870eff19658daa78761f7ae5c02344d0814440ddf59a33bb5380430dd` |
| `docs/registrations/output_budget_equalization_ruling.md` | 14065 | `ad8b73b03ba92c23236364c84572abfd7fdf178f7d623d934f92eed455937f74` |
| `docs/registrations/paper_epoch_retirement.md` | 12566 | `edd9bdf62b347e2a5d8aed9a86f353e14eef601801670449118b658e44b8af34` |
| `docs/registrations/price_validity_and_source_ruling.md` | 4750 | `3fed0a6be69b374ef174a050efc33117605f1ad134a9c85ac5b866d1f7127965` |
| `docs/registrations/r4_notes_gate_a_and_repair.md` | 12932 | `498bbccc5fafc5ac466cdcc714def18127fd037a5d4016637be366d0bf6592bb` |
| `docs/registrations/rossi_review_rulings.md` | 29259 | `83cc4333d18609999dc7da531a1f0ffeecc3e4155b6785e2b59538ec2868ad31` |
| `docs/registrations/rq1_cohort_reduction_and_decision_domain.md` | 19161 | `b564918a0dff4fb95ceb3eb2e99fa4939ea73a72fe2b90d55c890a82645037ef` |
| `docs/registrations/rq6_harness_and_call_input_retention_ruling.md` | 10590 | `e30b4d0f05475fb832341ad69d7f263326ca4e66ac34d48c3d70f33ecb43ccab` |
| `docs/registrations/spike_rulings_parity_wash_barrier.md` | 12640 | `d1048d8faf044452b367512f8b45b3e9c8ca90d9d04f8faeb664cc825be6b6f2` |
| `docs/registrations/tick_admission_guards_ruling.md` | 37507 | `94a558c8fda20ac2a8a80b72cd0c9f998053d723c60a0733bb953ba823ff59d4` |
| `docs/registrations/v1_json_binding_ruling.md` | 2107 | `7c824af0220fb0009ff8a4805377f33cee72bc50048b93a87ba69958d31252c5` |
| `docs/registrations/v4_verification_rule.md` | 6843 | `610e45efafae3d8e8bcc662cb689f725ecbd34b9aac56103c039899d16f2b8ea` |
| `docs/registrations/weekend_batch_2026-11-07.md` | 6588 | `2ed72976e488669218da8295619d9811eb691ba4819b6bef9f8755e8712fe761` |

## 4. Incorporated rulings and records, PRE section 3.12

48 files, 295,054 bytes.

| Path | Bytes | sha256 |
|---|--:|---|
| `docs/ops/config_verification_2026-12-17/config_verification_record_2026-12-17.md` | 12756 | `30cd443bb98f2a72f33b304b9744c5a400f9d0b2958a175186067a570f483fcd` |
| `docs/ops/research_rulings/calibration_bound_amendment_2026-11-21.md` | 1669 | `696527dd49166ca27ba866b97050a6134da67cba22312acf16b608c4d2beb9fe` |
| `docs/ops/research_rulings/calibration_contingencies_ruling_2026-11-21.md` | 8040 | `4a894a34f3e727d146b79416025708348ab91a0b67ddfbd4162ef3d9f325dcce` |
| `docs/ops/research_rulings/calibration_increments_ruling_2026-11-23.md` | 2455 | `110cfb347814590282804fbd0a54cf35390818d9ef445318413fa9c9847b821d` |
| `docs/ops/research_rulings/calibration_outcomes_record_2026-11-26.md` | 9416 | `c2128549d76e76c0e5edbc2fc93a9ba14d7af79c92695d927b0ac46bf11ab7ec` |
| `docs/ops/research_rulings/calibration_outcomes_rulings_2026-11-26.md` | 6102 | `5cabeac83dd866c970d057b8727e6771547ba920b58181966227251bef4f2c18` |
| `docs/ops/research_rulings/deadline_overhead_ruling_2026-11-22.md` | 4019 | `6f3c9cfea4d116389b6a2ea6165db9e5e5c5fe5294d951c40ffde34c9faae90a` |
| `docs/ops/research_rulings/drawdown_halt_defect_ruling_2026-12-15.md` | 6453 | `64fdd7ec38d6d7fe412d47b579beb87c63b88ac139c6084f835b4a2923831b0e` |
| `docs/ops/research_rulings/fee_modelling_principles_2026-12-10.md` | 3907 | `d8438d39e1b31ae70b93c1fcc1a8d2e8a93a94b5411c4392fc342ec2b7f31a12` |
| `docs/ops/research_rulings/fingerprint_rotation_ruling_2026-11-22.md` | 5513 | `2049d459ee4aefb8c3ff634a865fe214b03b1c9a9fe111b278405e9a165aa341` |
| `docs/ops/research_rulings/google_arm_identity_event_rulings_2026-12-15.md` | 8159 | `cb2c9db445a182f565aa039fceff8ddf4d8bc52fc105ebabe0a0513792834a16` |
| `docs/ops/research_rulings/grok_cap_and_argon_reasoning_ruling_2026-11-27.md` | 4615 | `121db64ab47d4f727703c80cbd5ced259dd5d5e9efe24b550e4b67303edf4e1e` |
| `docs/ops/research_rulings/h_res_24_rulings_2026-11-30.md` | 10275 | `6a1bdf6b906be26442148b2b87220d9e34d1f923962f8ac3baa13b24d47756bf` |
| `docs/ops/research_rulings/h_res_26_rulings_2026-12-01.md` | 5889 | `c4fa92aa6ff65067aa254ac7308367ade498a7cd3ae7c4c3b53aeee12873ffa9` |
| `docs/ops/research_rulings/h_res_28_rulings_2026-12-02.md` | 8767 | `2c12749fad4f85c186ce3f8d63b6b05bff4557a664e1a7ac13efcbffcd4c98ee` |
| `docs/ops/research_rulings/h_res_35_rulings_2026-12-04.md` | 13494 | `9fb5f7b9a0d733270b50fdbf41ea3817a9474559cdc9136e51f00455134c6d5f` |
| `docs/ops/research_rulings/h_res_38_overhead_ruling_2026-12-04.md` | 3962 | `9eae0c1c7d01ff120e98938af16dd163c7f956dcb31ef70ceaf20b9d8a59d6e0` |
| `docs/ops/research_rulings/h_res_40_argon_and_comparison_ruling_2026-12-05.md` | 7128 | `7d6cda0f71ec3998911d2aa1a2f08f9e76c16f0e2f3e38fb04a3f66ce32b9f7c` |
| `docs/ops/research_rulings/h_res_45_rulings_2026-12-07.md` | 11624 | `998eabde04be13e8ccb83598bd926aad94a08d2bd14c0218024a37a3a7526e0a` |
| `docs/ops/research_rulings/h_res_47_overhead_exceedance_ruling_2026-12-08.md` | 5146 | `e7ac7c6dea27c893c2eb1045793ecfeba789b592ffba09d8ed1ca85f732365e4` |
| `docs/ops/research_rulings/h_res_53_rulings_2026-12-10.md` | 6325 | `de71ff8cce499659fa891387b99c663934ed9210a6b69b12e92d180dd7765790` |
| `docs/ops/research_rulings/h_res_57_rulings_2026-12-11.md` | 6934 | `2cbad8eab37fbfcd6782d071e3ea9b7a3b037e4b56e9d68c0ffb9ff8f612bb3c` |
| `docs/ops/research_rulings/h_res_59_60_64_rulings_2026-12-12.md` | 8175 | `8363219dde20f29d5a88421351e7e58c5e47ecd913db0dc6e00c38c317ca2dde` |
| `docs/ops/research_rulings/h_res_62_conservation_audit_rulings_2026-12-12.md` | 3863 | `12c162c7896cc6d1147c1dca99a0d818fa727482fcef375c129f8d922cab9877` |
| `docs/ops/research_rulings/h_res_65_claude_anchors_correction_2026-12-12.md` | 4181 | `0d392526fec2fdcad287e33f6864319e5b9afb2865fb1e8752e646ec91813bda` |
| `docs/ops/research_rulings/h_res_76_78_rulings_2026-12-14.md` | 5982 | `9c8576cb74b19bb52f72a47e85fb1c6f5b65fc99162a1c2f7707d20ee797a596` |
| `docs/ops/research_rulings/h_res_88_rulings_2026-12-15.md` | 8130 | `0c102d0b9c335427383e24d30f062f2df67c8ee55055dbe053532a8098be566b` |
| `docs/ops/research_rulings/h_res_90_rulings_2026-12-15.md` | 6427 | `7bb5ef2c63187218e98d98704589dd9a95b48a863f7ad1e2ce5638222bfae00f` |
| `docs/ops/research_rulings/h_res_93_rulings_2026-12-15.md` | 6887 | `ab05c37823a72a713718b58411351e8b61707e14b2a241e6e5e56429d90c0b89` |
| `docs/ops/research_rulings/lifecycle_and_identity_ruling_2026-11-22.md` | 6871 | `e0a0161f40803795fa0344f1e51d986452ad8e62e7045f09c9f7a3c366052f99` |
| `docs/ops/research_rulings/news_coverage_disclosure_correction_2026-12-15.md` | 4139 | `a5e8e50220d29d9ddb0b22d6f75b97de6b8b918dfe2dda7c8e2ca8a18ba5a6bd` |
| `docs/ops/research_rulings/pilot_timeout_classification_ruling_2026-11-23.md` | 3426 | `41a0b51195151a435cccb1ddd48bae8c75c3a3cadd1c731f21f699495678a311` |
| `docs/ops/research_rulings/pilot_timeout_count_record_2026-12-09.md` | 3810 | `b9ecf1e557441cd19f97d2792d84b9310275bdbcee7dbeef4e8c5dd7f3ed675d` |
| `docs/ops/research_rulings/pilot_timeout_groups_record_2026-12-09.md` | 7448 | `34992961ec78f811837633f9528946545bc1ff8725323e6b5b7b2b7239430c97` |
| `docs/ops/research_rulings/probe_documentation_reading_ruling_2026-12-13.md` | 3752 | `b6b43e0017bbf96db9f0d4f0230dc86d9a4f03cb2a592c2cee52a0c774075baf` |
| `docs/ops/research_rulings/probe_outcome_rulings_2026-12-13.md` | 7084 | `64ad386a9a7e58c7dd7dea1930b83c8fa068e5b7fed76b63baecccb51d1d24cc` |
| `docs/ops/research_rulings/probe_recomputation_record_2026-12-13.md` | 3603 | `b21626ce201c7395c15a4c193eb0f0fbfa439ec597717fd89cf8367e237bdbab` |
| `docs/ops/research_rulings/reasoning_allowance_limit_ruling_2026-11-21.md` | 4106 | `fc937284de1fe8f49522e97d8e1b7a99d66d0674be30859811c059cceb2f8216` |
| `docs/ops/research_rulings/replay_environment_ruling_2026-12-03.md` | 3438 | `9929abcba5424b3d44c29c58a83fd5b17b42ce1903d728457d7a992049c5b7f4` |
| `docs/ops/research_rulings/replay_environment_ruling_2026-12-03_correction.md` | 1768 | `1ef6f29fb7a2c3745d066a42eb0596f5ff62d0699236cad0388a058acc47f5cc` |
| `docs/ops/research_rulings/replay_outcome_record_2026-12-03.md` | 4145 | `80891cef30939740d5e7ec82c03f9047760607256387c6b9b59ee960fee9da23` |
| `docs/ops/research_rulings/send_omit_measure_and_finish_reason_ruling_2026-11-21.md` | 4700 | `e23dc0999580990d23afb7675fa1d955d9f9d0da6f96c301ab9f64c0d5696dd5` |
| `docs/ops/research_rulings/slot_identity_guard_ruling_2026-11-21.md` | 4309 | `336c0da5b2ee723f7380a311f90a403ca32e9422e60fa4f16bc61cdca67c1bf0` |
| `docs/ops/research_rulings/streaming_and_send_omit_ruling_2026-11-21.md` | 4831 | `19f67271835949ea3805ef897fcf65e960cd9a06d525a4338a558762b616127c` |
| `docs/ops/research_rulings/temperature_honoured_or_ignored_method_2026-12-04.md` | 6342 | `4a83f4198f2972194fd2cc4e8f2e318d2b1ed56c2f9ff75d08c0383697096422` |
| `docs/ops/research_rulings/tick_deadline_and_calibration_rulings_2026-11-21.md` | 9020 | `a44473aef9abf99fd6585e93b0e66f6258baacbb3ccb8360875e0b3b1684b606` |
| `docs/ops/research_rulings/v1_json_values_ruling_2026-12-16.md` | 9610 | `e59c181164bc0d1ca496dc408d501e31a02b9a8cb6dbfeb8bf658dc828c19e88` |
| `docs/ops/research_rulings/xai_probe_followup_ruling_2026-11-22.md` | 6359 | `30845cb4b7d8c1b0b25720d3239e0ba1d3a33f9f0b351db3c992232106298e0c` |

## 5. Files the registered texts rely on

15 files, 914,641 bytes.

| Path | Bytes | sha256 |
|---|--:|---|
| `config/settings.json` | 19521 | `2c5ecd90802fe471de080859820a1612221d0896b0f8faef6aeac7961992ea28` |
| `config/universe.json` | 6847 | `8840b2c26e1f059936b11d4ee82ee6de335c39230f389eb887e3fdd3ee510bde` |
| `docs/Gemini-selection-bias-characterization-and-per-RQ-handling.md` | 8614 | `8720013eea43513430431f895064b5fb3d69f9fc8d564f74981a138577570e00` |
| `docs/broker/broker_confirmations_2026-08.md` | 29588 | `ba28f809ba2cb425992a223ff50ad0df86e8eb225a06ebd057263ae1cab0a742` |
| `docs/ops/config_verification_2026-12-17/build_record.py` | 12261 | `6f22da1353d0caf79b500f7991c6973c1a2a45fbacf1db717a675f24f7d992fa` |
| `docs/ops/freeze_material_2026-12/build_shakedown_per_call.py` | 2693 | `5b91c581e67a736876b1cad1bfe8f78cb2bcdcfa170eb8a2a0d3420c930efdea` |
| `docs/ops/freeze_material_2026-12/raw_usage_hashes.txt` | 63438 | `0ac2d1903ccebc24ca7c960b179dbbbf27d2d4ba2178948eebe9eabd1f848780` |
| `docs/ops/freeze_material_2026-12/replay_calls.csv` | 115231 | `f7d5ee2296e75e8813eabd4f89674e813bb765ab4d93eca6bbf19824d62ab2b0` |
| `docs/ops/freeze_material_2026-12/replay_summary.redacted.json` | 34513 | `ad92b6ea03b1ee59dd9d091c7fc9b13fb8b16f8e8e16889adce17eef2b22d655` |
| `docs/ops/freeze_material_2026-12/shakedown_per_call_2026-12-01_04.README.md` | 1802 | `20b3df02f1e18355a4b57224be2606ddc5466af742ce59793ab889af3770146e` |
| `docs/ops/freeze_material_2026-12/shakedown_per_call_2026-12-01_04.csv` | 69886 | `1317ce05a52222ba6c9c1a440c9c103e46549408a0a8edccf9341fdf87e541a6` |
| `prompts/v4.txt` | 6643 | `fbba04e1a558bab43cb35a52a22f5935dc16e5ddbf9e514889fdcc56f331e703` |
| `requirements.txt` | 1633 | `ff8fc2e2eac02038a0bc72997fe31ae8e095c040daca709179b9a9abb04fa710` |
| `scripts/check_incorporated_registrations.py` | 3502 | `e802dba24b55630cd1c9b2e44d5a1ab2e3e1a1078fb8cae43cd07171ee6237c1` |
| `scripts/phase_a_integrity_ledger.json` | 538469 | `f0fc47594c78ac1c3b671d0ded4ac3c22f247618fd8b38fd8927a302e562a869` |

## 6. Evidence directories, every file

698 files, 36,508,254 bytes.

| Path | Bytes | sha256 |
|---|--:|---|
| `docs/ops/adapter_probes_2026-11-21/MANIFEST.json` | 17212 | `35a0a8d1a7a68309e37b5d5b53513e190cae30e0e908acbf028cd5456af32ced` |
| `docs/ops/adapter_probes_2026-11-21/claude-opus-5-5.json` | 7276 | `8227309dfba216aaf4141eea4fc260f4609f000da0b612a7096d5c7291abfb03` |
| `docs/ops/adapter_probes_2026-11-21/claude-opus-5-5_round2.json` | 9229 | `8cec6749ff0fc0ba5508b71140a320856ba8b3555ab4aab6d5e30da62743efa5` |
| `docs/ops/adapter_probes_2026-11-21/claude-sonnet-5-5.json` | 6758 | `f7028bcc6af72bf5d1c44bb57531413ede3e02fe63d78a7f5b39a211ec028f45` |
| `docs/ops/adapter_probes_2026-11-21/claude-sonnet-5-5_round2.json` | 9386 | `a7ad69bd754194a07b55ae01d7c285a1ebbbe5cc1cdb2a9099c932b765190ae0` |
| `docs/ops/adapter_probes_2026-11-21/claude_5_5_equivalence.json` | 7329 | `3bfb1b972ed1445ea90d9139cdaa2772e2454f20c9529ff94872cd39ba06fc2a` |
| `docs/ops/adapter_probes_2026-11-21/gemini-4-argon.json` | 20488 | `10dd262d5d5d101ba4eee24f9209125af24e5bcb9f4f3c863bb6c58961da5662` |
| `docs/ops/adapter_probes_2026-11-21/gemini-4-argon_equivalence.json` | 3480 | `35871e7b0e42c3d0100a0531f94905f4ac2bdc1bd5080fc900f0d281e24c68d4` |
| `docs/ops/adapter_probes_2026-11-21/gemini-4-argon_round2.json` | 9888 | `474bb6bb2929dc231ad77674decad698be5e66dc1592f5dc2f0ac79215334c82` |
| `docs/ops/adapter_probes_2026-11-21/gpt-6-astra.json` | 11142 | `7e98c6f617e9a4a267ca0eea39862f225b6a5aeeff142b8af9cd88ecb936e5a7` |
| `docs/ops/adapter_probes_2026-11-21/gpt-6-astra_equivalence.json` | 3445 | `920e6cef68cf1805f1a4d0b357dc2afecf6e6bff55a4e025e8056a1fb3a6e6f7` |
| `docs/ops/adapter_probes_2026-11-21/gpt-6-astra_round2.json` | 11255 | `714d0939458e5b5eb7107332a84cc4eea02e1bbee4a44bff1ddaed9bce606994` |
| `docs/ops/adapter_probes_2026-11-21/grok-4.7.json` | 9548 | `7cc3424c715c0f5bc999e41ffeb7076b35adfe7b816c55fcea7734dbe6fff462` |
| `docs/ops/adapter_probes_2026-11-21/grok-4.7_equivalence.json` | 3463 | `195c7af57dc18353c2dc534bcfbdd482e268bbfae0ee1754f5883e60feceb47b` |
| `docs/ops/adapter_probes_2026-11-21/grok-4.7_round2.json` | 35588 | `7723c1532ed29666e3bbc67bed60cdd7c0ab3f473eb18390d0fb6a75af0df322` |
| `docs/ops/anthropic_docs_2026-11-18/README.md` | 3151 | `beff5f0cfcecfe61765c8fc1312d1bcce58944d3e3015005d6ae503e1b43ebd8` |
| `docs/ops/anthropic_docs_2026-11-18/model-ids-and-versions.md` | 4923 | `821abd1b54ba7704c07c9fc7337e42c58f53da2fbd9956fd1fce3f307a3958bf` |
| `docs/ops/anthropic_docs_2026-11-18/models-overview.md` | 29196 | `d5d0ec8acea9cde0b2a218c7ab4224e6be514b8a04fc995c0e08d784ded3da8e` |
| `docs/ops/anthropic_fable5_launch_2026-11-18/README.md` | 1882 | `259be974446ffe6813380fd2bebf4fd9e3e648791bc87e5383b62230f18356f8` |
| `docs/ops/anthropic_fable5_launch_2026-11-18/claude-fable-5-mythos-5.html` | 257490 | `8fa7a0ac5409849e4b04394d8ae8b4f19061cc48419c8327719f51a3fe1bc83c` |
| `docs/ops/calibration_2026-11-25/.gitattributes` | 97 | `67f72df601bd1cbb001c28cfefc3c0f2d9f0a25fed29ab3d91e1c46b7d01dd1d` |
| `docs/ops/calibration_2026-11-25/cb_argon_calls.jsonl` | 246241 | `0afe85f7da8ac065fb1d7305638298f84635b4e012412a2468c724f5e445e85d` |
| `docs/ops/calibration_2026-11-25/cb_astra_calls.jsonl` | 243513 | `2a10544a3a12d10ce2a4538c345faf4e89bf9dab32d47cca5abcdde3597d4def` |
| `docs/ops/calibration_2026-11-25/cb_grok_calls.jsonl` | 294231 | `f609fce1b7c467fd4315d3aaa852f7a7232323590f478080836aa2184880fead` |
| `docs/ops/calibration_2026-11-25/cb_opus_calls.jsonl` | 256754 | `6ee3a2a0c7d7347938b97467b5c48a0595362c64c1d38ed62f0b524d0ba33036` |
| `docs/ops/calibration_2026-11-25/cb_sonnet_calls.jsonl` | 257273 | `168de3b290fffff06b4fa6e13c28fc218ec35e204d109f9fda57bccc4dc46e56` |
| `docs/ops/calibration_2026-11-25/night3.log` | 758 | `234b3a975140b0f92be95da9b1ffc3ad1573694ee3902a196242c8c90ed385e0` |
| `docs/ops/calibration_2026-11-25/night3_stderr.log` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `docs/ops/calibration_2026-11-25/night3_stdout.log` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `docs/ops/calibration_2026-11-25/rerun2_2026-11-23.log` | 833 | `593de39bfa86e47e13f37e3891c968541bb3616d8979d6f62999958bffab56e3` |
| `docs/ops/calibration_2026-11-25/rerun_2026-11-23.log` | 2808 | `9ff3dc42318aaf08f078a898182385f4ddbbac781644aed73ce8b61f6f125f88` |
| `docs/ops/calibration_2026-11-25/run_2026-11-23.log` | 2718 | `0745ab45fcdd3421060857b65e7e94ba5a54190f5ab56333db471ba218009b50` |
| `docs/ops/calibration_2026-11-25/run_2026-11-24_cb_argon.log` | 2414 | `9e9fc12dc0c0e10bb2ddc9fe4446aff4bd06e86946c11f5f0ce1baa4155ead80` |
| `docs/ops/calibration_2026-11-25/run_2026-11-24_cb_astra.log` | 2420 | `05b1eedcfe8df4c20411c148e3d96b8aa2e2c6f280f392db6f2112622487484a` |
| `docs/ops/calibration_2026-11-25/run_2026-11-24_cb_grok.log` | 2526 | `6921c375344a186d87232604f2aed8bdc23461a5647712a15098321102d67865` |
| `docs/ops/calibration_2026-11-25/run_2026-11-24_cb_opus.log` | 2411 | `23956659821c2bdc9edab20f8287266fde4b4450d9660f1f8ea74933f29a57be` |
| `docs/ops/calibration_2026-11-25/run_2026-11-24_cb_sonnet.log` | 2429 | `6a65b000d6a778d4ad8264914aa525132ca8cbe0d8042482a956860fbf454fc5` |
| `docs/ops/calibration_2026-11-25/run_2026-11-25_cb_argon.log` | 819 | `93aee6b45028b056001f91843687cc74fac1100f0d0f2a68da3018b511e3792f` |
| `docs/ops/calibration_2026-11-25/run_2026-11-25_cb_astra.log` | 821 | `b5b12b7ab8de9a9936d4e0b7bda1c56ae1b17ef62fb4d71ab5eb921462bb3a26` |
| `docs/ops/calibration_2026-11-25/run_2026-11-25_cb_grok.log` | 858 | `8af3594369162f37c2fc37658c25897c883cef1f30719797fa58dfd178ab1f06` |
| `docs/ops/calibration_2026-11-25/run_2026-11-25_cb_opus.log` | 818 | `49038031263df9b8f387d51dcda8e6ec8abc7a36eafc494a5f5a51504d43a584` |
| `docs/ops/calibration_2026-11-25/run_2026-11-25_cb_sonnet.log` | 824 | `eeb1ed9b09256eea5db38ecf6b5315420062587dd9f3c0250ceac776acd5f80a` |
| `docs/ops/calibration_2026-11-25/run_2026-11-25_rerun1_cb_grok.log` | 856 | `374a3a888db84ce6f3c1535239625ed422b6edf605bd37c853e8724ac2ac1ee5` |
| `docs/ops/calibration_2026-11-25/run_2026-11-25_rerun1_cb_opus.log` | 816 | `3e4a320d098662df9f4d25ac7e5adbade926b8e1314d90e696f8244b145e6963` |
| `docs/ops/calibration_2026-11-25/run_2026-11-25_rerun1_cb_sonnet.log` | 822 | `4f73ae51bc4a40f60bdced783c6aaffd593b4659647601f403f5a61a6ae1c825` |
| `docs/ops/calibration_2026-11-25/run_log.jsonl` | 9688 | `fc37e2055815bb52abfda63780e80372fecc024526fffe06ad7a8c5b1ef47d33` |
| `docs/ops/calibration_2026-11-25/run_meta.json` | 834 | `3d38682d86cea9eb1c0141d05bb47503a2a9ce016e624565d904823bfc5c872c` |
| `docs/ops/calibration_2026-11-25/runner/SHA256SUMS` | 320 | `606e6d33e656669dd54cebbed9fed8a00d29737b8c927f2756772805673df2a8` |
| `docs/ops/calibration_2026-11-25/runner/calib_night.py` | 3267 | `8250ef009acaabe2afa9e60cfa540fb280fcbfa7a315c586a0d866c33585da5e` |
| `docs/ops/calibration_2026-11-25/runner/calib_night_v1.py` | 2951 | `53903e99e02b7c62ffa6148c23d006085bd63261785c527fe52763869a06cec9` |
| `docs/ops/calibration_2026-11-25/runner/calib_run.py` | 665 | `8597c07af5e6030ec37ba4a81b6d4c7ce97d491927521f289169d459004c9f36` |
| `docs/ops/calibration_2026-11-25/runner/night3.py` | 12038 | `a3a4b5098980fe60088f66f5f603cd1a22e167ea3124ed021c137db2199a5c14` |
| `docs/ops/calibration_2026-11-25/smoke_2026-11-23.jsonl` | 3492 | `aaaaae410ebc33cfe335f9b8ea18208b5372576412dc904cb8643dd42bd475a0` |
| `docs/ops/calibration_2026-11-25/status_night3.json` | 3270 | `ecf70fdfa948bf0ae5e61dd5c463190f11d0f5ff6bb892c7ae6c8ec772c5039e` |
| `docs/ops/calibration_2026-11-25/summarize_2026-11-25.log` | 2251 | `0e77f087940b7e5285b381f697853bc3b8da8d3e007c53bec669fe3a8dfeefbf` |
| `docs/ops/calibration_2026-11-25/summary.json` | 55452 | `5fabe3b687909886c756d25d2dc8951092be746e62083a7dd44cba54eb5e367e` |
| `docs/ops/calibration_2026-11-25/watch_2026-11-24.log` | 1700 | `fe6a9013ab4b17571b054409d389938997efa42d5807eba2c556e3342e05b51c` |
| `docs/ops/calibration_2026-11-25/watch_2026-11-25.log` | 906 | `ca99d1b8f24a949e560bf4875c2994bea0d9bcc6d2627c4714791b5a600290a8` |
| `docs/ops/grok_cap_demo_2026-11-26/MANIFEST.json` | 871 | `6863bef5c559045410c2a2b43cbb396da5e9d36dd00f57e5e65749b86875918f` |
| `docs/ops/grok_cap_demo_2026-11-26/records.jsonl` | 3160 | `ba75bbfc6efd5c004814d05137fc9c9eb0b516ffdd02fe218b4d49dee9282fc0` |
| `docs/ops/o2_2026-11-14/api_configuration_verification_2026-11-14.md` | 10255 | `fbc3a7b2f280aab4bec7717405d2d6da22ae1a3a3ec758a153553ca3c2a69bff` |
| `docs/ops/o2_2026-11-14/o2_probe.py` | 3438 | `74d1d3deb674164dafeb11453cf27496bcaa7ec3542d82c235f009d5085b71fb` |
| `docs/ops/o2_2026-11-14/o2_raw.json` | 12681 | `4d1cf4472d7f094ab0435fd08a18de48c16656a98b3301d1c9f5f55633b98af9` |
| `docs/ops/o2_2026-11-14/o2_raw_run1_nojson.json` | 11902 | `57a277b3d4296d0e42c513373e82075e7d30969c562552e4b26d36ff68cd7e4a` |
| `docs/ops/o3_2026-11-16/o3_compute.py` | 11622 | `ef61469af2810ae6a6a0bc611f37385ae37872b16cc423526880e2c49a344e16` |
| `docs/ops/o3_2026-11-16/o3_report.md` | 11125 | `4672ce2e5faf8483795f5eefe36b8166304d8d19300018226092576fb33bb429` |
| `docs/ops/provider_pages_2026-11-21/MANIFEST.json` | 6009 | `fb7ab3fc72e6ef79f85093e12a5fb200ce066d231cc94ab24b3faa167fd70f99` |
| `docs/ops/provider_pages_2026-11-21/anthropic_adaptive_thinking.html` | 730723 | `8bcf8dd4ef6e39d71ffbefcb004b4169f76a9338999553ce410ed253e46cb9f3` |
| `docs/ops/provider_pages_2026-11-21/anthropic_model_deprecations.html` | 482614 | `2832ecc669007579a2d5e57d9f35e775579a67232c40719f170fe821fa3aa3a0` |
| `docs/ops/provider_pages_2026-11-21/anthropic_whats_new_opus_5_5.html` | 509769 | `dd30192789b2c80cfbc0c5b93fde264a080c12984ba6e6737ee712008152da49` |
| `docs/ops/provider_pages_2026-11-21/anthropic_whats_new_sonnet_5_5.html` | 512901 | `1011566a0b67abac0a1e294c01eb79a164c09ec719a9a161d8a99a126dddb3f6` |
| `docs/ops/provider_pages_2026-11-21/gemini_api_changelog.html` | 110001 | `980346d29edd1feacc1bed0336d4ae4cc45889c8fcf07fb6a5eebb876d472fa1` |
| `docs/ops/provider_pages_2026-11-21/google_blog_gemini_4_argon.html` | 382771 | `f529a38b2c6e3c28fcdc609b3bb9949e3c26244d57910bcd34c2fc4121cf0815` |
| `docs/ops/provider_pages_2026-11-21/google_blog_gemini_4_carbon.html` | 368016 | `d9a891f2ae31852da6f465f1835e355c1184a619d384531290990ebd4b63dbab` |
| `docs/ops/provider_pages_2026-11-21/google_cloud_release_notes.html` | 336920 | `b0e4e6cb98e0677224880ba1325aa396f70afcbaaa09fe3b3e97812e6131d374` |
| `docs/ops/provider_pages_2026-11-21/google_cloud_thinking.html` | 633572 | `7309422adda271722ce9fde4a427a4c186821c71c99c1ca3f5872fa017bef011` |
| `docs/ops/provider_pages_2026-11-21/openai_gpt_6_astra_guide.html` | 446403 | `79118d66152ca09cf3702c24bb222e9e9fb7c6f3ed2296d6ef990c24c3096b7c` |
| `docs/ops/provider_pages_2026-11-21/openai_gpt_6_astra_model.html` | 506033 | `c58c7782c30b4f797d09982b06c334293d33a9e78e4501494793e3173e4852ae` |
| `docs/ops/provider_pages_2026-11-21/xai_grok_4_7.html` | 393889 | `1d0cfef023c2e7ec8c3e8f731c59fa2e780ab5beb22bf57cbe301c860b15a6be` |
| `docs/ops/provider_pages_2026-11-21/xai_reasoning.html` | 492069 | `cf573ee1adf66cb9f56b9da73b363debb16bfeab56f70992860162944a0799fe` |
| `docs/ops/provider_pages_2026-12-15/.gitattributes` | 94 | `4075eaada3b8d90112f965e991dccfe95d841090d9726868bbf4447f6596d5a8` |
| `docs/ops/provider_pages_2026-12-15/MANIFEST.json` | 9356 | `351afbf89f7143d83433592f204817ea73dd9be6d8650fe0812308c317c1306b` |
| `docs/ops/provider_pages_2026-12-15/README.md` | 986 | `692ae467d89d6c700dce86ee32759c4c4756f3e327c7cf28428a98a8827e0d96` |
| `docs/ops/provider_pages_2026-12-15/anthropic_model_deprecations.html` | 462465 | `6a38a2311f05cc819dfff2d118922da490eed0642935270a56c933ba15c59251` |
| `docs/ops/provider_pages_2026-12-15/anthropic_models_overview.html` | 633810 | `eb07ccb1e7aeca188f9f01659e558722d8d1921ceba17585a51062370c54a29e` |
| `docs/ops/provider_pages_2026-12-15/anthropic_release_notes.html` | 1172159 | `57713863bab47daca683cf3c3e7d1b680dfef7e15dbb047a75ce4f19c87f4896` |
| `docs/ops/provider_pages_2026-12-15/deepseek_pricing.html` | 29608 | `08489e909c61b5e491a1345644d25ae098ad692e1065df3d407efc2dea6f0856` |
| `docs/ops/provider_pages_2026-12-15/deepseek_quickstart.html` | 51288 | `ac94faf48d047ee6036faeed1da7864d894e9e11b0a528f6bc94adad1e4bd168` |
| `docs/ops/provider_pages_2026-12-15/deepseek_updates.html` | 60688 | `41f563e3d6fb8204db7056ccaca70e3984c694d5b555618b93ee38a96549f37a` |
| `docs/ops/provider_pages_2026-12-15/google_changelog.html` | 128528 | `bb7bbe00733d4514b52c0fa3e1f48feb5ab557c7dd2d21ad9dba48bda987c1ad` |
| `docs/ops/provider_pages_2026-12-15/google_deprecations.html` | 75987 | `4692c3671396b370a8b8e62e926280db7d1645d79e0dab647f1e4d5ea6dd1397` |
| `docs/ops/provider_pages_2026-12-15/google_model_3_1_pro_preview.html` | 51439 | `0232f6e59e1ea4ee744c8d9c07e7c3a99060795be68b61417425f895edf0bd47` |
| `docs/ops/provider_pages_2026-12-15/google_model_argon.html` | 50177 | `649850758d6ab8bc7ca37a76958b0c12e013a305556c4c9df95d91604011b767` |
| `docs/ops/provider_pages_2026-12-15/google_model_carbon.html` | 50925 | `13b5c056867c4bc3784d7a81306fc43f9b63fb5c0ed1d89744fab80b3dd3eae8` |
| `docs/ops/provider_pages_2026-12-15/google_models.html` | 73158 | `2c1a6284613d607d36cc4715b7bbf46f2d3e52429550121b9de634e92f47792d` |
| `docs/ops/provider_pages_2026-12-15/google_pricing.html` | 187179 | `3a4897009f13650a9dca01bbb506905f5d8efeaa80d013dd8fd660ed6bb0029e` |
| `docs/ops/provider_pages_2026-12-15/google_whats_new_argon.html` | 63933 | `939350d0409a6ee19b785317842c67b5c441a593747ba9cc9c2f0d2fc418052a` |
| `docs/ops/provider_pages_2026-12-15/google_whats_new_carbon.html` | 67960 | `f9cd81d4a12991e05a0fd410f847cfe4d2f3205ed27791b2c64dfae0ab95e731` |
| `docs/ops/provider_pages_2026-12-15/openai_changelog.html` | 609797 | `d2815811ec93c78b3971c7d41e9e9a5e224d343c385331d50df630a63b2b7b4c` |
| `docs/ops/provider_pages_2026-12-15/openai_deprecations.html` | 457274 | `830a692c934e30574bed63a3d16efdbd12cb53d9114306ea60ba5cce2a12de16` |
| `docs/ops/provider_pages_2026-12-15/openai_model_gpt_5_4.html` | 502540 | `ecc2443773ba8ce86dbb848af3672ac34930b04763bc124244fa155a0c31d2fd` |
| `docs/ops/provider_pages_2026-12-15/openai_model_gpt_6_astra.html` | 504139 | `e150a44e38082cbbafdb8996628a1859fe60b03dbd9cef674e2ccd8053a8a731` |
| `docs/ops/provider_pages_2026-12-15/xai_grok_4_7.html` | 266299 | `8faa6efec7c81a1cf1ca8c3e84d198ce21849b8dfe7d29232819d73274e17734` |
| `docs/ops/provider_pages_2026-12-15/xai_may15_retirement.html` | 228517 | `8faae0eddf3503f4d7d92c1cd155258ca630704cbb2b7221c588103a36ed86a6` |
| `docs/ops/provider_pages_2026-12-15/xai_model_grok_4_20.html` | 269109 | `526b5875e07ae09a1ad32548376f670be8e8e0010eb0741839cb2b6e09d71d50` |
| `docs/ops/provider_pages_2026-12-15/xai_model_grok_4_7.html` | 196307 | `d1375a6123807d4c6b85ca2e3dffd9803cb4fe8024593104aae2e7ccb13f6899` |
| `docs/ops/provider_pages_2026-12-15/xai_models.html` | 229877 | `dd19d93596a5ac9f7ca164958f5181499228ed91eefa73cc605056b093b13fd8` |
| `docs/ops/provider_pages_2026-12-15/xai_pricing.html` | 294485 | `ba0122d30cf46faad364a175408efef8e0ae77ff3d90983c0ba546b3c9276a55` |
| `docs/ops/provider_pages_2026-12-15/xai_release_notes.html` | 496117 | `71943c4f9712db9177d1b5903af93ff71d72ae229f9c5a3cec2fadb7a753f358` |
| `docs/ops/provider_pages_2026-12-16/MANIFEST.json` | 14105 | `b4587ff6a965146c022cfbcb5c5ef6f49d6299b3c9e6684993122ae6b5c20451` |
| `docs/ops/provider_pages_2026-12-16/README.md` | 609 | `0dccda50cd34d758b31225143eaacf6cf809701a0cd51d5e3fccb08d676c2b92` |
| `docs/ops/provider_pages_2026-12-16/anthropic_model_deprecations.html` | 480215 | `66bdcbf0a36a371db3d9b69b4dda60d472911bb94b40a6208f01c6bbab1e2148` |
| `docs/ops/provider_pages_2026-12-16/anthropic_models_overview.html` | 656586 | `87a9b7366036d877c2c2873da3ce81ee9b91f21b5e6afeb831c79f92ed6d9fa4` |
| `docs/ops/provider_pages_2026-12-16/anthropic_release_notes.html` | 1198611 | `cf9c52c5abb262404b1cb439736ce83ee67e5137b154a34579531c83501043b7` |
| `docs/ops/provider_pages_2026-12-16/deepseek_pricing.html` | 29608 | `010e213044832f0eda419b594529e3e6562dc0751e433dee488c6f658c069ae2` |
| `docs/ops/provider_pages_2026-12-16/deepseek_quickstart.html` | 51288 | `9019acd7aab820542864f0847fb75f3c2bbcb687328e2168d2550e9e0ec21f3f` |
| `docs/ops/provider_pages_2026-12-16/deepseek_updates.html` | 60688 | `cd7fc178aba680eae21fecb434a50cea5f94884e1b8a5361229fd00930e9b044` |
| `docs/ops/provider_pages_2026-12-16/google_changelog.html` | 131961 | `12394b784fc50a8845370932d32bf11f69e4cdccff97ee30f3d15b9e33090c27` |
| `docs/ops/provider_pages_2026-12-16/google_deprecations.html` | 77393 | `58ba1ce7fd0ae815160079a0da7e3145facb5829f46e45a9be472f2ade02cc40` |
| `docs/ops/provider_pages_2026-12-16/google_model_3_1_pro_preview.html` | 52117 | `837f28194c1548c5da0756d1bbc7f85dc34fd87e9815797e279edceb53f8db8e` |
| `docs/ops/provider_pages_2026-12-16/google_model_argon.html` | 45321 | `3bffada46e0304ab8aa55a215418163be3dab5b0a5911b3666adc0ff15beedb8` |
| `docs/ops/provider_pages_2026-12-16/google_model_carbon.html` | 51578 | `d70e8c244a2c065fe65d2e4ceeb34bc229d3e9cb0ceb62d28609deb535d1610f` |
| `docs/ops/provider_pages_2026-12-16/google_models.html` | 75409 | `e72df1f45edbb7bac3d0cf9a31dc42c2e6d68f8f2a4b78e6066d76f9b215fc25` |
| `docs/ops/provider_pages_2026-12-16/google_pricing.html` | 188246 | `baf152e7b2f163d1ea6b09976f578c716e233372867d13304280ebc95b2b71b9` |
| `docs/ops/provider_pages_2026-12-16/google_whats_new_argon.html` | 59417 | `a51e4a31a1322b6e2bf2c50ba97b67c8c379148a7e68696cd5bfab0d678a00c8` |
| `docs/ops/provider_pages_2026-12-16/google_whats_new_carbon.html` | 68907 | `a168c382f03cf7e4665f4e06b16de8267ac57bc5b6a9178339003361fe3c0376` |
| `docs/ops/provider_pages_2026-12-16/openai_changelog.html` | 613680 | `0568885b5fd563879d6bace2049aac8d51f562c5de8d38410edfc6774c346cbc` |
| `docs/ops/provider_pages_2026-12-16/openai_deprecations.html` | 457274 | `5783eb8226d23e521e479ab85fea9bd15e6c602cf0d6ac7fc1ed148c87aea4d4` |
| `docs/ops/provider_pages_2026-12-16/openai_model_gpt_5_4.html` | 502540 | `d91b59bfa9c2937313dde14d5492b11fe2004a274ff58a835990fb56c4a57789` |
| `docs/ops/provider_pages_2026-12-16/openai_model_gpt_6_astra.html` | 504139 | `e0ce3fd5a9238a5aca3c0535e1868454c7bcb31b66e9fa26abf9f75c479b8d02` |
| `docs/ops/provider_pages_2026-12-16/xai_grok_4_7.html` | 266463 | `ec4ce827630d521996f7a15ab6dbb77bc2631e244cb529d057e23229f3d93dcb` |
| `docs/ops/provider_pages_2026-12-16/xai_may15_retirement.html` | 228659 | `e83f643f21b66d5b7b576f232651323aecd90e818d0d074f0ca7d9ba2046b42d` |
| `docs/ops/provider_pages_2026-12-16/xai_model_grok_4_20.html` | 269381 | `4ad1521e38ed25ceb141c3614baf7422f783dead04a2e94ba4c4eed98b344e4e` |
| `docs/ops/provider_pages_2026-12-16/xai_model_grok_4_7.html` | 196451 | `a119bd5e12ac67be2ab178b1f3268b2822b5f6744c57d2b5631f35bd912575c5` |
| `docs/ops/provider_pages_2026-12-16/xai_models.html` | 230020 | `81d59f4fc3ba38aba348fd78c137da3b1efc803029edf1adf94c27ba69473b7e` |
| `docs/ops/provider_pages_2026-12-16/xai_pricing.html` | 294627 | `6fc45b8be0edbb72c27dc87ed7bf23cc084de022084cb99b5988da68f1e0853d` |
| `docs/ops/provider_pages_2026-12-16/xai_release_notes.html` | 496212 | `c84ee13165e91bdafd62ab452a87eb8a117126478d5e613f843ebef304611e2a` |
| `docs/ops/provider_pages_2026-12-17/MANIFEST.json` | 14105 | `dd94ad3ababa13712d42db5cbd30e9c13dcef9bb1a1853708f61f2ad7cff800d` |
| `docs/ops/provider_pages_2026-12-17/README.md` | 609 | `485eab4ab1513c5042e8487e001880cf0528e7494bd3b5d4b2292232aec55329` |
| `docs/ops/provider_pages_2026-12-17/anthropic_model_deprecations.html` | 622243 | `d8fbf2923141c1b0141a8e685212223c986faf4779c04edc2a6dd164a2570fec` |
| `docs/ops/provider_pages_2026-12-17/anthropic_models_overview.html` | 802446 | `1a26dcc9e1196b6e17f83363e8b27d57867b80aa921b5e633be09c2ad39835cf` |
| `docs/ops/provider_pages_2026-12-17/anthropic_release_notes.html` | 1327160 | `e7d1e93f11be886837c530a6d434c3d398ad89bbc5dd1cabb2d3dcf8f9608471` |
| `docs/ops/provider_pages_2026-12-17/deepseek_pricing.html` | 29608 | `6e125bc1b2492bb43c6b0457339500964e2023c845b162962ebf1f3cd6b201f3` |
| `docs/ops/provider_pages_2026-12-17/deepseek_quickstart.html` | 51288 | `ab253bc8af04e0dce9a0cc35334eed2df7ec2f4a6181c505d6a212baee88bf47` |
| `docs/ops/provider_pages_2026-12-17/deepseek_updates.html` | 60688 | `1b3bcc8cc8642688d9ee2ff61a7db1e0db072abd04ea4538bd8378e97982d386` |
| `docs/ops/provider_pages_2026-12-17/google_changelog.html` | 132166 | `383fb54e3b7ef6a42ccfa6b37dffd3ff94d1c49b8c27a3398a7dff19f3951990` |
| `docs/ops/provider_pages_2026-12-17/google_deprecations.html` | 77687 | `e3e6bc11c8abfbab3527b39ae3212e1d74ca31a482342173c3c09af1c2bf77ae` |
| `docs/ops/provider_pages_2026-12-17/google_model_3_1_pro_preview.html` | 52283 | `007e2462c0096a77ae321e2617d5d8e6ac5a8799a2734e24690e6e1ebd5f04d1` |
| `docs/ops/provider_pages_2026-12-17/google_model_argon.html` | 45569 | `fc0abaffcd573f2f884b2fd1e5dfe071b25d6a6e7906b63a0956bbf5ee98970e` |
| `docs/ops/provider_pages_2026-12-17/google_model_carbon.html` | 51701 | `8887d2ee1d8bf9fdf9f4b0af87a47066d4232fbe25c8ca73e374b8d6359438a2` |
| `docs/ops/provider_pages_2026-12-17/google_models.html` | 75746 | `14671dead1645866514feb77fa9230d6b523a1c6eae51f2410afba7a693aa1a3` |
| `docs/ops/provider_pages_2026-12-17/google_pricing.html` | 188585 | `7e35026eb3f41d6ecd5d9ed60ff27b660384d5b2e2843b5c38f6b0e863a30cba` |
| `docs/ops/provider_pages_2026-12-17/google_whats_new_argon.html` | 59705 | `6d8cffe5c1bbe99daa1dda701d6b2b444f3e7a84f772ae2b5adf675e457f55e5` |
| `docs/ops/provider_pages_2026-12-17/google_whats_new_carbon.html` | 69327 | `d62aca873db50754f2797d69190cd6698dff24839017354b07a4b806ac7050b2` |
| `docs/ops/provider_pages_2026-12-17/openai_changelog.html` | 609577 | `eaf60aac5f497ca32b173d8bbc0635fbb73681cec97b4a907ded97a0835e56d5` |
| `docs/ops/provider_pages_2026-12-17/openai_deprecations.html` | 451300 | `89e92005fc06fcba400f639821d524b483fc7c06598eeabe8a59bf8e5d086b53` |
| `docs/ops/provider_pages_2026-12-17/openai_model_gpt_5_4.html` | 500977 | `d24aaff426e8b758e415a5d258f74ae47fc58e36a6ff5c8f811f22fb3f4ec7a4` |
| `docs/ops/provider_pages_2026-12-17/openai_model_gpt_6_astra.html` | 502576 | `2a0683fb910b2e79c8aab39c2c204d1af5d45b5766f3e2941ee52157fcaa9c26` |
| `docs/ops/provider_pages_2026-12-17/xai_grok_4_7.html` | 266463 | `3196220aa7b38e63ed5521f4c26b3c99f0a277daa51b2280ed438135a5967aef` |
| `docs/ops/provider_pages_2026-12-17/xai_may15_retirement.html` | 228658 | `1a0c13a95460a7afa401adb32bd311bc7886e41cc5287cf195111b9cb972f4d5` |
| `docs/ops/provider_pages_2026-12-17/xai_model_grok_4_20.html` | 269252 | `1f64b5f9953f4b1fa0ae6e5ea9bda024274578750f2c438089daf06db5e58cb5` |
| `docs/ops/provider_pages_2026-12-17/xai_model_grok_4_7.html` | 196450 | `ebd1eba158acb9c1b57e6a014cee38ab19561de78291fb1be0596082078f536c` |
| `docs/ops/provider_pages_2026-12-17/xai_models.html` | 230044 | `1f48036114df74dc08d64e3ffc060f43062354eaa95d48c7d212bc25faeda40e` |
| `docs/ops/provider_pages_2026-12-17/xai_pricing.html` | 294471 | `f9e7ad79f1ddd258ebf802ba9a1a2b3c693764f98cc4d6b6bd59c83e83110467` |
| `docs/ops/provider_pages_2026-12-17/xai_release_notes.html` | 496220 | `949f1f69ea33eae4999cc33aef70385b48f81f12970a454c56789b4546dd2cc4` |
| `docs/ops/temperature_probe_2026-12-13/.gitattributes` | 93 | `5e25cbef1ae48e45aa9e4c4b00e57017f9e0e91d54b9db12c687b9f1f1e568d6` |
| `docs/ops/temperature_probe_2026-12-13/MANIFEST.json` | 2353 | `8a8ad67e1c16a48525446a0dd33db9ec876080d2675c747af26a561a25a5f553` |
| `docs/ops/temperature_probe_2026-12-13/capture_summary.json` | 30116 | `ed91ed9d99a247822c137861698beda06a3e882ec40698b7ee3711bb259b8631` |
| `docs/ops/temperature_probe_2026-12-13/check_capture.py` | 5022 | `3bee69ce01d7328016b27c82f6ba925fdec8a3071a8824a55511613d94204f07` |
| `docs/ops/temperature_probe_2026-12-13/per_call_table.csv` | 81782 | `8c82a645b6266bf4b1df223ad35d5ea29811e4a5c34036a13c4ebf87f59581d5` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/MANIFEST.json` | 83991 | `3d998d08eaed0501d5b012776c81a615b584ab80415be3ad2cdcef5ef5a64423` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/calls.jsonl` | 209671 | `6a22217d557e55b15c68200f698d83822513a5061ec2f6f74ee5b6fb1be07823` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/000.request.bin` | 305 | `914a1f3be0a1d3df56dbc64e32a8cafc99dcdb42ed9eb61552477e32a1267b4b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/000.response.bin` | 926 | `cc37d4a0cd182db2ef8b207705ed73a3315d449387e1a25b36aaa0e19ce5df63` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/000.response.wire.bin` | 527 | `41a2fc1b154437e0b615ba44208a588705d54e585563b192ea32421169725cb7` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/001.request.bin` | 323 | `02041d56e769c73b683c4630bad05e2f1e5ece39d36f786b063f7eac35ab4065` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/001.response.bin` | 926 | `7696cf4ca2da1386ea58f3d472399dde3f29f93be55d1d7480f3caa5280d8de9` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/001.response.wire.bin` | 529 | `b1bf4be8ee9b98043d7d2fcecb1266f20f5875511a8b9b4d7fab6dbfd71be7ca` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/002.request.bin` | 325 | `c8345734e839fc6e7d715319ba416a401e5d3364cbf32048627ef689b42a6d99` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/002.response.bin` | 926 | `933327cbfcd9811e821d1a2c155f19081c5a1b5f3f73b7db3929be940a3d6ce7` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/002.response.wire.bin` | 528 | `98d8a484894effe469fb308ee4e41fab9f855d637bf58917568166714ec7fde0` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/003.request.bin` | 305 | `914a1f3be0a1d3df56dbc64e32a8cafc99dcdb42ed9eb61552477e32a1267b4b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/003.response.bin` | 926 | `d8221068e4f4dfd8f1bfd56dbfa24c38e8c17d1d43f2182d2c391b5a416e6123` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/003.response.wire.bin` | 528 | `6ab9f2b727936e7f2b120965cce5d378124c5c5fa8b8abd4af7b2d08861a08e3` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/004.request.bin` | 323 | `02041d56e769c73b683c4630bad05e2f1e5ece39d36f786b063f7eac35ab4065` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/004.response.bin` | 926 | `afb269de39fa199a275c60294d2769026c753d096a4d1467c37787099a2693ec` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/004.response.wire.bin` | 530 | `e093126a36217a1b3743af36aa6e7bf93b1bbab8fbb892dcc03634618da5ec57` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/005.request.bin` | 325 | `c8345734e839fc6e7d715319ba416a401e5d3364cbf32048627ef689b42a6d99` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/005.response.bin` | 926 | `bad38c600221e8919c10adbf7ef42abed861a97021f456eccbd4434a9c9ed98a` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/005.response.wire.bin` | 526 | `e93a3c00ba434f8c9b1278285a27e8fa82a594d2c5f820a809b7696e45ef3c70` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/006.request.bin` | 305 | `914a1f3be0a1d3df56dbc64e32a8cafc99dcdb42ed9eb61552477e32a1267b4b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/006.response.bin` | 934 | `a6987ca8409a00bb99642c93f249550ea7be14e81b95c973fe9c1f634b1bf007` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/006.response.wire.bin` | 529 | `0f9f53d6b8ef285dd583b2b1b5b625742982f8c81a76f8a11eec41463adddb53` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/007.request.bin` | 323 | `02041d56e769c73b683c4630bad05e2f1e5ece39d36f786b063f7eac35ab4065` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/007.response.bin` | 926 | `e741f2ad2f6fd6a426c628ba7fbac9ef246c42fb6b839d6b109acc86f55bbae1` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/007.response.wire.bin` | 531 | `15702449d45f073ca82732720ef9dffd9fcc85398c0d9969a1f634846ac00e07` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/008.request.bin` | 325 | `c8345734e839fc6e7d715319ba416a401e5d3364cbf32048627ef689b42a6d99` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/008.response.bin` | 926 | `29fef807c89b7c103f7c22c96f407ab5d10c23157690925a6bc7772a992837cb` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/008.response.wire.bin` | 529 | `7da6f3507a28b042e9cbec2c27ff02f95bc0e139243d844fce4ce10344fe0bd1` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/009.request.bin` | 305 | `914a1f3be0a1d3df56dbc64e32a8cafc99dcdb42ed9eb61552477e32a1267b4b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/009.response.bin` | 926 | `48b9e6bc6d12585c6a6ebe28a116cd2e89bf6c51d2e6a2c7a2c29099d94560c8` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/009.response.wire.bin` | 527 | `dac3e7e8556248d0cfaaa2edf167ce97e77ec31c8520d5feabd8f25f4bcb097c` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/010.request.bin` | 323 | `02041d56e769c73b683c4630bad05e2f1e5ece39d36f786b063f7eac35ab4065` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/010.response.bin` | 926 | `9da3054baca3136f3f38e95238c84540f7632f802150d06a24478186212a0295` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/010.response.wire.bin` | 528 | `dd110ffa57a6cc96cc7854c15f15e78a7da36ea1c57c4661245fce54050b8c6e` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/011.request.bin` | 325 | `c8345734e839fc6e7d715319ba416a401e5d3364cbf32048627ef689b42a6d99` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/011.response.bin` | 925 | `9eafc732642f8cca81a4bbe19874f15926261e4774157d889ac3adce83a78dca` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/011.response.wire.bin` | 526 | `9cc3f53f371d711a7d4fba35cede8cfb06b256351519fce11769b6b575b9ea54` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/012.request.bin` | 305 | `914a1f3be0a1d3df56dbc64e32a8cafc99dcdb42ed9eb61552477e32a1267b4b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/012.response.bin` | 926 | `0c2c2d32e478f82133b9d0ade6ef2b20731835fc704e7e246a10df7d6213c72e` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/012.response.wire.bin` | 530 | `fd249404251e40c94a1ff20176432fdb2056a6e3ca1ff13c3b14a04ef072c289` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/013.request.bin` | 323 | `02041d56e769c73b683c4630bad05e2f1e5ece39d36f786b063f7eac35ab4065` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/013.response.bin` | 925 | `efb4e1f63b79217e5d565fc16e8f06ae9cc0aa3b4005e5fb35706eb93f90f2f8` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/013.response.wire.bin` | 528 | `0722b37773479987673ebe497f6ccbc244768e353aa58a21380f8ae7189773dd` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/014.request.bin` | 325 | `c8345734e839fc6e7d715319ba416a401e5d3364cbf32048627ef689b42a6d99` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/014.response.bin` | 934 | `5b34078e383d21a2ff3e3f282803653ab4cf13f163319ecb02624c99996dfeb9` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/014.response.wire.bin` | 531 | `6b08f75756b79b24f3eec58eb7b96bcfaaebd04d820636d244010a9a8602bac3` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/015.request.bin` | 305 | `914a1f3be0a1d3df56dbc64e32a8cafc99dcdb42ed9eb61552477e32a1267b4b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/015.response.bin` | 934 | `9f4807b3f64085ea9c8a9103312b49a91aa52dd0e41f2b04db3fac9be9d33d3d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/015.response.wire.bin` | 532 | `6f02023fb2f9436cc5013c7182f34214124f5219050ba9fcf4f7e973d4f3fb62` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/016.request.bin` | 323 | `02041d56e769c73b683c4630bad05e2f1e5ece39d36f786b063f7eac35ab4065` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/016.response.bin` | 926 | `17bc14ae074c71fe7154e9f114fe5e0eb7e3adc94cd320b1b581b8121b9ac3d2` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/016.response.wire.bin` | 528 | `b14077adde79f46e37a1c28ffae2f3e27c4b459a754e7af8b61a45e52e6fcc78` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/017.request.bin` | 325 | `c8345734e839fc6e7d715319ba416a401e5d3364cbf32048627ef689b42a6d99` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/017.response.bin` | 934 | `002c872eb2103342de4d23f5c343697435d96f76f63f7bd231f67a85f7860c41` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/017.response.wire.bin` | 531 | `b08a86eb387633bc879d75228b4d89045bde78f19705b30da53e6cd8e4294e62` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/018.request.bin` | 305 | `914a1f3be0a1d3df56dbc64e32a8cafc99dcdb42ed9eb61552477e32a1267b4b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/018.response.bin` | 934 | `7256c64c0689894642226c1ac2e6b815a8addce899dc58156a4290d52fca5a33` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/018.response.wire.bin` | 534 | `96c39c6d2bd56a721c92a01a607e241a3280578cdcd042836393e05ec90aeac8` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/019.request.bin` | 323 | `02041d56e769c73b683c4630bad05e2f1e5ece39d36f786b063f7eac35ab4065` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/019.response.bin` | 926 | `25033531057eb51f10cc97c19931b4a7d2f7b486d12223f54c38ba3c13c73fe6` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/019.response.wire.bin` | 526 | `f164f47deb77361f4413da20a1adfcd770f51b7a8d4cd0aff35ab70ec9409373` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/020.request.bin` | 325 | `c8345734e839fc6e7d715319ba416a401e5d3364cbf32048627ef689b42a6d99` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/020.response.bin` | 926 | `d554c3ab86721a15a2609daf561fffb4ab891e1788e7f6ec96b3aecdae25b91a` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/020.response.wire.bin` | 527 | `a75d94d75f80f0624cc1b7d133333c8aafb60a6b28b503456b409b0588f1e828` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/021.request.bin` | 305 | `914a1f3be0a1d3df56dbc64e32a8cafc99dcdb42ed9eb61552477e32a1267b4b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/021.response.bin` | 970 | `f2d28d9b9829df13b5b52d8f918272d78734ff98a1252505c2f0e5a9b6500a2d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/021.response.wire.bin` | 561 | `f90755464bf569a427a7b1fee7629dcc01c94dcadfc3c303474d5052a100385e` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/022.request.bin` | 323 | `02041d56e769c73b683c4630bad05e2f1e5ece39d36f786b063f7eac35ab4065` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/022.response.bin` | 934 | `4aad4c6ae0367124c2e4f4ff5a6284cde9ce5ee96404464d19eb34b43a2f1341` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/022.response.wire.bin` | 531 | `e883c96f202cdea324f2a515b1824bdb399f3f45c48d506f3fcdb8e69fb00790` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/023.request.bin` | 325 | `c8345734e839fc6e7d715319ba416a401e5d3364cbf32048627ef689b42a6d99` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/023.response.bin` | 926 | `0b11641c487f27ce51424ed1319f88d86b5f049d26f3a469a5a1e3ca7d37a623` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/023.response.wire.bin` | 528 | `75e71d4a8e111326edf6b885f35e60d5771b73d583bb3ca1727ac42aa19562e8` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/024.request.bin` | 305 | `914a1f3be0a1d3df56dbc64e32a8cafc99dcdb42ed9eb61552477e32a1267b4b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/024.response.bin` | 926 | `b0b6fb92ebb975daa7670212b0b89d8f008b7eaca5bb7f1e1bc2a759491bc27a` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/024.response.wire.bin` | 528 | `50033b4f491f0627d5359d0d1fe78a67248aca15c42abbfb0e557ec8e38aabd0` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/025.request.bin` | 323 | `02041d56e769c73b683c4630bad05e2f1e5ece39d36f786b063f7eac35ab4065` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/025.response.bin` | 926 | `ab3a864b12144bdb900fadaba832c0700e3ccb0c9de8d32c0be426ab3e678dee` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/025.response.wire.bin` | 530 | `afc48c08cc02b1b683ad2c3bcaedf310874be8f2f430278eb5d751aca2048ef6` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/026.request.bin` | 325 | `c8345734e839fc6e7d715319ba416a401e5d3364cbf32048627ef689b42a6d99` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/026.response.bin` | 926 | `8f03283106170a733adfa93c811f86b7e4931223f5374c410fd47b6681d63668` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/026.response.wire.bin` | 528 | `aea8a38e1245e435a112ce49f86a7988375aabd16771a15734bdd402a15c3635` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/027.request.bin` | 305 | `914a1f3be0a1d3df56dbc64e32a8cafc99dcdb42ed9eb61552477e32a1267b4b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/027.response.bin` | 934 | `e744de8f83ce26d4df2c654c49ae0eda53d6b4a9a3b9aec2c50772eacc02347f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/027.response.wire.bin` | 531 | `7121de1a8e51d407eb979af323d9182cb98ee729f515e27420e12617adfcb012` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/028.request.bin` | 323 | `02041d56e769c73b683c4630bad05e2f1e5ece39d36f786b063f7eac35ab4065` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/028.response.bin` | 926 | `4d2c6e4c00f4477fe289e2508b508711f9d24f204f41613ae49744c4b23c4665` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/028.response.wire.bin` | 528 | `deb0f2adb2b375d6a66e066527a4892f7c1c110996588d6c39af4a71f04ede62` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/029.request.bin` | 325 | `c8345734e839fc6e7d715319ba416a401e5d3364cbf32048627ef689b42a6d99` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/029.response.bin` | 926 | `d8a230f8d97bd2e6b8cbea5bfc1a73251aae32e82b0a96a3b7a8a3381cbdc318` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/029.response.wire.bin` | 526 | `d05236e967b3ff9fc8db4e9b041fd1dbb3492c4752367c3a520ba32979916f63` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/030.request.bin` | 305 | `914a1f3be0a1d3df56dbc64e32a8cafc99dcdb42ed9eb61552477e32a1267b4b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/030.response.bin` | 926 | `14011c39d861e89b9f1681d2fc1a374b24c4fd64c83e4137e93fb3f66a9bf127` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/030.response.wire.bin` | 531 | `ede47a3240ae00586a9949b04c2c31530071d923ffed0ec402570e2e04d86b5b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/031.request.bin` | 323 | `02041d56e769c73b683c4630bad05e2f1e5ece39d36f786b063f7eac35ab4065` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/031.response.bin` | 926 | `d995a822277413fb5b63fbcddbdac5e4c6a8b69b81312be7091229d4ad3d814f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/031.response.wire.bin` | 528 | `a624b0c66312a46a28cdb9847c9acb5b6369eb4979b55e3ac570f37b7790834b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/032.request.bin` | 325 | `c8345734e839fc6e7d715319ba416a401e5d3364cbf32048627ef689b42a6d99` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/032.response.bin` | 934 | `bee83d43283c10941e8e593201ef6563d979a0c67839b3fd5a5dbdf76fd0c709` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/032.response.wire.bin` | 535 | `ca4f5a1a0b8842994bde4c14c09d4595af34864570aa149f22f9a82bba604509` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/033.request.bin` | 305 | `914a1f3be0a1d3df56dbc64e32a8cafc99dcdb42ed9eb61552477e32a1267b4b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/033.response.bin` | 926 | `d6d575961195b6cb887d438b59e9df7f766c4f61710ec422d955fb160acef75c` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/033.response.wire.bin` | 527 | `9c3f562ecaaa66eba13f353e7b3240f5ce530784feb7c36e0ef9654f1720d64f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/034.request.bin` | 323 | `02041d56e769c73b683c4630bad05e2f1e5ece39d36f786b063f7eac35ab4065` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/034.response.bin` | 934 | `bccff39a5804793d4303eca20d60eb2b6f19170067c8641aae89122241b6f7bb` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/034.response.wire.bin` | 535 | `e2b2b961cf2b50a7c5d3cb6c7feca42fa674744621b6942364481bd8bf772794` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/035.request.bin` | 325 | `c8345734e839fc6e7d715319ba416a401e5d3364cbf32048627ef689b42a6d99` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/035.response.bin` | 934 | `a1f8265371712b6b1170cefeb5073b488fb69f72e3a37fd9854647d30431c41c` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/035.response.wire.bin` | 533 | `1a75f30cd4d0be23e8d647edbb58f9bcfafab4289edb934e138d9ddf492ac9d2` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/036.request.bin` | 305 | `914a1f3be0a1d3df56dbc64e32a8cafc99dcdb42ed9eb61552477e32a1267b4b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/036.response.bin` | 926 | `73eb9ef8244157c6914ca90c95ab767910ba0535f1dfb5b0aa023084db242ae2` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/036.response.wire.bin` | 528 | `ab58ac3d893922cea4f7723d32ca44e6bb153a61b6cd33e81099089da379d1e5` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/037.request.bin` | 323 | `02041d56e769c73b683c4630bad05e2f1e5ece39d36f786b063f7eac35ab4065` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/037.response.bin` | 934 | `ebbc944281937c890e3557e7aa45bcb7445ae813585a98b7e0f7f552d3932c78` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/037.response.wire.bin` | 532 | `2d810cec4389d84fab81e84336b404a9d1a1fb8859330c5f416df22920d66405` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/038.request.bin` | 325 | `c8345734e839fc6e7d715319ba416a401e5d3364cbf32048627ef689b42a6d99` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/038.response.bin` | 926 | `148388e9dfb515a4d759ca072fd30aeb78a5fcb905910932f540d2aaba5411e6` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/038.response.wire.bin` | 528 | `8b8560480d54c699ff903a00979c42a3787c9778c382cb06174f9cf948e8d801` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/039.request.bin` | 305 | `914a1f3be0a1d3df56dbc64e32a8cafc99dcdb42ed9eb61552477e32a1267b4b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/039.response.bin` | 970 | `76d33bb2d8425ee68113b0b161bd31bed2a8dbf93332d6b760cf314a0665a2f1` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/039.response.wire.bin` | 564 | `4857dc588df3419827762903f3983abd8d71425d111204584f15a239f7220cd8` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/040.request.bin` | 323 | `02041d56e769c73b683c4630bad05e2f1e5ece39d36f786b063f7eac35ab4065` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/040.response.bin` | 926 | `236b808c49c3957eae0973015cbd757ffe8ec4428dd00238191a2ffcf74582fe` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/040.response.wire.bin` | 529 | `03c61e2f989ddb28a7832b8646fa798e5c7ecce7e121939edd1444ab0aaf823b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/041.request.bin` | 325 | `c8345734e839fc6e7d715319ba416a401e5d3364cbf32048627ef689b42a6d99` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/041.response.bin` | 926 | `a416a954cd1b325da35c27f12755d48321fc8f24971bce9d17a4a86531eca633` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/041.response.wire.bin` | 530 | `fb6b3039ef5cc684919b802f0f11324335c8ab48c84ee6615d81000bde87e137` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/042.request.bin` | 305 | `914a1f3be0a1d3df56dbc64e32a8cafc99dcdb42ed9eb61552477e32a1267b4b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/042.response.bin` | 926 | `28139c0a2bdb2340415a20363556791604e11287192c2d133ce610c442ca75dc` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/042.response.wire.bin` | 528 | `fa0d6947d8857bf8b6818dc7fe4957ccc55cb96ffb4a63a744c3bdc004c38702` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/043.request.bin` | 323 | `02041d56e769c73b683c4630bad05e2f1e5ece39d36f786b063f7eac35ab4065` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/043.response.bin` | 926 | `3eeccdd4f764c04b10da186f66184036d0b8f27c65f9c67c49df54d1ab04fbee` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/043.response.wire.bin` | 529 | `a7e21d0ed08654fb778aa7f77c8d097683c1266961fa11e7398e4f203dea28f8` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/044.request.bin` | 325 | `c8345734e839fc6e7d715319ba416a401e5d3364cbf32048627ef689b42a6d99` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/044.response.bin` | 926 | `8206ab649297dbe307186cbbc5b097e3f52aa3a58dad5de86637dba3920a39c7` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/044.response.wire.bin` | 528 | `08d2ec38cb623110853e87a7a4751fc83c474c8f9198260fd3802bbd7c68bad1` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/045.request.bin` | 305 | `914a1f3be0a1d3df56dbc64e32a8cafc99dcdb42ed9eb61552477e32a1267b4b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/045.response.bin` | 934 | `733472aea71ab46010e0047b33da4340adf2449db3b86c0f40740b61adf56b23` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/045.response.wire.bin` | 532 | `6a072957c84bc64f4e2c3c73adc9710a0bcf9ee5087f4272f4214862aa7440c9` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/046.request.bin` | 323 | `02041d56e769c73b683c4630bad05e2f1e5ece39d36f786b063f7eac35ab4065` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/046.response.bin` | 934 | `0449473259faad99aeb5e282f42f63f3ad810f9296cf3d22a2cb954dce2fa9d9` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/046.response.wire.bin` | 530 | `fb4e431419d6c0faddd777f3df2d4d8e1b6c313e5eba790b854d838f49366ac6` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/047.request.bin` | 325 | `c8345734e839fc6e7d715319ba416a401e5d3364cbf32048627ef689b42a6d99` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/047.response.bin` | 926 | `095e3a96e8b829f756118a33422eb76a3593fd086a3404984eb17bb2abf67ee4` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/047.response.wire.bin` | 527 | `e2052fa8f52d612e654689748c1712e6dc9b478fb0e220291e7b54e0b35a1e75` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/048.request.bin` | 305 | `914a1f3be0a1d3df56dbc64e32a8cafc99dcdb42ed9eb61552477e32a1267b4b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/048.response.bin` | 934 | `7f0567d0be5360d43396fb0ec3146737bd34da9f9cc1b028290dc8556df58100` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/048.response.wire.bin` | 534 | `f3dfacbb48f7ffc6c033f5661fa33769a31c3d46064e1e5efa1ddbacef3f2f72` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/049.request.bin` | 323 | `02041d56e769c73b683c4630bad05e2f1e5ece39d36f786b063f7eac35ab4065` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/049.response.bin` | 926 | `d169734abc14de94cc5ce3d82eab08a60c8b34d024111cc2aa9c24acadd1fe84` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/049.response.wire.bin` | 528 | `763f64cde0261f8e76d14b6dafe6643c5c2d02a0c0be4a7d2fb9042dc17ec7af` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/050.request.bin` | 325 | `c8345734e839fc6e7d715319ba416a401e5d3364cbf32048627ef689b42a6d99` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/050.response.bin` | 933 | `6696498d2d3d980f725d6f452ce746b9e8f9084562efe301f5b4383a8a1dd1bd` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/050.response.wire.bin` | 530 | `648e175ccf5735d7d9279bd9425169b9159a9c5288303e3db96581f6c199c6fd` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/051.request.bin` | 305 | `914a1f3be0a1d3df56dbc64e32a8cafc99dcdb42ed9eb61552477e32a1267b4b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/051.response.bin` | 934 | `f38045006dfcb394b946eef1169c70247d224bbbe8ab48830fdaff33978209b9` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/051.response.wire.bin` | 532 | `c0e3f7f4896f8af356912f66fe0dd586663aff84a4b0d9202b35525e20451451` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/052.request.bin` | 323 | `02041d56e769c73b683c4630bad05e2f1e5ece39d36f786b063f7eac35ab4065` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/052.response.bin` | 934 | `f4fb7622b1bc981a1547f5cc819aced7da657d44fe1f5f5ad642299f00e8b755` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/052.response.wire.bin` | 531 | `f78a22ad848d7fceb6f4f4e8dfac320f10b138651db3c29b136dd06fa4c289ae` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/053.request.bin` | 325 | `c8345734e839fc6e7d715319ba416a401e5d3364cbf32048627ef689b42a6d99` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/053.response.bin` | 966 | `ad5280844821df96b9905560b21cf547b604b67f61758a21cefe090992ad9b25` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/053.response.wire.bin` | 560 | `b3337686d57be3c88a59139fbbe9f4c0d434507811437c71769a4dcea11779b1` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/054.request.bin` | 305 | `914a1f3be0a1d3df56dbc64e32a8cafc99dcdb42ed9eb61552477e32a1267b4b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/054.response.bin` | 926 | `dcbe11b99f6d17cd5aad3a404800f700b51f9938d3bd858d2cd5f7c2f4abc2b8` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/054.response.wire.bin` | 528 | `effbb56a9adc899845fc6a34b2b6a7dccf04d64d3a1303997bb4e8302374efd9` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/055.request.bin` | 323 | `02041d56e769c73b683c4630bad05e2f1e5ece39d36f786b063f7eac35ab4065` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/055.response.bin` | 926 | `5dbc37b2832bc44eaa52c6adf4e8e0afda6cf90794780a2ca26af894855f9266` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/055.response.wire.bin` | 530 | `4744f0ab7bd9cf452d85d9a0737ac69d62d6493169bdf12f5f24d62a7fa658b1` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/056.request.bin` | 325 | `c8345734e839fc6e7d715319ba416a401e5d3364cbf32048627ef689b42a6d99` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/056.response.bin` | 934 | `fd0fb3df6ec6b5c47f354954f4053a9c17d2bfa5cf11fb9e9e1d3467be2ba097` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/056.response.wire.bin` | 534 | `c407e27f2e97cd1c1f17a48fbfa5a672512432a7a9828c1a32fe55add9e1c77d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/057.request.bin` | 305 | `914a1f3be0a1d3df56dbc64e32a8cafc99dcdb42ed9eb61552477e32a1267b4b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/057.response.bin` | 926 | `06140987f1d498ff01fce78e881432786025c002227f564c986848177af75037` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/057.response.wire.bin` | 526 | `ad28aacfa1b8751c71c9198303deed5e3a4ba4355bd3e64fa10a92ca9e7c12d1` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/058.request.bin` | 323 | `02041d56e769c73b683c4630bad05e2f1e5ece39d36f786b063f7eac35ab4065` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/058.response.bin` | 926 | `3300a3183f5c4da7f62a7ff7ec778abdb35baa0dc1b1ac0798635618f498e621` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/058.response.wire.bin` | 526 | `cbc9dae2f912ed2367006e55ad17c029289b6b1503e581933035f681994cd983` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/059.request.bin` | 325 | `c8345734e839fc6e7d715319ba416a401e5d3364cbf32048627ef689b42a6d99` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/059.response.bin` | 926 | `452916c3b5839ab0fc4a196d055cc6df7c685a080511a6a2902cd2511901cb29` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/059.response.wire.bin` | 528 | `cd76a7b00f0751fb76df9ef369012c184f5a85ba32e40ca1f11491c455bfd301` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/060.request.bin` | 305 | `914a1f3be0a1d3df56dbc64e32a8cafc99dcdb42ed9eb61552477e32a1267b4b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/060.response.bin` | 926 | `cf3b80e15b34865d6018997c19ded441320f09767a4a98b78db8f88e9609474d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/060.response.wire.bin` | 530 | `5ef76452b7dd7c57c0dde3dea6b0a99696107e76ff80e8731c3fe37d97b43351` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/061.request.bin` | 323 | `02041d56e769c73b683c4630bad05e2f1e5ece39d36f786b063f7eac35ab4065` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/061.response.bin` | 926 | `888f06d762a64fc56e316e1e554dc28df2e669ea1618d0d795ca7299349e8941` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/061.response.wire.bin` | 527 | `78a4b5bca06a5a7db585c1187f5b7813017757cd1f78b8407f6dba40573da4f2` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/062.request.bin` | 325 | `c8345734e839fc6e7d715319ba416a401e5d3364cbf32048627ef689b42a6d99` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/062.response.bin` | 926 | `a7528152c6228d54d69ec8c7b902d44bfe25639eeb1967ea0aa6d7d735c47872` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/062.response.wire.bin` | 529 | `9a134772652f6147d1fa772c3f86673c7dc7f509e2544188c635ee7c98e161d1` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/063.request.bin` | 305 | `914a1f3be0a1d3df56dbc64e32a8cafc99dcdb42ed9eb61552477e32a1267b4b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/063.response.bin` | 926 | `f23a26153f0cb21874d041d8420520e3e3f0ce603f44af6aa350c7cee434a16c` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/063.response.wire.bin` | 527 | `a7eff6d17505fbde8e359dc1372e90f27ec0bfa1f5e44aeac40970988a3f8994` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/064.request.bin` | 323 | `02041d56e769c73b683c4630bad05e2f1e5ece39d36f786b063f7eac35ab4065` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/064.response.bin` | 966 | `6fc0b841581c2be707418d49806e59f9c88ab615b32ccf44f9c34436a86dcb82` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/064.response.wire.bin` | 557 | `70783c80a7d5fe1a734f2172f39b456945c4c3eedc25ca5caceeeb608eed6153` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/065.request.bin` | 325 | `c8345734e839fc6e7d715319ba416a401e5d3364cbf32048627ef689b42a6d99` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/065.response.bin` | 926 | `1b632461dc71a7eba3ae0f654e1d91c342f4d66b79d54bf24e994926e697d1dd` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/065.response.wire.bin` | 528 | `5c8ea06a3d5b482d5ef68da74bd63d59798f69ea000af8eff225f6c31aafe26f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/066.request.bin` | 305 | `914a1f3be0a1d3df56dbc64e32a8cafc99dcdb42ed9eb61552477e32a1267b4b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/066.response.bin` | 926 | `670d5c7b3b07989d6611dcb2aa42dd79707aced73b4cf330029e9d6da39d9bd3` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/066.response.wire.bin` | 530 | `2b46af6c0fec210ef26469a92f00048c24ed908ca385994b45ae01f839b8f325` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/067.request.bin` | 323 | `02041d56e769c73b683c4630bad05e2f1e5ece39d36f786b063f7eac35ab4065` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/067.response.bin` | 926 | `207d06bc931b2f9a1fd7bc4f2896c15c4d37a8ed02f80e9bfa81a0e9e70a5758` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/067.response.wire.bin` | 525 | `0de1cefaa4ab9fa3c33328ae5714ea891d5627de29508855121caedaa8ba2818` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/068.request.bin` | 325 | `c8345734e839fc6e7d715319ba416a401e5d3364cbf32048627ef689b42a6d99` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/068.response.bin` | 926 | `4a4c1b99c9ac9198238bf3efa6f96f9f888ac92a482cc9c8fc28a1d8ad0318b0` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/068.response.wire.bin` | 529 | `1869ff09f3323f06d007d41477e991690ad32e3a89ce719d0f9a29fa34629847` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/069.request.bin` | 305 | `914a1f3be0a1d3df56dbc64e32a8cafc99dcdb42ed9eb61552477e32a1267b4b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/069.response.bin` | 970 | `9f0a9ca7a813f57f720d7fb00c4ae5660a925a9b4c132897eb9fd778052607cc` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/069.response.wire.bin` | 563 | `e4e0c9ce9c2b9ff455dad1da0d65c005fcf07859a8029df99569408d8fd78b12` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/070.request.bin` | 323 | `02041d56e769c73b683c4630bad05e2f1e5ece39d36f786b063f7eac35ab4065` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/070.response.bin` | 934 | `1aaa7d557095b66db4f835de4873de6d97db7f44ef6afa72c295b40caf5eced3` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/070.response.wire.bin` | 531 | `8b03fec7b273980e74473910157e504c50ad819520b2c09a5067e7cb8a011061` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/071.request.bin` | 325 | `c8345734e839fc6e7d715319ba416a401e5d3364cbf32048627ef689b42a6d99` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/071.response.bin` | 925 | `b5d57401348128d812a6096b8602e362d06ad656d259bb48e917ecf0186bc65b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/071.response.wire.bin` | 528 | `1a46e72b13723d27ed2aeefea74903287d0b899dd316c0591f819d5ce3cf8641` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/072.request.bin` | 305 | `914a1f3be0a1d3df56dbc64e32a8cafc99dcdb42ed9eb61552477e32a1267b4b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/072.response.bin` | 925 | `85138eef7a8b423c8288ea4fdcfa58a7c9d208796aef514268eedcd142cef288` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/072.response.wire.bin` | 526 | `c8d437868162ded65850c1b916f1e4f3309a26b414ebd289f9b183f320922bd4` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/073.request.bin` | 323 | `02041d56e769c73b683c4630bad05e2f1e5ece39d36f786b063f7eac35ab4065` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/073.response.bin` | 926 | `3fd534f5fffaacce16d3f6ac3650d87e3252f1fb94a01b12209a5a27ff22efcf` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/073.response.wire.bin` | 530 | `f4fd801cea335a48b3c9a70ec9da0a55cf923686c919b760ba41d733e76365c0` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/074.request.bin` | 325 | `c8345734e839fc6e7d715319ba416a401e5d3364cbf32048627ef689b42a6d99` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/074.response.bin` | 926 | `59183e7eeabddd8b45428cb1580bfe1a36bc6c038060377bb2c6e9d84143bddf` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/074.response.wire.bin` | 529 | `2d8583383246044f307f82ebf9bde31135b467b5c43c691bc9c2b73d6e633c3e` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/075.request.bin` | 325 | `c74e65d9507c5b78d8261786076ece7ab3573753f68cb3a728c88100fc19ac81` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/075.response.bin` | 190 | `da9c5c0291ccf1a149f1b97b8a7bc55a750d957edc9c7a49b8ddc66c0924ba8c` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/argon/raw/075.response.wire.bin` | 165 | `7c22489ecae1cfb7a31aa7dc019a9d0336c6027847dd13e72f663deb62e53594` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/astra/calls.jsonl` | 7678 | `49318300dca4357f94827f9740436c858c35eca28e75bed4a21c0c05892a3eec` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/astra/raw/000.request.bin` | 369 | `b02f0c391b436e8d9c3eb0eb9f07bedd3fed06d3857595b7abccd797585571da` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/astra/raw/000.response.bin` | 247 | `9437ca1f6523b870e8f9c1f1051faf465a037b27f51c634cce1dc3724e4b4407` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/astra/raw/000.response.wire.bin` | 247 | `9437ca1f6523b870e8f9c1f1051faf465a037b27f51c634cce1dc3724e4b4407` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/astra/raw/001.request.bin` | 367 | `87bd5e2dbe8175330bc9c06115de7b2bafbf7a4dbd1c98454d307da2823b6317` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/astra/raw/001.response.bin` | 842 | `439baa5c2a72cf9a471c4b219698ccfdf1bb9b68244c5943e56f093e6db34c44` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/astra/raw/001.response.wire.bin` | 420 | `fc476d1a0942c081cc17a962bf9a2effcef73734bc10da8f53a0a0cde21229f8` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/calls.jsonl` | 42599 | `98df148c19fd5a0ea10230d5fbaf012a5d8fab13f26bd0130899b5d0f325e2b2` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/000.request.bin` | 224225 | `cb38301323c7fb814a94163b772e1922330e7fc90fcb63a5e5ced01a065fb468` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/000.response.bin` | 157 | `1e51e74e869ddbe6e092ed1c2a6c56b4a5d50a92b187792ba462093db9e45035` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/000.response.wire.bin` | 157 | `1e51e74e869ddbe6e092ed1c2a6c56b4a5d50a92b187792ba462093db9e45035` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/001.request.bin` | 224225 | `580ee95bb71d719e8f3ba9ddd4ed6011d255bf748a9c1c32c959f06092697129` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/001.response.bin` | 157 | `f3bf86a8aef40cc10f1b7786c0e5e7dc8b657fd7bc6d20a32d73cd1427038881` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/001.response.wire.bin` | 157 | `f3bf86a8aef40cc10f1b7786c0e5e7dc8b657fd7bc6d20a32d73cd1427038881` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/002.request.bin` | 224221 | `dd33da39c1583b4657335e0a9d351f23badef46366a03b0a548d8c5a50d34a8b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/002.response.bin` | 151 | `3888f38f2ab66e3b409dc3daeb2c172caab6a349ab4e8e1ee0c2a3a59d29d32f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/002.response.wire.bin` | 151 | `3888f38f2ab66e3b409dc3daeb2c172caab6a349ab4e8e1ee0c2a3a59d29d32f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/003.request.bin` | 224225 | `fe4bdde9abf18d0b187cd123dd85d54c208edd02ac627f640a46cf11c5f6ec47` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/003.response.bin` | 157 | `ffe509fbaeeda4914e81c43bec2f05bc0a3bc72538b40f0ac6feb56b5ffa06e2` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/003.response.wire.bin` | 157 | `ffe509fbaeeda4914e81c43bec2f05bc0a3bc72538b40f0ac6feb56b5ffa06e2` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/004.request.bin` | 224225 | `4a2f38f1d1380a8ac93f220b818f1206f5d340b7e031c6eaee4a3030e741cb7d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/004.response.bin` | 157 | `52683e352b1d7f88887809144737c37d76969fa65c8a4165701e8488ab3cf204` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/004.response.wire.bin` | 157 | `52683e352b1d7f88887809144737c37d76969fa65c8a4165701e8488ab3cf204` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/005.request.bin` | 224221 | `06a7c5bd41b3d749e44dd7b3fdc24bb96f1441a452dbaed38f9a3d1ce899dda2` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/005.response.bin` | 151 | `9b242f020abe4efb2ccace6ce408110a994f1aaf6ed51adc0a21add8e5506f28` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/005.response.wire.bin` | 151 | `9b242f020abe4efb2ccace6ce408110a994f1aaf6ed51adc0a21add8e5506f28` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/006.request.bin` | 224146 | `09789a7bec4e1959e11b99c3392c58a1493b87e664e703e3af46fe7cb484498b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/006.response.bin` | 157 | `5afdabcb65de7815eeae345e60bf28770848ff117d03812d9c47269e3ca8bc5b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/006.response.wire.bin` | 157 | `5afdabcb65de7815eeae345e60bf28770848ff117d03812d9c47269e3ca8bc5b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/007.request.bin` | 224146 | `e870da3f0c7399c3e5069fb8c0e599fbb08d5babf9adc627ac68c730f70390b0` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/007.response.bin` | 157 | `473e49f25abc59d4d46f2c4df68346f70658b988bef6fff35bce80ba542da870` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/007.response.wire.bin` | 157 | `473e49f25abc59d4d46f2c4df68346f70658b988bef6fff35bce80ba542da870` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/008.request.bin` | 224142 | `70402b5d6ac2ea6b08f4723bd6e3a915e67f92784d6edea9bb27f9ffd26ec76b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/008.response.bin` | 151 | `f14f5d7c5d5f324b63c2185cae9b8adcaee46bcaeb6813dd19e698f8379898cd` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/008.response.wire.bin` | 151 | `f14f5d7c5d5f324b63c2185cae9b8adcaee46bcaeb6813dd19e698f8379898cd` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/009.request.bin` | 224144 | `272ac2c0f21a16f836cf90a3e1635516e4559833bc47830f71d077ce1a630eff` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/009.response.bin` | 157 | `7e0a7bbfd510705e65b6db3d6b7c2566e44b053e1fe8b6bc205cd86829d6fa72` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/009.response.wire.bin` | 157 | `7e0a7bbfd510705e65b6db3d6b7c2566e44b053e1fe8b6bc205cd86829d6fa72` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/010.request.bin` | 224144 | `a0288d084e1f8b33a5f06d3a9e98e7cff26b4c0560dd5d114c79c9102526ccb5` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/010.response.bin` | 157 | `1ec144e651d318da7be4270a1eb6384776e95abdc6c2a853e143bd7e34ad852d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/010.response.wire.bin` | 157 | `1ec144e651d318da7be4270a1eb6384776e95abdc6c2a853e143bd7e34ad852d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/011.request.bin` | 224140 | `c4eca815e1962eed11e29d139a36a6ffec1dbe16575b214bdceccea0b9be2665` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/011.response.bin` | 151 | `a7d8ae2b4674557daac6ee440402b8bfd94d773da89fe2aa704d14bb58f5c14b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/claude/raw/011.response.wire.bin` | 151 | `a7d8ae2b4674557daac6ee440402b8bfd94d773da89fe2aa704d14bb58f5c14b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/calls.jsonl` | 234939 | `94dc4780f2be876e2698c5f6f5f52e7863fcf9f655cb7c36091350c0eecc4037` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/000.request.bin` | 308 | `ebaea8df9179bfaf4f793be8950f52bb92323396952128486d8b08e72b470b41` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/000.response.bin` | 748 | `f1af42188c94f557a8ea9115a1faf45eab74f19e20e6f58f7c3c81b0d1657021` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/000.response.wire.bin` | 440 | `513eaa6a459e8880407394d82d12dfdb73724159680508030eef8134407eb99b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/001.request.bin` | 326 | `73b73cb6125b2afab4ab6324716527b7b368421c6ec26c2d3165b6ad140fdb6f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/001.response.bin` | 744 | `99b18594d5023629b566365e64f7f2ba2a923bf83f0008e8e2f2a1ee317201de` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/001.response.wire.bin` | 440 | `65fb1227a54c552242f328af121275a7cb4b14a49c50f765e3f83b6a3f2fd5fb` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/002.request.bin` | 328 | `aacc5b4fafc2ff880fc4d5085a93d4c3ab5e8c42b35f211fa70f9d06c101126d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/002.response.bin` | 775 | `e2d5e893459058523f2dc783f7301c7728853e70dd08ab84490df0152b5e8254` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/002.response.wire.bin` | 457 | `5dc7bf7135de42eab07c73f752dc109d0a3a8637c76fba6bd8a7dc563219b14e` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/003.request.bin` | 308 | `ebaea8df9179bfaf4f793be8950f52bb92323396952128486d8b08e72b470b41` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/003.response.bin` | 748 | `6657e02e88aaf203f5f82b8c02cde4381e957bad9c63f586c3d6b18576e7304e` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/003.response.wire.bin` | 440 | `006152de88652d566a224df779c1215f8a164578b77c4ba774c8551a8ceec6c2` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/004.request.bin` | 326 | `73b73cb6125b2afab4ab6324716527b7b368421c6ec26c2d3165b6ad140fdb6f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/004.response.bin` | 651 | `df5388ca9e13bf03eb5d32218759394dd9462359cf701dabef537fa917dae0a9` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/004.response.wire.bin` | 377 | `802d0b888dcb6c5cb6228978d3b31fd3bc0128c03ca44120f9d5bdb7f8667b49` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/005.request.bin` | 328 | `aacc5b4fafc2ff880fc4d5085a93d4c3ab5e8c42b35f211fa70f9d06c101126d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/005.response.bin` | 650 | `04fc3c152cbfe2351e7e92a3e760cd96c51edcbede3fd74ce6c5e2970131fd0c` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/005.response.wire.bin` | 375 | `4c032260a21c308a79836aca677e88696a78c6ed839584df84b1a5645b92eb27` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/006.request.bin` | 308 | `ebaea8df9179bfaf4f793be8950f52bb92323396952128486d8b08e72b470b41` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/006.response.bin` | 650 | `f130390145ed3b0228219aa62e81b21ab677fe21f442d9ceb753a945d46d2d00` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/006.response.wire.bin` | 375 | `e9927a8d24bda2b32689cfc05ce1759c9d9b0ea5d6ce5baa9e0b1fe762c8beaf` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/007.request.bin` | 326 | `73b73cb6125b2afab4ab6324716527b7b368421c6ec26c2d3165b6ad140fdb6f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/007.response.bin` | 780 | `e50b997052d1bf33c32d05682088f6be777e679725052a5e93e14f5daec4035c` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/007.response.wire.bin` | 462 | `ca9963ee59bcdcc2e8a0d4656821e7b123e94cce01032f0c81702497f5a6e063` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/008.request.bin` | 328 | `aacc5b4fafc2ff880fc4d5085a93d4c3ab5e8c42b35f211fa70f9d06c101126d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/008.response.bin` | 748 | `2f85cd55a768b3081c30e5ebecb34a8ed820664091b5c5cb035c493019293407` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/008.response.wire.bin` | 439 | `0128a29ce44f07eb9a4340d2e86115a09bbea2e0523bff1d34e4e409e47f1250` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/009.request.bin` | 308 | `ebaea8df9179bfaf4f793be8950f52bb92323396952128486d8b08e72b470b41` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/009.response.bin` | 776 | `91d495e6b83232ea1f717040f2e32e1b3153511910b760afa73634a812592234` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/009.response.wire.bin` | 457 | `f29f2c08d68b31a755564c106ed14dd2f8de4876e870d95fbcc5884573d2948f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/010.request.bin` | 326 | `73b73cb6125b2afab4ab6324716527b7b368421c6ec26c2d3165b6ad140fdb6f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/010.response.bin` | 746 | `1e1a3977f9dda3ec140e9a1190e47c85598e3a26c180c0fe1ddfc0e2376ac77c` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/010.response.wire.bin` | 438 | `110f5aace4529e77117676668f37d06687d559d38641fbd4d72db41630d984fe` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/011.request.bin` | 328 | `aacc5b4fafc2ff880fc4d5085a93d4c3ab5e8c42b35f211fa70f9d06c101126d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/011.response.bin` | 768 | `5eac736a6f4184de47dd9a5e26256d011725fb469dfe79ee66b89db8fff1e18a` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/011.response.wire.bin` | 454 | `a86dfae5a97e107774564b944040a06345aaa500489cc998339f42d8f2ff5d30` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/012.request.bin` | 308 | `ebaea8df9179bfaf4f793be8950f52bb92323396952128486d8b08e72b470b41` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/012.response.bin` | 776 | `7c2e0f4b0708eb001d26c95a650c6664fbe464b3ae5290927c3df4155e806213` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/012.response.wire.bin` | 458 | `315d10848e10f8c1010885b822fa6d4d527d0b962446d21cb242db5ff9880da5` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/013.request.bin` | 326 | `73b73cb6125b2afab4ab6324716527b7b368421c6ec26c2d3165b6ad140fdb6f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/013.response.bin` | 651 | `7751c077e2ad956406a08176321560b6483fc7d11533f11b9ae0dda7e865819c` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/013.response.wire.bin` | 378 | `4e13acd6f74d26502332bbcd1e2d3e627889c3310a267453a013063450f5e9ac` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/014.request.bin` | 328 | `aacc5b4fafc2ff880fc4d5085a93d4c3ab5e8c42b35f211fa70f9d06c101126d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/014.response.bin` | 764 | `2f7733e4ce736de854d2369e98ff1d27f9d9dcae1d94beb6eb85d4ca8960979c` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/014.response.wire.bin` | 450 | `97576a36091e623b539998f37c1870a1a04f7758c99340409e3b73f3b8970d07` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/015.request.bin` | 308 | `ebaea8df9179bfaf4f793be8950f52bb92323396952128486d8b08e72b470b41` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/015.response.bin` | 767 | `4bb93c677d36036f190c53753d8913a6ce73ffbe190d112ec52bdfdc375cc6d4` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/015.response.wire.bin` | 451 | `181e57e8ef73feb2b03edd48b4c505145b432e0715baf9dbf81b97a892e65199` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/016.request.bin` | 326 | `73b73cb6125b2afab4ab6324716527b7b368421c6ec26c2d3165b6ad140fdb6f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/016.response.bin` | 744 | `0e32f21eb07c232cefa371ba1cae4b2fb6a0ba43ec4a9d539d932b9feeca3928` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/016.response.wire.bin` | 439 | `67a85c17e95d335a1b57f5e85dc34bab231eab2e4598a2ad24ae4f09658d3af0` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/017.request.bin` | 328 | `aacc5b4fafc2ff880fc4d5085a93d4c3ab5e8c42b35f211fa70f9d06c101126d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/017.response.bin` | 775 | `8ccdde88dfcb3b89bb22ebf3356e2204cbebd51ac82a517a30a472dd83268609` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/017.response.wire.bin` | 459 | `e57dc36c1c97c3b42bc80d00ed80bb64d45bbe183669face8a08dd3a7c78f2e1` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/018.request.bin` | 308 | `ebaea8df9179bfaf4f793be8950f52bb92323396952128486d8b08e72b470b41` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/018.response.bin` | 651 | `6adc17a4b392fd439d883b71f2505daeb2ec467790317d60f4dbcf5108a7a0f7` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/018.response.wire.bin` | 377 | `7f76419be4b9e33093394fafcbe2c9e42705d98b6968af47237f5cad18aa7419` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/019.request.bin` | 326 | `73b73cb6125b2afab4ab6324716527b7b368421c6ec26c2d3165b6ad140fdb6f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/019.response.bin` | 772 | `7036634e3a7ddbbf4fdc85fac9d669ade716e3676bfd7e06462edfb7f12703b1` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/019.response.wire.bin` | 459 | `70e8eef496a1b043e25b762a72c3e84ac0c2f53e291b980ea6d011d299e65d9e` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/020.request.bin` | 328 | `aacc5b4fafc2ff880fc4d5085a93d4c3ab5e8c42b35f211fa70f9d06c101126d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/020.response.bin` | 753 | `c4ba1f796c33ce14780bd5d69cd04bef3ac137d056320989f01b0fe31df5b125` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/020.response.wire.bin` | 443 | `a4afd500dea6dc637ded2b773f616699ed02b3bd3244c6b89b646a2068767ad5` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/021.request.bin` | 308 | `ebaea8df9179bfaf4f793be8950f52bb92323396952128486d8b08e72b470b41` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/021.response.bin` | 771 | `45ef5d970bd3ece12cf5203ffc42bcaee5c7f19f893788e2c283fb289332781f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/021.response.wire.bin` | 451 | `4adb7113f28801096954a4c7e6868a4a864aacf21e76fafb8cb573e8fed11dad` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/022.request.bin` | 326 | `73b73cb6125b2afab4ab6324716527b7b368421c6ec26c2d3165b6ad140fdb6f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/022.response.bin` | 771 | `3d224ceb8d9d2b71a140ae323b441bc4eb672e81f9583b43c50cc227fbb60254` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/022.response.wire.bin` | 455 | `3ec1984ae8019f5386ad78c9bae98e165ffdb93b18aad5f0abf5c6a48bb53932` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/023.request.bin` | 328 | `aacc5b4fafc2ff880fc4d5085a93d4c3ab5e8c42b35f211fa70f9d06c101126d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/023.response.bin` | 767 | `7d251e2fadce0a42dcede1425aec86e2a98b88145c3223f0a70c30ab4a171279` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/023.response.wire.bin` | 454 | `608cf53aca3ed8d6229e696298a6db8352f19af0c52ec8efe8d6aa9be94828fa` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/024.request.bin` | 308 | `ebaea8df9179bfaf4f793be8950f52bb92323396952128486d8b08e72b470b41` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/024.response.bin` | 775 | `776dec6d6cbcaffbd8f901bb624a8f072b88af943cf23bc8c908e50e3d469ea5` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/024.response.wire.bin` | 457 | `a879fe11910044421b53a9078b811cd94514c89b61bee445bdf0530fa9b02fee` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/025.request.bin` | 326 | `73b73cb6125b2afab4ab6324716527b7b368421c6ec26c2d3165b6ad140fdb6f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/025.response.bin` | 744 | `fa207519fcb08e7a0f95a3ad56c431bfc64105f4184904db425b26baa15978bb` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/025.response.wire.bin` | 439 | `c6034519754579405e4b1d4973f258c7d5c6a474704a066f83a42fbb1cac0cd6` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/026.request.bin` | 328 | `aacc5b4fafc2ff880fc4d5085a93d4c3ab5e8c42b35f211fa70f9d06c101126d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/026.response.bin` | 776 | `5132e7fa9e7351adc77c8bee988c9b63625fbbe698b8b1861516f83bd5e8ac6d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/026.response.wire.bin` | 456 | `f1dcf40ccc3cba736e907d35e47c3f0be01b089286f1df0a51f8539000f1ad05` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/027.request.bin` | 308 | `ebaea8df9179bfaf4f793be8950f52bb92323396952128486d8b08e72b470b41` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/027.response.bin` | 767 | `736fd2fd57864c1383552d53a136a9319e704f38d62a491dcb5b01793da302a5` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/027.response.wire.bin` | 453 | `75a543bad26614f2a5603059806226ad520622190707e09e4e386f6f7748694f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/028.request.bin` | 326 | `73b73cb6125b2afab4ab6324716527b7b368421c6ec26c2d3165b6ad140fdb6f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/028.response.bin` | 651 | `4ab02bc868ad01a379f5b5a08d198af9e9ae817796e86a86cf19d203fab81284` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/028.response.wire.bin` | 378 | `4e1ff1866bbd0b2b3e252720748378d746512b713f66ce18df4509c114458c0b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/029.request.bin` | 328 | `aacc5b4fafc2ff880fc4d5085a93d4c3ab5e8c42b35f211fa70f9d06c101126d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/029.response.bin` | 771 | `b539ca4874a0b9f55b9f05d3e11fd92852e5e0fc1e896818a98fb364a3054d6b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/029.response.wire.bin` | 455 | `a1aec8701ba09c779e044b8466d2353e669eba1b88035a089bea722ed3446b05` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/030.request.bin` | 308 | `ebaea8df9179bfaf4f793be8950f52bb92323396952128486d8b08e72b470b41` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/030.response.bin` | 767 | `d79898ad85b3210e639486b6349d87c4718906e2481b83a0ae7a8fe0787e7d2c` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/030.response.wire.bin` | 454 | `2b4339113865bf6b40da27889abb60d42376de5b5a70d486cb45851c4fa05f95` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/031.request.bin` | 326 | `73b73cb6125b2afab4ab6324716527b7b368421c6ec26c2d3165b6ad140fdb6f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/031.response.bin` | 775 | `53998287aa804b1eca09f81a527d55ee7f3d5b3219ab8406aebc4208f192bfc2` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/031.response.wire.bin` | 458 | `c27fa05daf3c560d62d98ea29696542151b13782b4e65ac4fd631bf63fc304d3` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/032.request.bin` | 328 | `aacc5b4fafc2ff880fc4d5085a93d4c3ab5e8c42b35f211fa70f9d06c101126d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/032.response.bin` | 749 | `c1874b5f103f91ed0a3e78fbb06a748130cbf55235a4e0b557c331e6609f979c` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/032.response.wire.bin` | 440 | `a3e20383fdf3df0682b85eede0c40bf86c92aaa5b4e2fc450a0b7c99a7212d94` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/033.request.bin` | 308 | `ebaea8df9179bfaf4f793be8950f52bb92323396952128486d8b08e72b470b41` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/033.response.bin` | 775 | `1dfa7e996c86305dfda52b9a3593deb8f01df98b8857dcf323e496dcf7d8ee95` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/033.response.wire.bin` | 457 | `067165ad344e3786362723b59975c096207ffde6484c7f11932cc16826bd176b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/034.request.bin` | 326 | `73b73cb6125b2afab4ab6324716527b7b368421c6ec26c2d3165b6ad140fdb6f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/034.response.bin` | 771 | `f1eb264f9f7995c38801d90485c5731bbdf702bb069c4a9ab4910d1d72e188fd` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/034.response.wire.bin` | 454 | `5fb7f59621070609658d1931aa76b7163cce2c1cbfa1fc4f7cea1dc4a8bbddc4` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/035.request.bin` | 328 | `aacc5b4fafc2ff880fc4d5085a93d4c3ab5e8c42b35f211fa70f9d06c101126d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/035.response.bin` | 747 | `d8f28ee6663019131c8ce03a6fd3e475fb730ac25feb4cccdb6562aa5867a82a` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/035.response.wire.bin` | 437 | `78be1cc72462fbcc4021cf3e0272a5cd7fbba8e46f8c00031a26b734b92adf10` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/036.request.bin` | 308 | `ebaea8df9179bfaf4f793be8950f52bb92323396952128486d8b08e72b470b41` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/036.response.bin` | 767 | `bdb1e91aabe9a964d2277871640d382736bffa6a4425081640b9faba7a599e49` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/036.response.wire.bin` | 453 | `c85ce55396dd4336b675c163f555b0932e8fbdd7993e1d7a1a55d1a70eb2aefb` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/037.request.bin` | 326 | `73b73cb6125b2afab4ab6324716527b7b368421c6ec26c2d3165b6ad140fdb6f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/037.response.bin` | 775 | `7cf6d1228cf5e4fa06bd97aa108b2585fcd14f3bd4229d5572c2a7e1396d6b70` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/037.response.wire.bin` | 459 | `f869537b6c4951a5c871c1404e8a53c1b3dd956dbb2e5201ab70bc50a94b522c` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/038.request.bin` | 328 | `aacc5b4fafc2ff880fc4d5085a93d4c3ab5e8c42b35f211fa70f9d06c101126d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/038.response.bin` | 774 | `1813e24bdfc09ec5e62f79c8c7c9d75c9b494c8b98e53179633ce21bf100714b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/038.response.wire.bin` | 456 | `e2c5ee465ab6b888a33b25e34a851709ad38246544d12cdae26af4eac2a4cb38` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/039.request.bin` | 308 | `ebaea8df9179bfaf4f793be8950f52bb92323396952128486d8b08e72b470b41` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/039.response.bin` | 768 | `4d3dbc2e0ef523b431b5a6d1befcf920b214dc792a7f783b85dc2d564cfa4ed5` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/039.response.wire.bin` | 454 | `f251cefb49b42dd251f7fa84b0b7ff0cc622879d04ba5dd794777695b77393cd` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/040.request.bin` | 326 | `73b73cb6125b2afab4ab6324716527b7b368421c6ec26c2d3165b6ad140fdb6f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/040.response.bin` | 780 | `e63ed5fa75bf86a93c3865ef2a70dbe102926d028e2453afa0ec111236e60ad2` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/040.response.wire.bin` | 462 | `6b07a7a8bd94e1cb57538524698e7a9fc1c84ceba7c36808758a12028838a35d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/041.request.bin` | 328 | `aacc5b4fafc2ff880fc4d5085a93d4c3ab5e8c42b35f211fa70f9d06c101126d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/041.response.bin` | 749 | `6eaa49e2923db108b2ec081193909fc43ad606ca8b73d351d3806d66a337ac99` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/041.response.wire.bin` | 440 | `98404ec91236d96a2733740597609fa61d4025f80c96fa1b3eb61003c101cbee` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/042.request.bin` | 308 | `ebaea8df9179bfaf4f793be8950f52bb92323396952128486d8b08e72b470b41` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/042.response.bin` | 767 | `4ec6e720c5ea232e6c72c1dbe14e83ebbb9bc6c2b263a0e494f69af47dc71094` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/042.response.wire.bin` | 454 | `9c60a361c9da65428c224275a9826ec8bd6de757c111ea79354f4ce48a380fca` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/043.request.bin` | 326 | `73b73cb6125b2afab4ab6324716527b7b368421c6ec26c2d3165b6ad140fdb6f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/043.response.bin` | 757 | `32e4c28a45b78d7996e5be77582ceb8a4625feef34240bbaa150579a42422899` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/043.response.wire.bin` | 445 | `ad0eab290d081bb77782fd0454a45cd215e5091d1ec0bcf4e891147b972aa7b8` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/044.request.bin` | 328 | `aacc5b4fafc2ff880fc4d5085a93d4c3ab5e8c42b35f211fa70f9d06c101126d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/044.response.bin` | 764 | `5c6e229ca96998e7aaae1b453089590a568f85cd78c60fc36049a37679e6bddd` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/044.response.wire.bin` | 451 | `e71955a4446f4db7cb1c07f28ef2b654f623a392613ee9631a41e4c98876f278` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/045.request.bin` | 308 | `ebaea8df9179bfaf4f793be8950f52bb92323396952128486d8b08e72b470b41` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/045.response.bin` | 748 | `f3524f7aff24e1e460a83c0a6850e11846f645f6469976e813968b2f83b8f3f5` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/045.response.wire.bin` | 438 | `018c50304e8a8e47235e39b5096e94646b5e49177f2854ca26db2ef05630a6a7` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/046.request.bin` | 326 | `73b73cb6125b2afab4ab6324716527b7b368421c6ec26c2d3165b6ad140fdb6f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/046.response.bin` | 775 | `1c9f21aca97ff23680fe2e551f5851ee2aa102e7c6d3e83dd316715bc4e5c45e` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/046.response.wire.bin` | 459 | `567aac4e6c39ff706f7868fe4eaa9deae318a14a12ab8b12c8e3e6dd6b3ce46d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/047.request.bin` | 328 | `aacc5b4fafc2ff880fc4d5085a93d4c3ab5e8c42b35f211fa70f9d06c101126d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/047.response.bin` | 767 | `d4d5daca8c4219464048dbeabedf441e37892db0d41d6951d817b010cf470d2f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/047.response.wire.bin` | 454 | `abb9d73529b338f995accbbc4d8d3b9dfe4ab45dd8bd370e582d0415a344410d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/048.request.bin` | 308 | `ebaea8df9179bfaf4f793be8950f52bb92323396952128486d8b08e72b470b41` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/048.response.bin` | 775 | `ad399c1628c0d9d163dbf7c96cdf969c20d4c063b7905e3bc5be7d93d9e581b3` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/048.response.wire.bin` | 458 | `5dd1e8de177d638fb75611936bc0a73261b53aa5b04baa024945c8fe43c0aca1` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/049.request.bin` | 326 | `73b73cb6125b2afab4ab6324716527b7b368421c6ec26c2d3165b6ad140fdb6f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/049.response.bin` | 775 | `865cf20dd6b071ce5c34ec86b682a5013a28b3bca848e772f803b0f80474b332` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/049.response.wire.bin` | 457 | `c2b5d51c2d9648bfe48c8c70c53d1f2587692bde36b8b01b591d5c8b8dbaa03a` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/050.request.bin` | 328 | `aacc5b4fafc2ff880fc4d5085a93d4c3ab5e8c42b35f211fa70f9d06c101126d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/050.response.bin` | 747 | `c1865c3f3e19fb73546c817425d1571a9306ecba989ceb9aa6068c48dbb95ef6` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/050.response.wire.bin` | 438 | `97b3a5c294e1bc2a6efa55160ac069f3b97b370115055f88bc8df0c7b54bb8b0` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/051.request.bin` | 308 | `ebaea8df9179bfaf4f793be8950f52bb92323396952128486d8b08e72b470b41` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/051.response.bin` | 749 | `defd08e48043e05d3810933bc39c6c2e26a6d437e79e7b278bbc17648cba4f4f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/051.response.wire.bin` | 440 | `f6ad2d9b1a8dac296350f8aefdb55bcf7235eb90b260eb2c886f6a05476312b3` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/052.request.bin` | 326 | `73b73cb6125b2afab4ab6324716527b7b368421c6ec26c2d3165b6ad140fdb6f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/052.response.bin` | 775 | `25d89c7ad4a0b23efceb24aa3c76ec705930c5efb028516b6ea88b79076d4916` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/052.response.wire.bin` | 458 | `b3186e9a5b08af4ba61080c5dc36441db72aa6c6f0f68cb4fabd2a2b6e2e3a56` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/053.request.bin` | 328 | `aacc5b4fafc2ff880fc4d5085a93d4c3ab5e8c42b35f211fa70f9d06c101126d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/053.response.bin` | 765 | `3b3ee7cd3d9e7ad35012d84a21d7432f490684e8993558e733f79a9f7527bf6a` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/053.response.wire.bin` | 451 | `1dc3334b96e6da21ea75f8367fe318e21b64491d02d88bdcc2602d05145e81ea` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/054.request.bin` | 308 | `ebaea8df9179bfaf4f793be8950f52bb92323396952128486d8b08e72b470b41` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/054.response.bin` | 775 | `38195a0491c60e6456b5c5af40f4e83142300a9f15ec5e4f5adb4e6ba0562ebe` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/054.response.wire.bin` | 459 | `7e919b2a13dfff0fc4e73779c23e481555884c0299398be9c38b14d74a7f5114` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/055.request.bin` | 326 | `73b73cb6125b2afab4ab6324716527b7b368421c6ec26c2d3165b6ad140fdb6f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/055.response.bin` | 744 | `316a3835ceda4bd807096857912aab7960e77c4938c525de69b233a6de04463d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/055.response.wire.bin` | 440 | `76027e574fc65fd09f38b8b51840069cb563b3a99a528032b8c4e2b2702eb938` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/056.request.bin` | 328 | `aacc5b4fafc2ff880fc4d5085a93d4c3ab5e8c42b35f211fa70f9d06c101126d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/056.response.bin` | 775 | `868b8ea2b8cc8741667b0979c6ea7332931c1685ee006d4940a6c531e470fcfc` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/056.response.wire.bin` | 459 | `a3e47836a5c49927325fe257c668deeb256970f1beaded49d96b0fc3eb910806` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/057.request.bin` | 308 | `ebaea8df9179bfaf4f793be8950f52bb92323396952128486d8b08e72b470b41` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/057.response.bin` | 775 | `add91d178b33c8c6ccae14ab7659e918305ddd5dd95f37aed5b80dada9ed6e8e` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/057.response.wire.bin` | 458 | `40b4033e6d86fb8e81fc89e18a465d4a1089ecc2cf6ebc3b7cf8ff0dabc36ada` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/058.request.bin` | 326 | `73b73cb6125b2afab4ab6324716527b7b368421c6ec26c2d3165b6ad140fdb6f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/058.response.bin` | 775 | `8f48f59ed97d4662b30efa6954e516f7514e517de38123ea4c77c272d0b5026b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/058.response.wire.bin` | 459 | `dff49a8beff4ba8f70e79b59a67acded847f2c5bcf278e145c21447462f27717` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/059.request.bin` | 328 | `aacc5b4fafc2ff880fc4d5085a93d4c3ab5e8c42b35f211fa70f9d06c101126d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/059.response.bin` | 761 | `07d8e4d89ba54790092c91d5a3c4059865347334737423a4656ec14d2b9623f7` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/059.response.wire.bin` | 448 | `48f7e1f0960d5be43e6e3c8782776bb1a023bdc2b72b0438c160b13847c5a1ba` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/060.request.bin` | 308 | `ebaea8df9179bfaf4f793be8950f52bb92323396952128486d8b08e72b470b41` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/060.response.bin` | 768 | `c8466a50f40774c9def11a0c0891c5adec7d993fb21a29c8bcdc80586207d26c` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/060.response.wire.bin` | 455 | `b8e6e864b2f114978879921ad02483c2e8178a02f5f2a01fd49d0e2dcba7ceb9` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/061.request.bin` | 326 | `73b73cb6125b2afab4ab6324716527b7b368421c6ec26c2d3165b6ad140fdb6f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/061.response.bin` | 744 | `0fa206c269d8df3ddf0f968ae1ac4a8b706fdcebf01a68f00218db47db80013a` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/061.response.wire.bin` | 439 | `9210e779a75a2f90d4770c3224189b4232da5366d60568a4448a7a5fb79659aa` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/062.request.bin` | 328 | `aacc5b4fafc2ff880fc4d5085a93d4c3ab5e8c42b35f211fa70f9d06c101126d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/062.response.bin` | 748 | `7c457869749dd34a21d6a5c0b74505f211de093c72f66133ca4665ba50b6eeb1` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/062.response.wire.bin` | 437 | `aa92aa98025684efd22d10b59add29093b1698c8bf3cbc84e59b40659013a71a` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/063.request.bin` | 308 | `ebaea8df9179bfaf4f793be8950f52bb92323396952128486d8b08e72b470b41` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/063.response.bin` | 749 | `44e9ebc63d366604cf396d7d105876ae352ff1792255b3d17aea83496763031f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/063.response.wire.bin` | 440 | `d46dbb688b203aa5f9d12ff889272acbe2148b50ed54d700a5ed3f6d333a3899` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/064.request.bin` | 326 | `73b73cb6125b2afab4ab6324716527b7b368421c6ec26c2d3165b6ad140fdb6f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/064.response.bin` | 775 | `989cc83f8e0a7b85e5bfd9c9cf437785fb9584e8bb4147e8b13b57d12a94d7a5` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/064.response.wire.bin` | 459 | `957dac8b7c45eb5f927a386d94338ad1d914aeba619d0d8933294bf00b0a4b51` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/065.request.bin` | 328 | `aacc5b4fafc2ff880fc4d5085a93d4c3ab5e8c42b35f211fa70f9d06c101126d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/065.response.bin` | 775 | `319c084f728264075bab51d6503561d2ab9a631cfe34aef7c6bd08132084d3c3` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/065.response.wire.bin` | 458 | `fb1cf9a84c46eba42083e6ffb114de984977475240710779b501724d0757ce3a` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/066.request.bin` | 308 | `ebaea8df9179bfaf4f793be8950f52bb92323396952128486d8b08e72b470b41` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/066.response.bin` | 768 | `edf6b7856b87cc4431efd5ce761355deba69be9e1bdae67331992cfacc0d2fa3` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/066.response.wire.bin` | 453 | `36beb1a1bad8392ea8daf0a9b975266c8f2dc962fbcf0ff7092d7bfb223e8854` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/067.request.bin` | 326 | `73b73cb6125b2afab4ab6324716527b7b368421c6ec26c2d3165b6ad140fdb6f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/067.response.bin` | 744 | `0e6fd6f0963a0b7f412d6751224facdd5a84f14333960ef1f24591c370490a9c` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/067.response.wire.bin` | 439 | `f0c89042be243618d1d2261de4b249543263b88a7584e59b97755190130955b7` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/068.request.bin` | 328 | `aacc5b4fafc2ff880fc4d5085a93d4c3ab5e8c42b35f211fa70f9d06c101126d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/068.response.bin` | 776 | `de3bbd216428545ac1790a995115ab8c87155aa2d2c14457afb51f9e6ebcc480` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/068.response.wire.bin` | 459 | `f77eadd1811805b8800d400ce8dfff95de1b496415af2fba409a37a37892c8d1` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/069.request.bin` | 308 | `ebaea8df9179bfaf4f793be8950f52bb92323396952128486d8b08e72b470b41` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/069.response.bin` | 747 | `a2e234f55d95d7a8512c7a2bccd57e0e2447cc905ec162f9c9935d8cf6341efc` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/069.response.wire.bin` | 439 | `15f6bad829ec5bb799e4e2e803812cf79b805c39d3569dd4709434b69ee9c2ab` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/070.request.bin` | 326 | `73b73cb6125b2afab4ab6324716527b7b368421c6ec26c2d3165b6ad140fdb6f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/070.response.bin` | 744 | `669c485963468f9543c74a8608229c6f90236dc5f09b630cadfa001b9be4df8f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/070.response.wire.bin` | 440 | `6bdfbdcd35ca0bd3497027f362292a62e0aea148399ac52aaa63010fc3efbf70` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/071.request.bin` | 328 | `aacc5b4fafc2ff880fc4d5085a93d4c3ab5e8c42b35f211fa70f9d06c101126d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/071.response.bin` | 775 | `6b62a573697f2a0cc61ec58d17a3d79ccac4a26fb1f88df58c91aa3b5509bb0e` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/071.response.wire.bin` | 458 | `a040b5ddc4348604a5be0e87fc1035f8347988481758e98419bd83c820030e48` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/072.request.bin` | 308 | `ebaea8df9179bfaf4f793be8950f52bb92323396952128486d8b08e72b470b41` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/072.response.bin` | 766 | `1b9421b9fdf19c7d292082f5e7da5296980bbb84bf1f7314688ce67b9401dc9e` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/072.response.wire.bin` | 448 | `16996ab8c9663507d298f95fde5ac6cb5b196a00988f7154f510fab42b19c23c` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/073.request.bin` | 326 | `73b73cb6125b2afab4ab6324716527b7b368421c6ec26c2d3165b6ad140fdb6f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/073.response.bin` | 753 | `9c740f725a9d4e56a1ac05ff142800b65cad1c1d44cc60cb6a9dba07ea6e3aa0` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/073.response.wire.bin` | 446 | `fb93725597d4f531e491f20353e60878c265e9ae3c34dcecc5cf658275aedccb` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/074.request.bin` | 328 | `aacc5b4fafc2ff880fc4d5085a93d4c3ab5e8c42b35f211fa70f9d06c101126d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/074.response.bin` | 775 | `d20a258fe8ee03e0d88e98dadbbbe39b91b08b57f6cf83fe620b82b0a38ddfd6` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/074.response.wire.bin` | 459 | `d267584598bae936d13112936494a8a687609fa77dc8176a6b2ab130259bb93a` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/075.request.bin` | 328 | `06a20625e9ecdb0f119be3eba2d1eb0984e65a98f3526caf20c603ccdf1fbbd2` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/075.response.bin` | 89 | `708c785ac2a0a3b19c90b8bca78b9f639cbc971c24a7c5a8a4ce2162d12e2b26` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/grok/raw/075.response.wire.bin` | 89 | `708c785ac2a0a3b19c90b8bca78b9f639cbc971c24a7c5a8a4ce2162d12e2b26` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/pages/argon_range_page.html` | 146865 | `caa8d4aa6c4eb52eb4051ce3d68f50f86b5bc99b0615eda134a8d0a66db3302f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/pages/grok_range_page.html` | 409190 | `8b557b3a915d3928e23bb0044fa7197bbebae97c1b43e4ef63c4f39ede6a509a` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/pages/range.json` | 855 | `bcf844f25e844d6be4bf3c67d7977ac1aae01e4856dd963f0fa00fb6b4d2ce63` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/references/claude-opus-4-6.body.bin` | 224126 | `ecb07e63f812ff3957884eaeb3eefabe62231ba4fb855d0c659b81c1fae71988` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/references/claude-opus-4-6.json` | 1962 | `1198da0250b4c9b3f71e51a4be6e36a65bd6aafdfe6aabc6c0243bad4a2bcd75` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/references/claude-opus-5-5.body.bin` | 224207 | `66f0e99335660ab1ea584e74360818e7ef38fe60bc547e24de3a57c870705b04` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/references/claude-opus-5-5.json` | 2087 | `91f45fd0c3ea988d0851950ebefece1dec0895749a68a0d94c0b9a68d2535008` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/references/claude-sonnet-4-6.body.bin` | 224128 | `9c239ccb6c08122ccb9e46f8b6744dc5383d3f00ee5d6ecc6a7c6c3ba047bd1d` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/references/claude-sonnet-4-6.json` | 1966 | `de8f4f84b25353a22f00e399e368df239bfea38a250257acb00d077aa3ca15d1` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/references/claude-sonnet-5-5.body.bin` | 224207 | `478d002ac15849578784f2f3bea7873e4379d6a2cf7889f12f206da897ed285f` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/references/claude-sonnet-5-5.json` | 2091 | `398b0537a39a12b6b600e50791f70fce934d7bb3a822813c43b25dd7089692dc` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/references/gemini-4-argon.body.bin` | 305 | `914a1f3be0a1d3df56dbc64e32a8cafc99dcdb42ed9eb61552477e32a1267b4b` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/references/gemini-4-argon.json` | 1490 | `50d7fd4e49f03e972c94d6e4df29091cbd5209d4c4d21c6ea5ffb65a6b0fca24` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/references/gpt-6-astra.body.bin` | 349 | `8a68baa2fbf1e9fad5e651c34402836950302edaac117a398d30d21f1f2e57f1` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/references/gpt-6-astra.json` | 1783 | `a25668ae8c9478f46cd4b77dfdcf57b0084e01dca36608e4e8f2d2797903ad93` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/references/grok-4.7.body.bin` | 308 | `ebaea8df9179bfaf4f793be8950f52bb92323396952128486d8b08e72b470b41` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/references/grok-4.7.json` | 1090 | `a0323c3f6b0a2c6a0d153d4f8f315c92fc14979e4a140c90502fb93e5acdd60e` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/references/inputs.json` | 28722 | `3c2dfa788736fe4956bd57b0029c860747a6401dfd4972d540906b6ceafb4ca3` |
| `docs/ops/temperature_probe_2026-12-13/run_49183996955/summary.json` | 20007 | `4523883e7b9ca0f6878d762d50f9b8e5e9f0ca445ab5fe7e7b2320932cd063bb` |
| `docs/ops/temperature_probe_2026-12-13/xai_api_reference_redirect_headers.txt` | 2255 | `fa94bd829c7939883a1a43cba9f6d551b16e3054c39f70848270372f69a8761c` |
| `docs/ops/temperature_probe_2026-12-13/xai_api_reference_responses.html` | 864390 | `8ffd3ac6d670b530cdbf9115ac4a3aca1f73d7cf0574b55fd4bc183dfbeaff24` |
| `docs/ops/xai_redirect_probe_2026-11-22/MANIFEST.json` | 1494 | `7999d1e82c4b237a319f2e611280103c2adb1a4c8b82cea2debc2fe70a0ac0dd` |
| `docs/ops/xai_redirect_probe_2026-11-22/records.json` | 17999 | `926beccfda8f94ec1d8452c7a37d2150f8274c40b433cd740101c3dcd031bfa4` |
| `docs/ops/xai_redirect_probe_2026-11-22/summary.json` | 3716 | `f999366c07486e5228ef4aa1de283098ac388da3a58d7b3aa042376e12dbe7a8` |
| `docs/ops/xai_redirect_probe_2026-11-22/xai_may15_retirement.html` | 366961 | `0a4b8b78164d8a6614a241dc0671b97589939a20086dba4a5dc77d9f6dc9305c` |

## Not deposited

| # | Path or rule | sha256 | Reason |
|--:|---|---|---|
| 1 | `cohort_options_ruling_2026-11-21.md`, rev. 2, 24,201 B; not in the tree, held by Research | `396bc1332d457448a0b244d0b7e8db667691986b9b6c136449df2fccbcfe9baa` | Record of the three options considered on 2026-11-21. Governing text: `docs/registrations/cohort_refresh_ruling.md` sections 1 to 6, which names it by this hash |
| 2 | `docs/ops/research_rulings/dashboard_lane_scope_ruling_2026-12-09.md` | `f1e47d4200a6b105e45cb367d010959185a3faa9abeb4e53ba154f009c42fea1` | Public presentation only (PRE section 3.12, last sentence) |
| 3 | `docs/ops/research_rulings/epoch_label_wording_2026-12-10.md` | `354dd27b4ccddc8ea05622e7be43976617e1b75ac245d2665d86fee7dda4ce9e` | Public presentation only (PRE section 3.12, last sentence) |
| 4 | `docs/ops/research_rulings/epoch_label_wording_amendment_2026-12-10.md` | `2bc7b74ce58e9fb347cde3f14ce46aa9509eb70cff4fc7a86d8a38d1e838b4c1` | Public presentation only (PRE section 3.12, last sentence) |
| 5 | `docs/ops/research_rulings/h_res_61_monthly_builder_rulings_2026-12-12.md` | `cda3f2f71c1fbaad29f7d9788e1dc12368ec8efceb7cafd2ec89a01f46e01001` | Public presentation only (PRE section 3.12, last sentence) |
| 6 | `docs/ops/research_rulings/deposit_base_and_seed_rulings_2026-12-14.md` | `8f550821547a3ee6c77766c0c72d0e7fdc48e9841fd23833e545566479eff983` | Assembly of the deposit (PRE section 3.12, last sentence). Its seed ruling is carried by h_res_59_60_64 and h_res_65, both incorporated |
| 7 | `docs/ops/research_rulings/selection_bias_and_v1_json_bases_2026-12-14.md` | `18d3bb4c1ff3884a0ff7f96148f4b86f53ec620ecb2ba4d9f4ccd70603d21c13` | Assembly of the deposit |
| 8 | `docs/ops/freeze_splice_2026-12/freeze_splice_part1_2026-12-16.md` | `5184f6da700ec720c6a4fc2eb949792e059fc6807db3b7a01fb58495198fc827` | Assembly. Their effect is the registered texts. Byte-identical to Research's delivered files |
| 8 | `docs/ops/freeze_splice_2026-12/freeze_splice_part1_correction_2026-12-16.md` | `94810407d0a79972df6c321b14d2622bb252572c928fbbe4f4dfbb29e40554cb` | Assembly. Their effect is the registered texts. Byte-identical to Research's delivered files |
| 8 | `docs/ops/freeze_splice_2026-12/freeze_splice_part1_correction_edits.py` | `1c82202fe5c01d99775434247545753488e266fd51d5363b41ced70f604d07b0` | Assembly. Their effect is the registered texts. Byte-identical to Research's delivered files |
| 8 | `docs/ops/freeze_splice_2026-12/freeze_splice_part1_edits.py` | `41f9f3efb2a44daa0cc2a22a18cef550b52c0127b4eba6d7ece1d8d0c2c674ae` | Assembly. Their effect is the registered texts. Byte-identical to Research's delivered files |
| 8 | `docs/ops/freeze_splice_2026-12/freeze_splice_part2a_2026-12-17.md` | `11137e0edad0a516095b2d5a4c2dca623acea0a0323f0e2c7569cc3dfab30b3a` | Assembly. Their effect is the registered texts. Byte-identical to Research's delivered files |
| 8 | `docs/ops/freeze_splice_2026-12/freeze_splice_part2a_edits.py` | `a74fd42143deecd55c97c6361fe3211d202a78b11badca04b04fb63648834d51` | Assembly. Their effect is the registered texts. Byte-identical to Research's delivered files |
| 8 | `docs/ops/freeze_splice_2026-12/freeze_splice_part2b_2026-12-17.md` | `2b4130e49f3a8c4569eeebfc31d4ee542b53ac753fa57c27e2ef8d1ca2cb4b46` | Assembly. Their effect is the registered texts. Byte-identical to Research's delivered files |
| 8 | `docs/ops/freeze_splice_2026-12/freeze_splice_part2b_correction_2026-12-17.md` | `9e5772e445c6421c226ae89f242528f39dd9bde7fca03fed3d567a00f31e2c84` | Assembly. Their effect is the registered texts. Byte-identical to Research's delivered files |
| 8 | `docs/ops/freeze_splice_2026-12/freeze_splice_part2b_correction_edits.py` | `e4e464189b93e60bc273990ffff3bb546c34f25826795c4920897cb35d0bcdbc` | Assembly. Their effect is the registered texts. Byte-identical to Research's delivered files |
| 8 | `docs/ops/freeze_splice_2026-12/freeze_splice_part2b_edits.py` | `927f51bcee05e7f09af52da5394e2a095b1b47e0eb0a3f424d3c0d0cb34900b8` | Assembly. Their effect is the registered texts. Byte-identical to Research's delivered files |
| 8 | `docs/ops/freeze_splice_2026-12/freeze_splice_part2b_incorporated_rulings.json` | `6fbd2701845320fbf926553492d03742ef6268cec8a5e1e5f4f930e64c04b56d` | Assembly. Their effect is the registered texts. Byte-identical to Research's delivered files |
| 9 | `docs/ops/freeze_inputs_2026-12-17/freeze_splice_part2_inputs_2026-12-17.md` | `73a252d9ce317acde76e1e40a3ab5db0bfeddbdec9c15cdbdff3eaf9e454e619` | Assembly input. Its facts are in PRE and in the section 6 pages |
| 10 | `docs/RQ5-RQ6-spec-completion.md` | `cfc599e2503651ef9de38ee89b189cf397721aa043068a3da1180e4603413dec` | Working packages whose content was spliced into the registered texts (H-RES-84 for the first two). The texts name them as history or as a pointer, and the spliced text governs |
| 10 | `docs/RQ6-forced-change-reconciliation-package.md` | `d82cfb96b016a7cc822fad797ddce39d4d70f8120e76ecfcb0d72f23534b6517` | Working packages whose content was spliced into the registered texts (H-RES-84 for the first two). The texts name them as history or as a pointer, and the spliced text governs |
| 10 | `docs/RQ6-rationale-correction.md` | `bb52e6e66da9f7044ebf48048ef37d93019a6cefe7a7c11226ff28064236d00e` | Working packages whose content was spliced into the registered texts (H-RES-84 for the first two). The texts name them as history or as a pointer, and the spliced text governs |
| 10 | `docs/RQ5-pilot-window-and-Phase-A-data-integrity.md` | `cef88ad8df1f72d7c153d8e9bccb8a41d99c902a4d78681f1bfbfa34c07f1136` | Working packages whose content was spliced into the registered texts (H-RES-84 for the first two). The texts name them as history or as a pointer, and the spliced text governs |
| 11 | `CORRECTIONS.md` | `0efd8f5695aa3c55ed240d0092ed4699f327b3300d5fc0414892ec132dbdd548` | Named as the source of a past check or as a living document. Available at the deposit commit |
| 11 | `README.md` | `97057aed8750af89264cc6a7981deb783ae88945bc010d2f58f6cf742f202c47` | Named as the source of a past check or as a living document. Available at the deposit commit |
| 11 | `docs/BACKTEST_HARNESS_SCOPE.md` | `c0587f9837c2429b83c69d4f83f6ed835b8c1c1c489efa888949795f78630b78` | Named as the source of a past check or as a living document. Available at the deposit commit |
| 11 | `docs/RESEARCH_QUESTIONS.md` | `b72d1e5800adaf32e1b582e11b89bc4634bd9be604768ec520193e9ff44028cf` | Named as the source of a past check or as a living document. Available at the deposit commit |
| 11 | `docs/MODEL_CHANGELOG.md` | `e2bca2ca3393f5e6fb42915a9cd6b5eb8773e7c12556c0d1cdebc92da78edc69` | Named as the source of a past check or as a living document. Available at the deposit commit |
| 11 | `docs/RQ2-paper-leg-contamination.md` | `791abff3ce6ce34e18a223416549bc033b40c0b50c6c0bb96e6f2bf2d0478697` | Named as the source of a past check or as a living document. Available at the deposit commit |
| 11 | `docs/broker/broker_selection_research.md` | `5cde5cc207f04eddf46cebef46ed85f88b5aa24892d721eecfe246917ac37e6b` | Named as the source of a past check or as a living document. Available at the deposit commit |
| 11 | `docs/v4_landing_checklist.md` | `1e5977835dc0e183ba675d9a95ef41f17246220c1f5c30f28b17ef91b864dd58` | Named as the source of a past check or as a living document. Available at the deposit commit |
| 11 | `prompts/v2.txt` | `963e726207feec3d07934b4df80b28a4388c8b86145226d031a03e5887534f11` | Named as the source of a past check or as a living document. Available at the deposit commit |
| 11 | `reports/monthly/2026-05/data_layer.json` | `fe49903e70badd5d1bab0d69e9ac58631275d9c08f5bca25604845de9a83de71` | Named as the source of a past check or as a living document. Available at the deposit commit |
| 11 | `reports/monthly/2026-05/May_2026_Monthly_Report_rev2.pdf` | `b8a407660dcf1fb3929b7afb9f89ca1b65e2d6514bed3cb2deade58ec22ef963` | Named as the source of a past check or as a living document. Available at the deposit commit |
| 12 | Rule: data/trades/, data/performance/ | none | Append-only logs: pilot data and exploratory. Fixed by the commit, not attached |
| 13 | Rule: src/, tests/, scripts/ except the checker, .github/ | none | Code is deposited by the commit, not attached. The two builders in section 5 are the only exceptions, because each regenerates an attached file |
| 14 | `docs/ops/research_rulings/h_res_108_manifest_and_cohort_options_2026-12-17.md` | `4e1a1140b1d5684b1939f62c4de39bfa3374e6b5d591de1a14bc9abfc473cae0` | Assembly of the deposit |
| 15 | `docs/ops/research_rulings/h_res_109_upload_set_conditions_2026-12-17.md` | `9f607c96616367a318d8aafcfd27bede374611da323eb22e2dc3cdb7c5df169d` | Assembly of the deposit |
| 16 | `docs/ops/research_rulings/h_res_110_assembly_entries_and_barrier_ledger_wording_2026-12-17.md` | `126f7ab3713492835bbb30792d90cc8b6a9279cc2e9842dffd335421e6dfb013` | Assembly of the deposit |
| 17 | `docs/ops/research_rulings/h_res_111_session_10_missed_slot_ruling_2026-12-18.md` | `3374fee31a4dc832a8efcb7c01a637e218095e00dd78d2025b31eb90046cb988` | Applies registered rules (H-RES-24 §3.2–3.6; slot-identity guard §3.2) to the session-10 occurrence of 2026-12-18, after the registered texts were frozen. Not incorporated; the facts are in the integrity ledger (section 5). |
| 17 | `docs/ops/research_rulings/h_res_112_eod_occurrence_and_h_res_111_correction_2026-12-18.md` | `189d2257e13644f7c3151858940b75c93a0ef8505f29e19064f5ee16648651d0` | Applies registered rules (H-RES-24 §3.2–3.6; slot-identity guard §3.2) to the session-10 occurrence of 2026-12-18, after the registered texts were frozen. Not incorporated; the facts are in the integrity ledger (section 5). |
| 17 | `docs/ops/research_rulings/h_res_113_correction_to_h_res_112_2026-12-18.md` | `733e36e55424ead69507b415a6fba8d3426dc1ce9aae7337f468c01ea9e1099f` | Applies registered rules (H-RES-24 §3.2–3.6; slot-identity guard §3.2) to the session-10 occurrence of 2026-12-18, after the registered texts were frozen. Not incorporated; the facts are in the integrity ledger (section 5). |
| 18 | `docs/ops/research_rulings/h_res_115_v1_json_field_check_2026-12-19.md` | `3ddea372fafe248b6c8fd18930f41ac836a06fe4f41bf335357cce4946829081` | Assembly of the deposit |
| 19 | `docs/ops/research_rulings/h_res_116_may_report_and_key_exemption_2026-12-19.md` | `56e6ece8b6b0bf0dc0a1ebf6e6b59aaf8df0855e381babec930b29e9cb94bce8` | Assembly of the deposit |
| 20 | `docs/ops/research_rulings/h_res_117_manifest_generator_review_2026-12-19.md` | `06d782b611c04e8aa3b796a761ceaabc23a1f7844397f06d426c03480a400e7a` | Assembly of the deposit |
| 21 | `docs/ops/research_rulings/h_res_118_v1_json_sign_off_2026-12-19.md` | `03f9663ef653ca6b9f6e0d4c6b6bf78fdcb1bc429b6c338f33ba6b29a45f30ef` | Assembly of the deposit |
| 22 | `docs/ops/research_rulings/h_res_119_generator_ac0af1055_note_2026-12-19.md` | `7ff0d6c3363a105db554bb681934b3da768011cb63a22535b15b00d7bcdaaee3` | Assembly of the deposit |
| 23 | `docs/ops/research_rulings/h_res_120_check_7_first_parent_2026-12-19.md` | `c5b34bd2d99fcd1c736b852d34b217068c758effd9fd8d2c279ec0563b05eb23` | Assembly of the deposit |

## Key-shaped strings in saved pages

No attached file contains a credential of this project. These saved provider pages contain key-shaped strings that belong to the page's own front end:

- `docs/ops/provider_pages_2026-11-21/gemini_api_changelog.html`
- `docs/ops/provider_pages_2026-11-21/google_cloud_release_notes.html`
- `docs/ops/provider_pages_2026-11-21/google_cloud_thinking.html`
- `docs/ops/provider_pages_2026-12-15/google_changelog.html`
- `docs/ops/provider_pages_2026-12-15/google_deprecations.html`
- `docs/ops/provider_pages_2026-12-15/google_model_3_1_pro_preview.html`
- `docs/ops/provider_pages_2026-12-15/google_model_argon.html`
- `docs/ops/provider_pages_2026-12-15/google_model_carbon.html`
- `docs/ops/provider_pages_2026-12-15/google_models.html`
- `docs/ops/provider_pages_2026-12-15/google_pricing.html`
- `docs/ops/provider_pages_2026-12-15/google_whats_new_argon.html`
- `docs/ops/provider_pages_2026-12-15/google_whats_new_carbon.html`
- `docs/ops/provider_pages_2026-12-16/google_changelog.html`
- `docs/ops/provider_pages_2026-12-16/google_deprecations.html`
- `docs/ops/provider_pages_2026-12-16/google_model_3_1_pro_preview.html`
- `docs/ops/provider_pages_2026-12-16/google_model_argon.html`
- `docs/ops/provider_pages_2026-12-16/google_model_carbon.html`
- `docs/ops/provider_pages_2026-12-16/google_models.html`
- `docs/ops/provider_pages_2026-12-16/google_pricing.html`
- `docs/ops/provider_pages_2026-12-16/google_whats_new_argon.html`
- `docs/ops/provider_pages_2026-12-16/google_whats_new_carbon.html`
- `docs/ops/provider_pages_2026-12-17/google_changelog.html`
- `docs/ops/provider_pages_2026-12-17/google_deprecations.html`
- `docs/ops/provider_pages_2026-12-17/google_model_3_1_pro_preview.html`
- `docs/ops/provider_pages_2026-12-17/google_model_argon.html`
- `docs/ops/provider_pages_2026-12-17/google_model_carbon.html`
- `docs/ops/provider_pages_2026-12-17/google_models.html`
- `docs/ops/provider_pages_2026-12-17/google_pricing.html`
- `docs/ops/provider_pages_2026-12-17/google_whats_new_argon.html`
- `docs/ops/provider_pages_2026-12-17/google_whats_new_carbon.html`
- `docs/ops/temperature_probe_2026-12-13/run_49183996955/pages/argon_range_page.html`
