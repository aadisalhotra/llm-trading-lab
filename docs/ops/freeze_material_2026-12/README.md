# Freeze material, December 2026

Committed for Research's freeze splice (hub H-OPS-124 item 2). Every file is
byte for byte as it was produced. `.gitattributes` turns off line-ending
conversion, because the five JSON files use CRLF line endings. All of it is read-only output: nothing here
changes configuration or the books.

## Files

| File | sha256 | Bytes | What it is |
|---|---|--:|---|
| `summary_of_record_2026-12-05.json` | `258822a239cc61bb4ccff301b158c2c1a15e99e6fadce1102a0ddc962ce98e6b` | 8,246 | The corrected recompute summary of record. It is the output of `scripts/calibration/recompute_2026_12_04.py` with the ET day-bounds fix (`d45cc6288`), run with `--through 2026-12-04` and the replay calls: 249 ticks, 200 of them in November and 49 in the shakedown. |
| `venue_overhead.json` | `3d573812b587bb4d8516d812f6e6c08a9ee096136726cc450cc3eeea86b7618c` | 9,416 | The overhead check behind D = 810 (H-OPS-75): worst O+V+S = 134.973 s at 20261201T173408Z. |
| `push_times.json` | `1dd9cf0ea8b2c91ff76f461a9cc8b4bc627bc9dd4cf12ab8ca3967cb18a99dca` | 12,803 | Push times over 50 ticks (H-OPS-75): the longest is 5 s. |
| `shakedown_per_call_2026-12-01_04.csv` | `1317ce05a52222ba6c9c1a440c9c103e46549408a0a8edccf9341fdf87e541a6` | 69,886 | The shakedown's per-call table, 490 rows (see below). |
| `replay_calls.csv` | `f7d5ee2296e75e8813eabd4f89674e813bb765ab4d93eca6bbf19824d62ab2b0` | 115,231 | The 12-03 replay's per-call table, 343 rows (see below). |
| `summary_of_record_superseded_bcfc794a.json` | `bcfc794ad098959d0407b62c18e0a46676daf67a31b0fb982a4ec28ca62abcf0` | 8,246 | Provenance: the summary before the day-bounds fix. It counted no ticks from 2026-11-06, so it has 236 ticks, not 249. D was unaffected. |
| `tick_runs.json` | `21e46568e335459f3f4c0eb14f65c907d3f78b23f95c75791bf12ede08a7cb26` | 11,303 | Provenance: the tick-to-run matching used by `push_times.py`. |
| `venue_overhead.py` | `7d8d1ae91f273c5a3ed01db8938f6f16b541449b7a7c2786521a43b62a3bef0d` | 3,507 | Provenance: the script that wrote `venue_overhead.json`. |
| `push_times.py` | `d89e0a50f2f6e723c620c5d1ebb380dcc6a34e76bdb0cf7410c32648ddea92d7` | 1,524 | Provenance: the script that wrote `push_times.json`. |
| `build_shakedown_per_call.py` | `5b91c581e67a736876b1cad1bfe8f78cb2bcdcfa170eb8a2a0d3420c930efdea` | 2,693 | Provenance: the script that wrote the shakedown table and checked it against the summary. |
| `deposit_census_2026-12-14.csv` | `881f2aa8aeb0bae31dbb276a28b005f5000f4dd55840e0f63e5d85df07055749` | 10,460 | A working file (see below). |
| `build_deposit_census.py` | `d51409ae553b1962e1fd43756f9607701dfbd093a8346c9de02d9f7b194c5860` | 2,743 | Provenance: the script that wrote the census. |

## The shakedown per-call table

It was built on 12-13/14 from main's `data/trades/cb_*_2026-12.jsonl`, using
the rows dated 2026-12-01 to 2026-12-04. Those rows are byte-identical at
`8258eff38`, the end-of-day tick of 2026-12-04. The table was built by the
recompute tool's own code (`shakedown_obs()` in
`scripts/calibration/recompute_2026_12_04.py`).

It reproduces every shakedown figure in the summary of record: valid calls
and the largest reasoning count, for each of the five arms and both legs, with
0 mismatches. The screening rows have no finish class, because production
doesn't log one. `output_tokens_logged` is the logged count: `output_tokens`
on the trading leg and `screening_tokens` on the screening leg.

## replay_calls.csv

This is the CSV export of `replay_calls.jsonl`, the replay input to the
summary of record. The JSONL was cleared from scratch storage and is not kept.

**Gap:** rebuilding the replay figures in the summary from this CSV is
untested.

## The deposit census

This is a working file. It lists, at main `b283097f6`, the files the 11-18
deposit landing put on main, the files of deposit batches 2 and 3 (which never
landed), and every file under `docs/registrations/` and `docs/prereg/`. Each
row gives the file's last commit on main, the sha256 and size of main's copy
(both as stored in git and as checked out), and the batch-2 and batch-3
hashes, with whether each equals main.

It does not become `DEPOSIT_MANIFEST.md` until Research says which versions
are the deposit bases.

## Left out

The raw GitHub jobs API responses (`github_jobs_api_2026-12-01_04/`, 52 files)
are not committed. `runs_p1.json` carries a commit author's email address and
name 32 times each.

## Key check

`scripts/check_saved_pages_for_keys.py` was run over every file in this
directory, this README included. It compared each file against 16 `.env`
values and found no match, and no key-shaped strings.
