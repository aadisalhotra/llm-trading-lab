# Freeze Splice — Part 2a (2026-12-17)

- **Status:** Research's freeze splice, Part 2a. It holds the Part 2 items that need no input from Operations, delivered now so that the evening's verification is shorter. Apply `freeze_splice_part2a_edits.py` to the post files of `freeze_splice_part1_correction_2026-12-16.md`. Part 2b, the tables, cells, §3.9 facts and incorporated registrations, is applied on top of this. Zero markers are added. The VERIFY-marker census is unchanged at 31 / 11 / 11.

## 1. Receipt

| File | Base (Part 1 correction post) | Post | Post bytes |
|---|---|---|--:|
| `docs/PRE_REGISTRATION.md` | `62ebd7e40a86446338a62becce94f60b0da280c1e0240e9a10cf6cf6dcfd90e8` | `8c3e8c2b41d90f664a6cec211a188472ea8076c5fc80ea4f39549cf45c145920` | 88,030 |
| `docs/METHODOLOGY.md` | `92759fdc…7abce496f246a6398ea4c56e7fa128f` | unchanged | 18,841 |
| `docs/prereg/tier2_novel_sections.md` | `90b76852…f168748590ce239224cc239bdc025` | unchanged | 89,085 |

On the post tree: the checker gives 36 rows, 36 files and 0 problems. Both rulings A2 and A3 rest on are on `main` at their issued hashes: `docs/ops/research_rulings/slot_identity_guard_ruling_2026-11-21.md` (`336c0da5…`) and `lifecycle_and_identity_ruling_2026-11-22.md` (`e0a0161f…`).

## 2. What it adds

1. **A1, §3.1:** volatility's exact method, as implemented since `663cc1eac` (2026-05-19), before any data, per H-RES-101. **Dated correction to `v1_json_values_ruling_2026-12-16.md` §2:** B120 was a match, not an addition. §3.1 already stated "daily-std × √252". This edit only makes it exact.
2. **A2, §3.9:** tick position is defined as the slot identifier.
3. **A3, §3.10:** the expected truncation of both Claude 5.5 arms in 2027's last quarter, and RQ6's second run between 2027-09-04 and 2027-09-21, from `lifecycle_and_identity_ruling_2026-11-22.md` §1 and §4.

## 3. Edits, verbatim

### A1 — `docs/PRE_REGISTRATION.md`

Anchor (once only):

````text
Volatility is annualized as daily-std × √252.
````

Replaced by:

````text
Volatility is annualized as daily-std × √252: the sample standard deviation (ddof = 1) of simple daily returns of SPY closes, over rolling windows of 20 trading days (bull-trending and range-bound rules) and 5 trading days (vol-spike rule); a rule has no value, and cannot fire, until its window is full.
````

### A2 — `docs/PRE_REGISTRATION.md`

Anchor (once only):

````text
**Per-RQ handling of the tick-position selection bias.** Within-session tick-position is a registered cohort-wide analysis covariate / stratification dimension; each RQ conditions on it appropriately:
````

Replaced by:

````text
**Per-RQ handling of the tick-position selection bias.** Within-session tick-position is a registered cohort-wide analysis covariate / stratification dimension; each RQ conditions on it appropriately. A cycle's tick position is its slot identifier (09:30, 10:00, … ET, by the registered slot-identity guard, `docs/ops/research_rulings/slot_identity_guard_ruling_2026-11-21.md`), not the time its run started or its model was called:
````

### A3 — `docs/PRE_REGISTRATION.md`

Anchor (once only):

````text
so a Claude arm that falls back is expected to truncate early.
````

Replaced by:

````text
so a Claude arm that falls back is expected to truncate early. **Expected truncation.** Recent Anthropic retirements came 12 to 14 months after release; the two confirmatory Claude models were released on 2026-09-22 and 2026-09-28, so their retirement is expected between late September and late November 2027, inside the window, and the two Claude arms are expected to run between about 180 and 225 of its 252 sessions. This is the expected case, not a contingency; RQ1's cohort-reduction estimator (Tier 2, RQ1) carries it. **RQ6's second run** for every arm is completed between 2027-09-04 and 2027-09-21, before the earlier floor.
````

