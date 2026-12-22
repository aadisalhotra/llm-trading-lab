# Nightly fee reconciliation, by hand: template

- **Authority:** `docs/ops/research_rulings/h_res_126_go_live_rulings_2026-12-20.md` §1, condition 2. One report each trading night from 2027-01-04 until the fee model lands (2027-02-01 at the latest).
- **The report is a record only.** It is never written into the books.
- **Copy to** `docs/ops/nightly_reconciliation/<session>.md`.
- **Inputs**, after the night's run of `nightly_venue.yml`:
  - `data/venue_nightly/<mode>/captures_<YYYY-MM>.jsonl`: the last row for the session.
  - `data/venue_nightly/<mode>/activities_<YYYY-MM>.jsonl`: the raw rows behind it.
  - `data/reconciliation/<YYYY-MM>.jsonl`: the session's last row (end of day).

---

# Nightly reconciliation: session ____-__-__

Capture row read at (`captured_at`): ________ UTC. Mode: ________. Set difference (B5) for the session: clean / not clean.

## 1. Posted fees, by type

| Type | Posted (USD) | Activity id(s) |
|---|---|---|
| FEE/REG | | |
| FEE/CAT | | |
| FEE/TAF | | |
| Other (name it) | | |
| **Total for the session** | | |

If `fee_posting_absent` is true, no fee has posted for a day that traded. Read the backup run's row before finishing this report.

Other cash postings for the session (dividends, interest, journals): ________

## 2. Allocation under the registered rule

An order-attached fee goes whole to the book that placed the order. Fees the barrier probe caused go to the probe's administrative cash.

| Book | Sell proceeds | REG | Executed fills | CAT | Shares sold | TAF | Total |
|---|---|---|---|---|---|---|---|
| cb_sonnet | | | | | | | |
| cb_opus | | | | | | | |
| cb_astra | | | | | | | |
| cb_grok | | | | | | | |
| cb_argon | | | | | | | |
| probe (administrative) | | | | | | | |
| Left-over cent | n/a | | n/a | | n/a | | |
| **Total (must equal §1)** | | | | | | | |

CAT basis used: ________. Left-over cent to: ________. (Rule: ________)

## 3. Level-2 drift

Drift = the account's cash after the postings (`account_cash`) − `expected_cash` (end-of-day reconciliation row).

| Term | This session | Cumulative since the baseline |
|---|---|---|
| Drift | | |
| Fees (§1) | | |
| Cent rounding (half-up per fill, against the books' unrounded cash) | | |
| Baseline (restated at the 2027-01-04 open; expected 0.00) | | |
| Other postings not in the books (§1) | | |
| **Residual = drift − the terms above** | | |

## 4. Actions

- [ ] Residual above $0.01 in size: reported to the hub tonight. Message: ________
- [ ] Cumulative drift at or beyond $0.50: the hub decides tonight whether the fee model lands early. The tolerance stays at $1.00.
- [ ] A fee type that fits no class: escalated before anything is booked.

Prepared by ________ at ________ ET.
