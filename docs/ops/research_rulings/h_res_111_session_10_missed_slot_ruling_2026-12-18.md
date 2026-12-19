# H-RES-111 — Session 10's Missed 15:30 Slot

- **Status:** Research's ruling of 2026-12-18 on H-RES-111. It applies `h_res_24_rulings_2026-11-30.md` §3.2–3.6 and `slot_identity_guard_ruling_2026-11-21.md` §3.2. No new rule is made, and no deposit text changes. The application depends on no arm's result. Zero markers.
- **Facts as relayed.** On Fri 2026-12-18 (session 10), a GitHub network failure at checkout after the 15:00 ET tick broke the self-chain. The backup cron missed its 10-minute window. The 15:30 ET slot ran for none of the 11 arms. 12 of 13 scheduled slots ran.

## 1. Session 10 counts toward the 15 validated sessions

H-RES-24 §3.2 defines a validated session as one in which at least 80% of the scheduled slots ran: 11 of 13 on a full session. A slot missed for a cause common to the whole cohort counts as not run. Session 10 ran 12 of 13, so it is a validated session for every arm that was on the venue path at its frozen configuration.

The cause is a pipeline outage, not a fault of any arm. Under §3.2(1) it moves no arm to its fallback. As under §3.5, repairing the chain changes no arm's configuration, so it does not restart the count of 15.

## 2. How it enters the denominator

1. **The session enters with all 13 scheduled slots.** Scheduled slots are fixed from the NYSE calendar of record (§3.1), not from the ticks that ran.
2. **The 15:30 slot is a missed decision for every arm** in the completeness gate (H-RES-24 §3.3; slot guard §3.2). The denominator is 13 and the numerator excludes that slot, for all 11 arms alike. It is not dropped from the denominator, and it is not booked to any arm's own failure classes.
3. **Cause tag.** It is tagged with the cause recorded in `missed_slots.jsonl`, which is a broken self-chain plus a backup outside its window. It is not tagged `calendar_unavailable`, which belongs to the calendar case only.
4. **The configuration verification record** shows, for each arm, scheduled slots and records separately, with this slot listed by its slot identifier and cause. For an arm with no failures of its own through session 10, the record reads 129 records over 130 scheduled slots in 10 sessions. It must not read "130 of 130", nor "129 of 129".
5. **Unprotected time.** Position stops were not swept at the 15:30 slot. The interval from the 15:00 tick to the end-of-day pass is reported for each book, as for a withheld tick (§3.4). If the end-of-day pass also failed to run, that is a separate occurrence and goes to the hub today.

## 3. Reporting

- December's integrity section lists the occurrence: slot, cause, arms affected, and the backup's miss.
- The sweep's line "no tick has been missed since 12-07" (B9) is superseded from session 10.
- Sessions that later fail the 80% rule stay in the record as pilot data, with their counts (§3.6).

## 4. Two consequences, for the 12-22 list

1. **Margin on the 15.** From 12-07, December has 18 sessions, including the early close of 12-24, where 6 of 7 slots are needed. Session 10 leaves 8 to run. A refreshed arm deciding from 12-07 reaches 15 only if at most 3 of the remaining 8 fail the 80% rule. That margin is the measure to watch, not today's single slot.
2. **The backup is a go-live item.** From 2027-01-04 every scheduled slot is in the confirmatory denominator, with no exclusion by session (§3.4). Each missed slot is then a permanent missed decision for all five books, and an unprotected interval on real money.
   - The backup cron failed on the one occasion it was needed.
   - GitHub's scheduled triggers are not punctual to a 10-minute window, so a backup that depends on one cannot be relied on as built.

   Whether Phase B needs a backup path that does not depend on GitHub's cron timing, or a wider window inside the tick deadline, is for 12-22. Research takes no view on the mechanism. The requirement is that a single network failure at checkout does not cost a slot.
