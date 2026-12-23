# H-RES-135 — Fee Allocation: the CAT Basis and the Leftover Cent

- **Status:** Research's dated note of 2026-12-22 on H-RES-135. It resolves two conflicts between registered texts before the nightly reconciliation of 2027-01-04. It is recorded as a §5 row (§5 below), which goes in Part A of the pre-tick OSF update. Zero markers.
- **The texts, as deposited at C `0533e72ad`:**
  - `docs/registrations/dividend_build_rulings.md` rev. 2 of 2026-11-18, incorporated by PRE §3.11 (`9228bc29…`), ruling 2 (fee classes) and ruling 3 (rounding residue);
  - `docs/registrations/account_level_fee_allocation.md` (§3.11, `57c03b38…`), as that ruling amended it;
  - `docs/ops/research_rulings/fee_modelling_principles_2026-12-10.md`, incorporated by §3.12, §2.2 and §3.

## 1. What governs

PRE §3.11 says each incorporated registration "governs in place". §3.12 says a later ruling supersedes an earlier one only "to the extent it says so". The fee principles say nothing about superseding the dividend rulings. **On both points the registration governs, and has since the deposit.** Fee principles §2.2 is wrong on both, and that sentence is Research's:

1. It gave "executed shares for CAT", the reading the dividend rulings had corrected on 2026-11-18 ("The first issue said executed shares; corrected 2026-11-18").
2. It gave the leftover cent to "the book with the largest share", where ruling 3 sends sub-cent residue to the reserve line.

## 2. CAT: the count of executed fills

A CAT charge posted as an account-level aggregate is allocated by **each book's count of executed fills that day**, both sides if the venue charges both. This is the registration's text and reasoning: at this account's fractional quantities, the per-share amount is far below the cent at which the venue bills, so share volume does not determine what is billed.

- **The registered deciding test still applies.** A charge billed on a day with zero executions across all books is class 3 and goes to the reserve.
- **A fee posted against an identifiable order** goes to that book in full (principles §2.1). That is not in conflict.

## 3. The leftover cent: to the reserve line

1. **Each book's allocation is rounded half-up to the cent.** Ruling 3 says allocations "round to the cent" without naming a method. Half-up is the venue rule the principles' §3 already registers for book cash, and the nightly reconciliation needs one method fixed in advance.
2. **The sub-cent residue, of either sign, is booked to the reserve line.** The books plus the reserve then equal the posted charge exactly. Cumulative residue is the disclosed descriptor of ruling 3.
3. **No residue goes to a book.** The principles' leftover-cent rule, and its tie-break by the barrier's rotation, are withdrawn.

The rule is also right on its merits. A book's P&L should not move with other books' activity, even by a cent, and settlement rounding is the reserve's registered purpose ("for fees and settlement rounding").

## 4. TAF: the same test, fixed now

TAF is in no registered conflict. The principles give "shares sold". It bills per share sold, though, and at fractional quantities a per-trade amount falls below the cent: the condition that made shares the wrong base for CAT. So, fixed before any Phase B posting:

- TAF posted as an aggregate is allocated by **shares sold**, unless the venue's postings show it billed per execution at its cent minimum.
- In that case it is allocated by **each book's count of sell fills** that day.

Operations reports which case the first live postings show, and the ledger records the basis. Rounding and residue follow §3.

REG is unchanged: each book's sell proceeds that day (registered).

## 5. The record

The texts in conflict are deposited and cannot change. For CAT and the residue, the registration already governed. The row therefore records which text governs, and changes no governing rule. For TAF it fixes a rule before any Phase B posting. Either way it is registered content, settled after the filing, so it goes in §5 and in Part A of the pre-tick update.

**The row is appended after whichever row is then last.** If (V) enforces, that is the 2026-12-22 record-class row; if not, the 2026-12-20 row. `amendment_2026-12-22_fees_edits.py` accepts exactly those two pinned base pairs and no other.

> | 2026-12-22 | Fee allocation, conflict resolved: where `fee_modelling_principles_2026-12-10.md` §2.2 (§3.12) differs from `docs/registrations/dividend_build_rulings.md` (§3.11), the registration governs, and §2.2 is read as follows. CAT posted as an account-level aggregate is allocated by each book's count of executed fills that day (both sides if the venue charges both), not by executed shares, subject to the registration's deciding test for class 3. TAF posted as an aggregate is allocated by shares sold, unless the venue's postings show it billed per execution at its cent minimum, in which case by each book's count of sell fills that day. Each book's allocation is rounded half-up to the cent, and the sub-cent residue, of either sign, goes to the reserve line, so that the books plus the reserve equal the posted charge exactly; no residue goes to a book, and §2.2's leftover-cent rule is withdrawn. | Pre-tick, before any Phase B data exist. §2.2 restated executed shares, which the dividend rulings had corrected to executed fills on 2026-11-18, and gave the leftover cent to a book, where the dividend rulings send residue to the reserve line, whose registered purpose includes settlement rounding. §3.11 makes the registration govern in place and §2.2 does not claim to supersede it, so the CAT basis and the residue rule state what already governed; the TAF condition applies the same reasoning and is fixed before any Phase B posting. Administrative only: no estimand, test, threshold or family membership changes. |
