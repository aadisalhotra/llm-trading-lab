# H-RES-61 — The Monthly Builder's Epoch Rules

- **Status:** Research's rulings of 2026-12-12 on H-RES-61. They answer the seven points on `review/monthly-builder-epochs-2026-12-12` (`6fb7cc370`) before any layer is built from it. November's conservation finding is pending Operations' diagnosis and is not ruled here. Zero markers.

## 1. The 04-09 anchor

**Already ruled.** `h_res_57_rulings_2026-12-11.md` §1 withdraws 680.40.
- Each book's anchor is the `benchmark_value` of the first scheduled production tick carrying that book's decision row, read by code. That is 679.89 for the books present at 12:53:26 ET, and its own first tick for any book that started later.
- The table's SPY row is anchored at the epoch's earliest admitted tick, with a note naming the books that started later.

The builder applies that ruling once it is ratified. Research has not received H-RES-58 to H-RES-60. If H-RES-59 asks something beyond the 12-11 ruling, it is resent.

## 2. December's rank basis: yes, and the general rule

Monthly tables rank by **the month's return within one epoch's group.** For an epoch that began inside the month, that return runs from its inception. Each row also shows the epoch-to-date return, and the table says which column it is ranked by. In December the two coincide for the 12-07 groups. From January they will not, and the rule stays the same.

## 3. Phase A statuses: yes, with one distinction

**Book-level statuses** carry only within the epoch in which they arose. A re-incepted book is a new book. That covers corrupt-book flags, a book's clean-window start and book splices.

**Facts about the model or the configuration are not book statuses.** They apply by date to whichever book the model was driving: the DeepSeek identity splice, fingerprint rotation, the Anthropic API-version boundary, retry regimes and the timeout history. A venue-epoch book from 2026-11-06 inherits no book status from its pilot book. It does carry every regime fact in force on its dates. The builder must not drop those at an epoch boundary.

## 4. August to October: refused. One builder, one rule

**A layer built from now on is built by the current builder under every ruling in force when it is built.** Two rules for unbuilt months would publish August to October on an anchor already withdrawn.

For a month with no epoch boundary, the epoch rule reduces to the old one in everything except the rulings made since. That is the same situation as July, and it is why July's differences are not edited away.

**Published layers are not rebuilt** (May to July). The first newly built layer carries a dated note listing which earlier figures the later rulings affect, with their sizes.

## 5. The audit's run count per epoch: yes

## 6. One SPY row per group and epoch table: yes

For the 04-09 epochs, the row follows §1. The books' alphas use their own anchors.

## 7. The curve caption, with one change for per-book anchors

> Each curve is indexed to 100 at its book's inception value in that epoch, at the book's first admitted tick. No curve crosses an epoch boundary.

## 8. November's conservation finding

It goes to Research with Operations' diagnosis before anything changes, as the hub proposes. Three questions the diagnosis should answer:

1. **Did the replay correctly carry a short in V across the v4 boundary of 2026-10-23?** Shorting was ablated there, so the question is what the boundary did to shorts already open.
2. **Are the 11-02 and 11-05 BUYs covers that the audit reads as opening longs,** or longs that the book recorded while a short was open?
3. **Which record is wrong: the book, the replay or the audit?**

The committed record is not changed until Research has ruled. If the book is wrong, the finding becomes a Phase-A integrity ledger entry.
