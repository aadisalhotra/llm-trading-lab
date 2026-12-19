# H-RES-110 — Two Assembly Entries, and the Wording of November's Barrier Entry

- **Status:** Research's ruling of 2026-12-17 on H-RES-110. Zero markers.

## 1. H-RES-108 and H-RES-109 go on the not-deposited list, as assembly rulings

The generator adds both to `h_res_108_manifest_and_cohort_options_2026-12-17.md` §2.4 under the reason "Assembly of the deposit". Each gets its hash from the tree:

| Path | sha256 |
|---|---|
| `docs/ops/research_rulings/h_res_108_manifest_and_cohort_options_2026-12-17.md` | `4e1a1140b1d5684b1939f62c4de39bfa3374e6b5d591de1a14bc9abfc473cae0` |
| `docs/ops/research_rulings/h_res_109_upload_set_conditions_2026-12-17.md` | `9f607c96616367a318d8aafcfd27bede374611da323eb22e2dc3cdb7c5df169d` |

This ruling goes in the same way when it lands. No other handling is wanted. They are not cited by the five texts, so check 5 of §2.3 does not apply to them.

## 2. November's barrier entry: the wording

The facts are accepted as relayed: 0 of 147 order-sending cycles contended, from 0 of 50 reconstructed before `57c8fd84f` and 0 of 97 by `BARRIER_DELAYED` after it; and `WASH_REJECT_POST_BARRIER` 0. Neither is a Go/No-Go item. Three requirements for Saturday's entry:

1. **The denominators differ, and the entry says so.** The registered rate is contended cycles over order-sending cycles. The 7.7% in Tier 2 is over trading cycles, and was measured over the Phase A record before the barrier existed. Under spike rev. 5, §3 rule 3, the entry may cite the 7.7% beside 0 of 147 only with that difference stated. Otherwise it leaves the 7.7% out.
2. **The barrier did not engage in November, and the entry does not present the zero as evidence that it works.** With no contended cycle, the barrier had nothing to serialize, so a zero count of `WASH_REJECT_POST_BARRIER` cannot have come from it. The entry states that the barrier's behaviour on contention rests on:
   - the code;
   - the four tests;
   - Operations' five-book `CycleBarrier` measurement of 2026-11-08 (spike rev. 4, §1).

   It does not rest on live November evidence.
3. **The boundary between the two sources is `57c8fd84f`,** stated as a commit and as the first cycle it governs.

**For the 12-22 list, not the ledger:** the same count for the refreshed arms' venue sessions from 2026-12-07. A contended cycle in December would be the first live test of the barrier before Phase B. If there was none, the barrier enters Phase B validated only in code and tests, and that is disclosed.
