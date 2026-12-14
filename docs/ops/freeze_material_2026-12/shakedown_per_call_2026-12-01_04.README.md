# shakedown_per_call_2026-12-01_04.csv: provenance

- **What it is:** a derived file, not a contemporaneous capture. No per-call table was written during the shakedown (2026-12-01 to 2026-12-04). This one was rebuilt afterwards from the committed decision records.
- **Built:** 2026-12-14, by `build_shakedown_per_call.py` in this folder.
- **From:** main's `data/trades/cb_*_2026-12.jsonl`, the rows dated 2026-12-01 to 2026-12-04, for the five arms `cb_sonnet`, `cb_opus`, `cb_astra`, `cb_grok` and `cb_argon`. Those rows are byte-identical at `8258eff38`, the end-of-day tick of 2026-12-04, and at main `b283097f6`, where the table was built.
- **By:** the recompute tool's own code, `scripts/calibration/recompute_2026_12_04.py` and the `calibrate_refreshed_arms.py` it loads, at commit `d45cc6288` (2026-12-05, "Recompute tool: explicit ET day bounds, independent of the time of day"). That is the last commit to `scripts/calibration/`; the code is unchanged at `b283097f6`. The rows are the tool's `shakedown_obs()` output, with per-row fields from the same records.
- **Check:** the table reproduces every shakedown figure in `summary_of_record_2026-12-05.json` (sha256 `258822a2…`), all five arms and both legs, with 0 mismatches.
- **Columns:** 490 rows. The screening rows have no finish class, because production doesn't log one for that step. `output_tokens_logged` holds the count as logged: `output_tokens` on the trading leg, `screening_tokens` on the screening leg.
- **File:** `shakedown_per_call_2026-12-01_04.csv`, sha256 `1317ce05a52222ba6c9c1a440c9c103e46549408a0a8edccf9341fdf87e541a6`, 69,886 B. This note is kept beside it so that the CSV stays plain for CSV readers.
- **Ruling:** accepted as a derived file by `deposit_base_and_seed_rulings_2026-12-14.md` section 3 item 1.
