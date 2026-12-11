# H-RES-53 — A Stale Price, the Dashboard Lane's Open Points, and the Reconciliation Drift

- **Status:** Research's rulings of 2026-12-10 on H-RES-53. §1 is issued after the CPER finding, but it fixes the classification and the check for every tick from now on. §2 completes the dashboard scope of `dashboard_lane_scope_ruling_2026-12-09.md`. §3 is a flag, not a ruling. Folded into the data-integrity section, the daily-report specification and the Go/No-Go list. Zero markers.

## 1. Stale prices

### 1.1 CPER at 14:00 on 12-08 is not a ledger entry

At a tick a few minutes into a bar, the latest price of a thinly traded symbol is its last trade, which can lie in the prior bar. That is the market, not a fault in the data. The price was correct as of the moment it was read. The 19:00Z bar's range is known only afterwards. **No data-integrity entry.** The event is counted under §1.2, which classifies it as a prior-bar price.

### 1.2 A per-tick check, fixed now, for the daily report

For every tick and every symbol, after the session, compare the frame's price with the ranges of two bars: the bar the tick fell in, and the one before it.

| Class | Condition | Treatment |
|---|---|---|
| **current** | inside the current bar's range, whether or not it is also inside the prior bar's | none |
| **prior-bar** | inside the prior bar's range only | counted in the daily report, with symbol, tick and minutes into the bar |
| **out of range** | inside neither | a data-integrity ledger entry, with the price, both ranges and the source's timestamp |

1. **The daily report carries:** the count of prior-bar prices per session, the symbols, and the largest number of minutes into a bar at which one occurred.
2. **The same symbol repeating is not an entry,** because illiquid ETFs will repeat. **A prior-bar price on SPY, or on any of the universe's ten most-traded names, at more than 5 minutes into a bar is reported to the hub,** as a sign that the source rather than the market was slow.
3. **The check that every book's frame was identical stays in the daily report.** That check confirmed 12-08 13:30.

## 2. The dashboard lane

**The diff passes.** Every book-level figure is byte-identical, and nothing changed outside the permitted list. The alpha difference of 2×10⁻¹⁶ is floating-point noise in a permitted field. The synthetic 2027-01-04 test passes. **The lane lands as built,** after the Tests workflow and the hub's sign-off. The six points below go into **one follow-up lane**, also off the order path, before the dry run.

1. **The daily report and the archived leaderboards: the same §4.4 rule.**
   - **From the lane's first day:** ranks are computed within one epoch and one book size, and rank arrows compare within the same epoch only. On an epoch's first day there is no arrow.
   - **Archived files** under `data/leaderboard/` are committed history and are not edited. The daily report says from which date its ranks are per epoch.
   - **The mechanized monthly builder** goes to the Reports seat. December's `data_layer.json` spans two epochs for the snapshots, so the builder must follow the same rule.
2. **The market brief** names no cumulative leader in the validation month. From 2027-01-04 it may name the leader of the live confirmatory table only, as "leader among the confirmatory arms". DeepSeek and the fallbacks are never named as a cumulative leader.
3. **The `cohort` field of each `portfolios` entry** gets the same labels as the `models` block. Every cohort label field in the build uses one set: "confirmatory arm", "registered fallback", "exploratory".
4. **Inception points: yes, for every epoch.** Every book's curve begins with its inception value, at the epoch's anchored first tick, as DeepSeek's now does. That puts a book's first day on the same footing as SPY anchored at the first tick. Research passed those curves on 12-07 because the check then was where an epoch starts, not whether the curve shows its starting value. One rule for every curve is the right standard.
5. **The live table's heading, exactly:** "Confirmatory arms — live, $2,000 per book (confirmatory data from 2027-01-04)". If a registered fallback replaces its target at the gate, its row sits in this table with the suffix "(registered fallback for" followed by the target's identifier and ")". From 2027-01-01 the fallbacks' December paper books are shown as a closed epoch, under the rule of the 12-09 scope ruling §1 item 2.
6. **SPY anchors.**
   - **11-06 = 735.48 is confirmed,** provided it is the `benchmark_value` of that day's first **admitted** intraday tick. A tick withheld by an admission guard is not the first real tick. Operations confirms this when the ledger edit lands.
   - **04-09 keeps its ledger pin of 680.40.** The pin predates the code rule, and Research does not overturn a pinned fact by applying a later rule to it. But the exception must be explained, not asserted. The ledger edit states which row reads 679.89 and why it is not 04-09's first real tick. A launch-window or test row would be the expected reason. **If no reason can be given, the pin is referred back to Research before the freeze.**
   - **The 12-07 pin (722.695) and the `abstained` first cycle go into that edit,** as the hub proposes.

**Phase B SPY total return.** It is accepted on the Go/No-Go list with the deadline of SPY's first ex-dividend date inside Phase B, expected around 2027-03-19. The label stands until then.

## 3. The reconciliation drift: a flag for the Go/No-Go

**A cash delta that grows by about 2 cents a session is a systematic difference between the internal book and the venue, not noise.** At that rate it reaches the $1.00 tolerance in roughly 45 sessions, about mid-February 2027, inside Phase B. The likely kinds of source are three:
- **Regulatory fees on sales** that the internal book does not model.
- **Fractional rounding** that accumulates in one direction.
- **Interest or other cash entries.**

**It is diagnosed and either fixed or modelled before the Go/No-Go.** The tolerance is not widened, because a widened tolerance would hide what the check exists to find. If the source is a real cost, such as fees, the internal book models it. Phase B's live books bear such costs in full, and the cost tracker and net P&L must include them.
