# H-RES-62 — The Conservation Audit: the No-Position Rule and the Launch-Window Carry

- **Status:** Research's rulings of 2026-12-12 on H-RES-62. They are issued before the August-to-October certifications are built and registered. They govern the audit's replay for every pilot month, and November's layer waits on them. Pilot data only. Zero markers.
- **Basis:** Operations' read-only diagnosis as relayed:
  - the 09-11 COVER residual of −0.0001 V, from the 4-decimal full-exit defect fixed by `e66710302` and `2cb205646`;
  - the no-position rule lowered from < 0.01 shares to 1e-9 by `5f89c03cc` on 11-09;
  - the book's state files and the archived 11-05 epoch, holding 47.6623 V long;
  - the replayed refusals for July to October;
  - the WMT pair of 09-04 and 09-08 against the ledgered `launch_day_clobber`.

## 1. The no-position rule: the rule in force at each fill. Yes, with three conditions

**An audit of conservation asks whether the book obeyed its own rules as they stood.** Replaying old fills through today's rule manufactures violations the book never committed. The Gemini and GPT refusals of July to October are that artifact.

1. **The boundary is a tick, not a calendar date.** The old rule governs every fill before the first production tick that ran `5f89c03cc`, and the new rule governs from that tick. The certification names the tick.
2. **Every residual dropped under the old rule is listed:** book, ticker, date, shares, value, and the fill that left it. Each certification gives the total per book. A residual is counted, not waved through.
3. **Both replays are reported.** The certification of record uses the rule in force. Alongside it, one line per month gives the count of refusals under today's rule, with the statement that every one traces to a listed residual. If any refusal does not trace to a listed residual, it is a finding, and the month is not certified until Research has seen it.

**The residuals are the 4-decimal defect's footprint.** The ledger entry for that defect cites the certifications' totals, so the defect's effect on the pilot books is stated in shares and dollars, not described.

## 2. The launch-window WMT carry: apply the ledgered correction as an adjustment, rather than seeding

**The hub is right that the audit must not certify a position the book never held.** But seeding the replay from the book's state at the end of the correction would also stop the audit from checking every fill before that point. The launch window would be assumed, not audited.

1. **The replay runs from 2026-04-09.** At the point the ledger dates `launch_day_clobber`'s correction, it applies that correction as an explicit adjustment event, in positions and in cash, exactly as the ledger states it. Everything before and after is replayed as recorded.
2. **The adjustment must be complete.** It covers every ticker and every book the clobber touched, not only Gemini's WMT. Operations derives it from the ledger entry, and the certification lists it in full.
3. **If the ledger does not state the correction precisely enough to apply it** (the shares, the cash, and the tick it takes effect), seeding from the committed state file at the correction is the fallback. In that case the certification states the window it does not audit, from 04-09 to the seed tick. Either way, the launch window lies before the clean pilot window, which starts on 04-23.
4. **After the adjustment,** Gemini's 09-04 WMT short and 09-08 cover must clear. If they do not, that is a finding.

## 3. Order and timing

This follows the probe (H-RES-60) and the builder rulings (`h_res_61_monthly_builder_rulings_2026-12-12.md`), as the hub sets. The certifications are built by the current builder under every ruling in force, including the withdrawal of the 04-09 anchor. November's layer is built after they are registered.
