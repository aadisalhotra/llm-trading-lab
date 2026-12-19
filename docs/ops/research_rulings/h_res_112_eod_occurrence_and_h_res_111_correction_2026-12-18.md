# H-RES-112 — The Late EOD Pass, and a Correction to H-RES-111

- **Status:** Research's ruling of 2026-12-18 on H-RES-112. It contains a dated correction to `h_res_111_session_10_missed_slot_ruling_2026-12-18.md` (`3374fee3…`), which is not edited. No deposit text changes. Zero markers.

## 1. Correction to H-RES-111 §2(3)

H-RES-111 §2(3) said the 15:30 slot "is tagged with the cause recorded in `missed_slots.jsonl`". That premise was wrong. The file logs only late starts and holds no row for a slot that never started. The sentence is replaced by:

> Its cause is recorded in an annotation in the integrity ledger (Saturday's commit). `missed_slots.jsonl` records late starts only and holds no row for this slot. It is not tagged `calendar_unavailable`, which belongs to the calendar case only.

The rest of H-RES-111 stands, including the counts: 129 of 130, 10 sessions.

## 2. The record: ledger annotations, as proposed

Two annotations, with no data file edited. That is the right method. Each annotation carries:

1. **The 15:30 slot.**
   - its slot identifier and scheduled time;
   - all 11 arms;
   - the cause: the self-chain broke at checkout after the 15:00 tick, and the backup cron ran outside its window;
   - how the miss is known, as the absence of any row for that slot against the calendar of record;
   - which record, if any, carries it in the data.

   The `MISSED_CYCLE` row written by the manual EOD run must be named precisely: either it covers the 15:30 slot, or it covers the EOD pass itself. If it covers neither, the annotation says the slot has no row in any data file.
2. **The EOD pass.**
   - its scheduled time;
   - the backup cron that did not fire, and its record since 12-07 of firing hours late;
   - the hub's authorization of one manual dispatch;
   - run `50409894741`, its rows at 18:26:20 ET, commit `eb6e3ed`;
   - reconciliation clean;
   - the first evaluation under the halt fix: 11 books, no trigger, peaks stored.

**A manual dispatch is within the rules.** It reran the registered pipeline, and any order came from the system's own logic. No person placed one. The annotation says so.

## 3. One check before Saturday's commit: the marks the late pass used

The EOD pass ran at 18:26 ET, two and a half hours after the close. The drawdown halt now stores each book's running peak. A peak set from a mark other than the session's close persists into every later evaluation, Phase B's included. So does an end-of-day stop evaluated on such a mark.

The annotation states the price source and timestamp of the marks that run `50409894741` used for equity, peaks and end-of-day stops:

- **If they are the 16:00 ET closing marks,** as on a punctual pass, the record is complete as it stands.
- **If any mark is a later last trade,** the stored peaks for 12-18 are recomputed from closing marks. The recomputation is recorded as its own annotation, before Monday's open, and goes to the hub first. No data row is edited.

## 4. Unprotected time

Measured as proposed, from each book's 15:00 tick row to its EOD row at 18:26 ET. Each book's entry also gives the part inside market hours, from 15:00 to 16:00 ET. That hour is when the missed sweep could have acted. After the close, a stop could not have filled before the next open on any path.

## 5. For the 12-22 list

The missed-slot record does not cover a slot that never starts. The slot guard ruling's completeness rule (§3.2) counts such a slot as a missed decision. Today that count can come only from a hand comparison against the calendar.

For Phase B, a slot that never starts needs a data record of its own, not only a ledger annotation. Every scheduled slot is in the confirmatory denominator, so a missing slot can't be found only by its absence. This joins the scheduler items already on the list, the intraday backup and the EOD backup, as one item about the scheduler.
