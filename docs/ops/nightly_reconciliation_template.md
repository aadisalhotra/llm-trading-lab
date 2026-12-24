# Nightly fee reconciliation, by hand: template

- **Authority:** `docs/ops/research_rulings/h_res_126_go_live_rulings_2026-12-20.md` §1, condition 2. One report each trading night from 2027-01-04 until the fee model lands (2027-02-01 at the latest).
- **The report is a record only.** It is never written into the books.
- **Copy to** `docs/ops/nightly_reconciliation/<session>.md`.
- **Inputs**, after the night's run of `nightly_venue.yml`:
  - `data/venue_nightly/<mode>/captures_<YYYY-MM>.jsonl`: the session's last row whose `account_cash` is not null (null means the account had already traded again).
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

The rule (`h_res_135_fee_allocation_conflict_ruling_2026-12-22.md`):

- **A fee posted against an identifiable order** goes whole to the book that placed it.
- **REG:** by each book's sell proceeds (`sell_proceeds`).
- **CAT:** by each book's count of executed fills (`executed_fills`). Billed on a day with no execution in any book, it goes to the reserve.
- **TAF:** by shares sold (`shares_sold`). If the venue's postings show it billed per execution at its cent minimum, by each book's count of sell fills (`sell_fills`). Say which case applies; the first live postings are reported to the hub.
- **Rounding:** each book's allocation is rounded half-up to the cent. The residue, of either sign, goes to the reserve. No residue goes to a book.

| Book | Sell proceeds | REG | Executed fills | CAT | TAF base | TAF | Total |
|---|---|---|---|---|---|---|---|
| cb_sonnet | | | | | | | |
| cb_opus | | | | | | | |
| cb_astra | | | | | | | |
| cb_grok | | | | | | | |
| gemini (if in the Go record) | | | | | | | |
| **Books, total** | | | | | | | |
| Reserve (residue, + or −) | n/a | | n/a | | n/a | | |
| **Books + reserve (must equal §1 exactly)** | | | | | | | |

TAF base used: shares sold / sell fills. Evidence: ________

Cumulative residue in the reserve since 2027-01-04: ________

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
