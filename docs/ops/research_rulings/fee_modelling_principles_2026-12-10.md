# Venue Fees and Cent Rounding in the Internal Books — Principles, Fixed Before the Design

- **Status:** Research's ruling of 2026-12-10 on H-RES-54. It is issued before Operations' design, which must meet it. It is folded into the execution-environment registration, the cost tracker's specification and the Go/No-Go list. Zero markers.
- **Basis:** Operations' diagnosis as relayed in H-RES-54: a drift of −$0.064 at the close of 12-10, made of +$0.010 baseline, −$0.060 fees and −$0.014 rounding, with all 35 orders matched in quantity and price. Also `h_res_53_rulings_2026-12-10.md` §3.

## 1. The books record what the venue posted, not an estimate of it

1. **Fees enter the books from the venue's own fee activities,** read-only from the activity record, at the amounts posted. A rate table in the code is used only to value a book provisionally between the order and the overnight posting. The posted amount replaces it when it arrives, and the replacement is logged.
2. **So the model never sets rates.** If live REG, TAF or CAT rates change, or the live venue passes fees through differently from paper, the books follow the postings without a code change. A design built on fixed rates does not meet this ruling.

## 2. Allocation, fixed now

1. **A fee the venue posts against an identifiable order** goes to the book that placed the order, in full.
2. **A fee posted as an account-level aggregate** is allocated across the books whose orders created it, in proportion to each book's share of that fee's own base on that day. The bases are:
   - sale notional for REG;
   - shares sold for TAF;
   - executed shares for CAT.

   Any cent left over after rounding goes to the book with the largest share. Ties go by the same order as the barrier's rotation.
3. **Fees the barrier probe causes go to the probe's administrative cash, never to a book.** The same holds for any other non-book activity.
4. **No fee is allocated by equal shares or by capital.** The base must be the one the fee is computed on.

## 3. Cent rounding

Each book's cash is rounded per order, exactly as the venue settles it: half-up to the cent. That is a model of the venue's rule, not a correction afterwards. A test reproduces the −$0.014 of 12-07 to 12-10 book by book from the order record.

## 4. The baseline cent

The +$0.010 is a registration error in the unallocated cash: 89,999.99 registered against 90,000.00 held. It is corrected by a ledger entry that restates the registered figure. It is not carried as a standing offset in the reconciliation, and it is not absorbed into the tolerance.

## 5. What is reported

1. **Gross and net P&L,** both for every live book. Net is after fees. The cost tracker carries fees as a separate line beside API costs.
2. **Which return the paper's estimands use is not decided here.** The deposit text states whether returns are gross or net of venue fees. If the text is silent, Research rules on it at the freeze, before Phase B data exist. It is not decided after them.
3. **The paper books do not get the venue's fees.** That is DeepSeek and the December fallbacks. Fees are a fact of the venue, and those books are not on it. The difference is disclosed wherever a paper book and a venue book appear in one report.

## 6. Before it lands

1. **A replay of 12-07 onward from the activity record:** with the design applied, each book's reconstructed cash equals the venue's allocation to within one cent per book. The account total matches exactly, after §4's restatement.
2. **The design lands outside market hours, staged-and-halt.** It changes the books' cash, not orders. It is book-keeping, not executor-class. It is recorded as a regime event in December's record, from its first governed session.
3. **The tolerance stays at $1.00.** After the change, any drift that persists for three sessions in a row goes to the hub, even inside the tolerance.
