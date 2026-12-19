# H-RES-113 — Correction to H-RES-112

- **Status:** a dated correction of 2026-12-18 to `h_res_112_eod_occurrence_and_h_res_111_correction_2026-12-18.md` (`189d2257…`), on the facts relayed in H-RES-113. That file is not edited. No deposit text changes. Zero markers.

## 1. The 15:30 slot has a data row, so H-RES-112 §5's premise was wrong

H-RES-112 §5 said a slot that never starts has no data record, and can be found only by a hand comparison against the calendar. That was wrong.

The slot has a row:
- file: `data/cycle_completeness/2026-12.jsonl`;
- class: `MISSED_CYCLE`;
- `slot_utc`: `2026-12-18T20:30:00Z`;
- arms: all 11 expected, none with a record;
- writer: `eod_sweep`.

What it lacks is a cause field. §5's last paragraph is replaced by:

> For Phase B, the completeness row needs a cause field, and a writer that does not depend on the end-of-day pass running. On 12-18 the row exists only because the hub authorized a manual EOD dispatch; had the backup failed with no dispatch, the slot would have had no row. This joins the scheduler item, with the intraday and end-of-day backups.

## 2. H-RES-112 §2(1): the annotation cites the row

The annotation for the 15:30 slot states the miss as known from the `MISSED_CYCLE` row above, which has no cause field. The cause is given in the annotation itself.

The alternatives in §2(1) for the `MISSED_CYCLE` row (EOD pass or neither) fall away.

H-RES-112 §1's replacement sentence for H-RES-111 §2(3) stands as written: `missed_slots.jsonl` holds no row for this slot.

## 3. H-RES-112 §3: the peaks are settled, the marks are not

The late pass set no peak. Every book's end-of-day value on 12-18 was below its stored peak, and the halt only raises a peak. The recomputation branch of §3 therefore cannot arise for peaks.

The statement of marks remains, for two reasons:

1. **The 12-18 end-of-day equity row is the endpoint of that day's return in every daily series.** An equity mark later than the 16:00 close shifts the return for 12-18 and for 12-21.
2. **An end-of-day stop evaluated on such a mark would be wrong.**

If any mark is later than the close, the annotation says which rows it affects. The correction goes to the hub before Monday's open. No data row is edited.
