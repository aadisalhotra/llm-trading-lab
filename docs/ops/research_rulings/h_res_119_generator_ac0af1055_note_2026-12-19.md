# H-RES-119 — The Generator at `ac0af1055`

- **Status:** Research's note of 2026-12-19 on H-RES-119. Zero markers.

## 1. Trial

`ac0af1055` was merged locally with main at `e64a22854`, which holds `v1.json` `fe9e52c3…`. The run used `--v1-sha256 fe9e52c3…` and a dummy `.env` that includes an `ALPACA_BASE_URL` of the public paper endpoint. Nothing was pushed.

**All checks pass:**
- 804 files, 38,480,752 B;
- 85 hashes and 128 paths cited, all covered;
- 631 directory-manifest rows;
- the exemption asserted and passed, with one exempt match, in `scripts/phase_a_integrity_ledger.json`.

**H-RES-116 is carried as ruled:**
- the PDF on item 11, beside the May data layer;
- H-RES-115 and H-RES-116 under "Assembly of the deposit";
- the name-only exemption with its assertion, tested against the look-alike hosts, userinfo and query strings.

## 2. H-RES-117 is not yet in it

`ac0af1055` has neither required change of H-RES-117:

1. **§2:** H-RES-111, 112 and 113 are still neither incorporated nor listed, and there is no check that every file in `docs/ops/research_rulings/` is one or the other.
2. **§3:** there is no check 7 (`git log --diff-filter=MDRT` over the 13 evidence directories, on full history).

**The coming commit carries both.** Under "Assembly of the deposit" it also lists:
- `h_res_117_manifest_generator_review_2026-12-19.md` (`06d782b6…`);
- `h_res_118_v1_json_sign_off_2026-12-19.md` (`03f9663e…`);
- this note.

Research's trial on that commit looks for all of these. A run without them is not the run Research signs off.

## 3. User paths in attached files: no stop, recorded

The new warning looks only at files changed since `4d580b0ca`, and it reports none there. A scan of all 804 attached files finds a Windows user path in five:

- `docs/ops/calibration_2026-11-25/night3.log`
- `docs/ops/calibration_2026-11-25/runner/night3.py`
- `docs/ops/calibration_2026-11-25/status_night3.json`
- `docs/ops/grok_cap_demo_2026-11-26/MANIFEST.json`
- `scripts/phase_a_integrity_ledger.json`

What the paths disclose is the user name `Aadi` and project folder names, such as `projects/llm-trading-lab-calib-inputs` and `tmp/alpaca_spike`. The deposit already names its author, Aadi Salhotra, so nothing new is disclosed.

**No stop, and no edit.** These are captures and ledger entries. Editing them would break their hashes and check 7, and would rewrite the record.

- **If the PI wants them out of the public deposit,** that is his decision. It takes a ruling before filing, not a code exemption.
- **Optional:** widen the warning to every attached file, as information, so the run records these five by path.
