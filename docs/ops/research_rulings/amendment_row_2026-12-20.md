# Amendment-Log Row of 2026-12-20 — Return Basis

- **Status:** Research's delivery of 2026-12-20 on H-RES-129: the exact row for `docs/PRE_REGISTRATION.md` §5, for the ruling in `h_res_126_go_live_rulings_2026-12-20.md` §5, and its mirror in `data/pre_registration/v1.json`. It is for commit with the post-filing documents. Zero markers.

## 1. Placement

Append the row as the 18th dated row, directly after the row dated 2026-12-17 ("Freeze splice, Part 2: …") and before the blank line and rule that close §5.

§5 is append-only. Nothing above the new row changes.

## 2. The row, verbatim, as one line

The row is the `ROW` constant in `amendment_2026-12-20_edits.py`, byte for byte. Its three cells:

- **Date:** `2026-12-20`
- **Change:** "Return basis: return-based estimands and reported performance (RQ4's returns, Sharpe and deflated Sharpe, the comparisons with SPY) use each venue book's returns net of venue fees, the posted fees allocated under `docs/registrations/account_level_fee_allocation.md` as amended 2026-11-14 and applied by replay from the nightly capture of the venue's fee activities; gross returns are reported beside every net figure; API costs never enter a return; SPY's total return carries no fees. RQ5's drawdown depth DD uses total value as recorded at each tick and is not restated by the replay. Paper books carry no venue fees, and the basis is stated wherever they share a figure with venue books."
- **Rationale:** "Post-deposit (registration 10.17605/OSF.IO/KX9N5, 2026-12-20), before any Phase B data exist. The deposited texts did not state the return basis, which `fee_modelling_principles_2026-12-10.md` §5.2 left to the deposit text or, if it was silent, to a Research ruling at the freeze; that ruling was not made at the freeze and is made here (`h_res_126_go_live_rulings_2026-12-20.md` §5). Venue fees are cents against a $2,000 book. No test, threshold or family membership changes."

## 3. `v1.json` must change with it

`v1.json`'s `amendments` mirrors §5 row for row (17 rows). A PRE with 18 rows and a `v1.json` with 17 would break that mirror. The same row is therefore appended there too, plain-texted exactly as the v1 regeneration script does: links and code marks stripped.

The regeneration script itself pins PRE `4b6f027f…` and cannot be rerun. That is by design.

## 4. Applying it

From the repository root, on main with PRE `4b6f027f…` and `v1.json` `fe9e52c3…`:

    python -I amendment_2026-12-20_edits.py           # checks and prints the post hashes
    python -I amendment_2026-12-20_edits.py --write   # writes both files

The script:
- stops on any other base, and on CR line endings;
- checks that §5 holds exactly the 17 deposited rows, ending with the 2026-12-17 row;
- adds one line to PRE and nothing else;
- appends one element to `amendments` and leaves every other byte of `v1.json` unchanged, deep-equal outside `amendments`;
- proves the 18-row mirror.

A second run stops, because the base has moved.

| File | Base sha256 | Post sha256 | Post bytes |
|---|---|---|--:|
| `docs/PRE_REGISTRATION.md` | `4b6f027f…` | `f84342827aac904439df922ef9ccfc4e0ae0b0b1a844d9e5c4b650b897a76d87` | 115,225 |
| `data/pre_registration/v1.json` | `fe9e52c3…` | `c5967573420ab6f4197316c6316022dc13949cfa2ea945c847c89b89182bceb5` | 54,247 |

## 5. What this does not touch

- **The deposit.** The filed files are those of C (`0533e72ad`) and the manifest (`f676306da`).
- **`scripts/build_deposit_manifest.py`.** It pins the deposited hashes and will refuse the amended tree. That is correct: it is the deposit's tool, not a standing check, and no test runs it on main.

Whether and how the row is attached to the OSF registration is the hub's proposal before the Go/No-Go.
