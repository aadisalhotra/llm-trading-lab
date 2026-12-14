# The Temperature Probe — Research's Recomputation from the Capture

- **Status:** Research's record of 2026-12-13. It recomputes `probe_outcome_rulings_2026-12-13.md` from the capture on `review/probe-capture-2026-12-13` at `42f18b3fa74921b4c4ebbd293b779d70afeb5791`, read by Research. Every cell of that ruling stands, and the cells are final for the freeze. Zero markers.
- **Inputs:**
  - `per_call_table.csv`, sha256 `8c82a645b6266bf4b1df223ad35d5ea29811e4a5c34036a13c4ebf87f59581d5`, 166 rows;
  - `capture_summary.json`, sha256 `ed91ed9d99a247822c137861698beda06a3e882ec40698b7ee3711bb259b8631`;
  - `run_49183996955/` and its `MANIFEST.json`.

## 1. Integrity

1. **The manifest holds.** All 521 entries are present, and every file's sha256 matches.
2. **The byte check holds on all 166 calls.** For each call:
   - the sent body hashes to its recorded value;
   - the inserted text sits at the recorded offset;
   - the body with that insertion removed hashes to the reference body;
   - the recorded content length equals the body's length;
   - the response body hashes to its recorded value.

   Failures: 0.
3. **The quoted passages are in the saved pages:**
   - **Grok** (`grok_range_page.html`, sha256 `8b557b3a…a509a`): "between 0 and 2. Values above 1 are sampled at 1."
   - **Argon** (`argon_range_page.html`, sha256 `caa8d4aa…3302f`): "range from [0.0, 2.0]", and "silently ignored on Gemini 3.6 Flash and newer models."

## 2. Readings, recomputed from the response bodies

| Arm | Calls | Research's reading | Table's class |
|---|---|---|---|
| four Claude identifiers, temperature 1 and 0 | 8 | rejected: 400, the body names `temperature` | rejected |
| four Claude identifiers, `top_p` 0.9 | 4 | rejected: 400, the body names `top_p` (ruling §5) | failed, which this reading supersedes |
| `gpt-6-astra`, 0.3 | 1 | rejected: 400, "does not support 0.3 … Only the default (1) value is supported" | rejected |
| `gpt-6-astra`, 1 | 1 | accepted: 200 | ok |
| `grok-4.7`, 5.0 | 1 | rejected: 400, "Temperature must be less than 2 but temperature = 5" | rejected |
| `gemini-4-argon`, 5.0 | 1 | rejected: 400, INVALID_ARGUMENT on `generation_config.temperature` | rejected |

## 3. The method arms, recomputed

**Every call was valid in every condition, with no invalid responses.**

| Arm | Default | Low (0) | High (2) | One-sided p, high − low | Class |
|---|---|---|---|--:|---|
| Grok | 42 ×25, 0 bits | 42 ×25, 0 bits | 42 ×24, 7 ×1, 0.2423 bits | 0.5026 | inconclusive |
| Argon | 42 ×25, 0 bits | 42 ×25, 0 bits | 42 ×25, 0 bits | 1.0 | inconclusive |

**Grok's cap comparison:** two-sided p = 1.0, gap +0.2423 bits. That is "consistent with the documented cap" by the rule as fixed, with no power, as ruled.

**The permutation of record is reproduced exactly:** `random.Random(20261204)`, a fresh generator per test, 10,000 successive in-place shuffles of a pool ordered low then high, and p = (1 + count) / 10,001. It gives a count of 5,026 and p = 0.5026.

**Research's earlier 0.496 is explained.** The same generator with the pool ordered high then low gives 4,947, p = 0.4948. With one non-modal answer in 50, the p-value is a coin's chance, and its third digit depends only on the pool's order. The figure of record is 0.5026, and the pool's order is part of the implementation of record.

## 4. Status

The cells of `probe_outcome_rulings_2026-12-13.md` §2 to §5 are final, and they go into the configuration table at the freeze as written. Item 6 of `cohort_refresh_ruling.md` §7 is complete for all five arms and for the two Claude snapshots.
