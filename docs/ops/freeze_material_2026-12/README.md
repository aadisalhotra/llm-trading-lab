# Freeze material, December 2026

Committed for Research's freeze splice (hub H-OPS-124 item 2; additions under H-OPS-125 item 2, H-OPS-127 item 2 and H-OPS-128 item 2). Every file is
byte for byte as it was produced. `.gitattributes` turns off line-ending
conversion, because the five JSON files use CRLF line endings. All of it is read-only output: nothing here
changes configuration or the books.

## Files

| File | sha256 | Bytes | What it is |
|---|---|--:|---|
| `summary_of_record_2026-12-05.json` | `258822a239cc61bb4ccff301b158c2c1a15e99e6fadce1102a0ddc962ce98e6b` | 8,246 | The corrected recompute summary of record. It is the output of `scripts/calibration/recompute_2026_12_04.py` with the ET day-bounds fix (`d45cc6288`), run with `--through 2026-12-04` and the replay calls: 249 ticks, 200 of them in November and 49 in the shakedown. |
| `venue_overhead.json` | `3d573812b587bb4d8516d812f6e6c08a9ee096136726cc450cc3eeea86b7618c` | 9,416 | The overhead check behind D = 810 (H-OPS-75): worst O+V+S = 134.973 s at 20261201T173408Z. |
| `push_times.json` | `1dd9cf0ea8b2c91ff76f461a9cc8b4bc627bc9dd4cf12ab8ca3967cb18a99dca` | 12,803 | Push times over 50 ticks (H-OPS-75): the longest is 5 s. |
| `shakedown_per_call_2026-12-01_04.csv` | `1317ce05a52222ba6c9c1a440c9c103e46549408a0a8edccf9341fdf87e541a6` | 69,886 | The shakedown's per-call table, 490 rows: a derived file (see below). |
| `shakedown_per_call_2026-12-01_04.README.md` | `20b3df02f1e18355a4b57224be2606ddc5466af742ce59793ab889af3770146e` | 1,802 | The table's provenance header, kept beside it so the CSV stays plain. |
| `replay_calls.csv` | `f7d5ee2296e75e8813eabd4f89674e813bb765ab4d93eca6bbf19824d62ab2b0` | 115,231 | The 12-03 replay's per-call table, 343 rows: the evidence of record (see below). |
| `raw_usage_hashes.txt` | `0ac2d1903ccebc24ca7c960b179dbbbf27d2d4ba2178948eebe9eabd1f848780` | 63,438 | The replay's raw usage and wire hashes, one line per call (343), from the same run. |
| `replay_summary.redacted.json` | `ad92b6ea03b1ee59dd9d091c7fc9b13fb8b16f8e8e16889adce17eef2b22d655` | 34,513 | A redacted copy of `replay_summary.json` (`692158fb…`), the file `replay_outcome_record_2026-12-03.md` cites (see below). |
| `summary_of_record_superseded_bcfc794a.json` | `bcfc794ad098959d0407b62c18e0a46676daf67a31b0fb982a4ec28ca62abcf0` | 8,246 | Provenance: the summary before the day-bounds fix. It counted no ticks from 2026-11-06, so it has 236 ticks, not 249. D was unaffected. |
| `tick_runs.json` | `21e46568e335459f3f4c0eb14f65c907d3f78b23f95c75791bf12ede08a7cb26` | 11,303 | Provenance: the tick-to-run matching used by `push_times.py`. |
| `venue_overhead.py` | `7d8d1ae91f273c5a3ed01db8938f6f16b541449b7a7c2786521a43b62a3bef0d` | 3,507 | Provenance: the script that wrote `venue_overhead.json`. |
| `push_times.py` | `d89e0a50f2f6e723c620c5d1ebb380dcc6a34e76bdb0cf7410c32648ddea92d7` | 1,524 | Provenance: the script that wrote `push_times.json`. |
| `build_shakedown_per_call.py` | `5b91c581e67a736876b1cad1bfe8f78cb2bcdcfa170eb8a2a0d3420c930efdea` | 2,693 | Provenance: the script that wrote the shakedown table and checked it against the summary. |
| `deposit_census_2026-12-14.csv` | `881f2aa8aeb0bae31dbb276a28b005f5000f4dd55840e0f63e5d85df07055749` | 10,460 | A working file (see below). |
| `build_deposit_census.py` | `d51409ae553b1962e1fd43756f9607701dfbd093a8346c9de02d9f7b194c5860` | 2,743 | Provenance: the script that wrote the census. |

## The shakedown per-call table

**A derived file, not a contemporaneous capture.** It was built on 2026-12-14
from main's `data/trades/cb_*_2026-12.jsonl`, using the rows dated 2026-12-01
to 2026-12-04, which are byte-identical at `8258eff38`. It was built by the
recompute tool's own code at `d45cc6288`.

It reproduces every shakedown figure in the summary of record with 0
mismatches. The full provenance is in
`shakedown_per_call_2026-12-01_04.README.md`. Research accepted it as a
derived file (`deposit_base_and_seed_rulings_2026-12-14.md` section 3 item 1).

## The replay files

**`replay_calls.csv`** is the CSV export of `replay_calls.jsonl`, the replay
input to the summary of record.
- It matches the copy Research used for `replay_outcome_record_2026-12-03.md`
  (`f7d5ee22…`), so it is the evidence of record (ruling section 3 item 2).
  No rebuild is needed.
- The JSONL was removed by Windows Storage Sense's temporary-file cleanup,
  between 2026-12-05 and 2026-12-13. The ledger records it
  (`operational_events.2026-12[replay_calls_jsonl_cleared]`).
- Recomputing the summary of record's replay part from the CSV is untested.

**`raw_usage_hashes.txt`** comes from the same run, 2026-12-03 18:40 ET. It
holds no personal identifier and is deposited as it is.

**`replay_summary.redacted.json`** is a redacted copy of `replay_summary.json`.
The redaction follows the four conditions of `h_res_76_78_rulings_2026-12-14.md`
section 1.5:

1. **Its own hash.** This copy is `ad92b6ea03b1ee59dd9d091c7fc9b13fb8b16f8e8e16889adce17eef2b22d655`,
   34,513 B. It is a redacted copy of the file `replay_outcome_record_2026-12-03.md`
   cites, `692158fbda7306758cca6599b10a28b5f19c8fe94287a3e799e3f2876d39b7b6`,
   34,509 B.
2. **The substitution.** The original's local file paths start with the
   Windows user-profile path. Each occurrence of that prefix becomes
   `C:\Users\<user>`.
   - In the JSON bytes, which escape every backslash, the replaced string is
     15 bytes and its replacement 17 bytes.
   - It occurs twice, at `csv.path` and `raw_usage_hash_list.path`, so the
     file grows by 4 bytes.
   - The two paths, as they read in this copy:
     - `C:\Users\<user>\AppData\Local\Temp\claude\e47af07d88cbfafb\e129e0e3-feff-40c9-be21-02c510a77727\scratchpad\replay\replay_calls.csv`
       (141 bytes as escaped; 139 in the original);
     - `C:\Users\<user>\AppData\Local\Temp\claude\e47af07d88cbfafb\e129e0e3-feff-40c9-be21-02c510a77727\scratchpad\replay\raw_usage_hashes.txt`
       (145 bytes as escaped; 143 in the original).
   - Nothing else differs. Reversing the substitution gives the original
     byte for byte.
3. **The original stays off the repository.** The PI keeps it, and it can be
   checked against `692158fb…` on request.
4. **The outcome record is not edited.** Its hash remains true of the original.

## The deposit census

This is a working file. It lists, at main `b283097f6`, the files the 11-18
deposit landing put on main, the files of deposit batches 2 and 3 (which never
landed), and every file under `docs/registrations/` and `docs/prereg/`. Each
row gives the file's last commit on main, the sha256 and size of main's copy
(both as stored in git and as checked out), and the batch-2 and batch-3
hashes, with whether each equals main.

Research has since ruled the bases (`deposit_base_and_seed_rulings_2026-12-14.md`
section 1; landed on `review/deposit-base-2026-12-14`). `DEPOSIT_MANIFEST.md`
is generated by script after the freeze splice (section 1.4), not from this file.

## Left out

The raw GitHub jobs API responses (`github_jobs_api_2026-12-01_04/`, 52 files)
are not committed. `runs_p1.json` carries a commit author's email address and
name 32 times each.

## Key check

`scripts/check_saved_pages_for_keys.py` was run over every file in this
directory, this README included: 17 files, compared against 16 `.env` values.
It found no match and no key-shaped strings. The three files added in the
second commit, and this README, were checked again before that commit.
