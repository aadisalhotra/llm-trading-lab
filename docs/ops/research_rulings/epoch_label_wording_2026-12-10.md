# Epoch Labels — Exact Wording for the Dashboard and the Monthly Layers

- **Status:** Research's ruling of 2026-12-10 on H-RES-55, at Reports' request. It replaces the single label of `dashboard_lane_scope_ruling_2026-12-09.md` §1 item 1 with one label per group and epoch. It completes `h_res_53_rulings_2026-12-10.md` §2 items 3 and 5. It binds the dashboard, the daily report, the market brief and the mechanized monthly builder alike. Zero markers.

## 1. The pattern

**Group — period, venue, capital, dates (status)**

Every part comes from a closed vocabulary:

| Part | Terms |
|---|---|
| **Group** | Confirmatory arms · Registered fallbacks · Pilot arms · Exploratory arm |
| **Venue** | live · broker paper · internal paper |
| **Status** | confirmatory data from 2027-01-04 · not confirmatory data · pilot data, exploratory · exploratory data |
| **Closed epochs** | "closed; " placed before the status |

**Definitions:**
- **broker paper** means the venue's paper account.
- **internal paper** means the lab's own simulator.
- **live** means real capital at the venue.

**Dates** are given for every closed epoch, and for an open epoch only where its start is not otherwise shown. The label says where the book traded and what its data can support. It never implies more than that.

## 2. The labels

| Books | Epoch | Label |
|---|---|---|
| refreshed arms | 2026-12-07 to 2026-12-31 (open) | Confirmatory arms — validation month, broker paper, $2,000 per book (not confirmatory data) |
| refreshed arms | the same, once closed | Confirmatory arms — validation month, broker paper, $2,000 per book, 2026-12-07 to 2026-12-31 (closed; not confirmatory data) |
| refreshed arms | from 2027-01-04 | Confirmatory arms — live, $2,000 per book (confirmatory data from 2027-01-04) |
| snapshots | 2026-12-07 to 2026-12-31 (open) | Registered fallbacks — validation month, internal paper, $2,000 per book (not confirmatory data) |
| snapshots | the same, once closed | Registered fallbacks — validation month, internal paper, $2,000 per book, 2026-12-07 to 2026-12-31 (closed; not confirmatory data) |
| snapshots | 2026-11-06 to 2026-12-04 | Pilot arms — venue validation, broker paper, $2,000 per book, 2026-11-06 to 2026-12-04 (closed; pilot data, exploratory) |
| snapshots | 2026-04-09 to 2026-11-05 | Pilot arms — pilot, internal paper, $100,000 per book, 2026-04-09 to 2026-11-05 (closed; pilot data, exploratory) |
| DeepSeek | from 2026-04-09 | Exploratory arm — internal paper, $100,000 book from 2026-04-09 (exploratory data) |

**Two points of wording.**
1. **The snapshots' November venue epoch is "venue validation", not "validation month".** In November the venue was being validated, and those books were pilot books. "Validation month" names December's validation of the refreshed cohort, which is a different thing.
2. **DeepSeek never carries "validation month".** It was never part of a validation, and its data are exploratory in every phase.

If a registered fallback replaces its target at the gate, its row in the live table takes the suffix of `h_res_53_rulings_2026-12-10.md` §2 item 5. It is not relabelled as a group.

## 3. For the monthly builder

1. **Each book's return is computed within its epoch, from its own inception value.** A re-inception is an epoch boundary, never a return. The +3.9% the builder now books across 12-04 to 12-07 is the defect this rule removes.
2. **An epoch's start is the anchored first admitted tick,** for books and SPY alike. Not the first close.
3. **Curves are indexed to each epoch's own inception value.** No common $100,000 base.
4. **Ranks are within one table only:** one epoch and one book size (§4.4).
5. **The same labels as §2,** verbatim.
6. **November's layer is built under the same rule.** In November the snapshots ran the paper epoch to 11-05 and then the venue epoch from 11-06.
