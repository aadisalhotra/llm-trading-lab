# `gemini` snapshot (`gemini-3.1-pro-preview`): December record, 2026-12-01 through 2026-12-22 (rev. 2)

For Research (H-OPS-209 item 2; restated on one window under H-OPS-211 item 4). Read-only, on main `8aecd777c`. Replaces rev. 1 (sha256 `3a8b55a3…`): the counts are unchanged, and the main window is now 12-01 throughout. Scripts: `gemini_gates_1222.py` (completeness, identity), `gemini_gates_1215.py` (book replay). Six sessions remain to the 12-31 close.

## 1. Completeness, against 0.80

A good row: the call succeeded, and was not truncated, cut at the deadline or abstained. Denominator: 13 scheduled slots a session.

| Window | Sessions | Scheduled | Good | Own failures | Missed by every book | Completeness |
|---|---|---|---|---|---|---|
| **From 12-01** | 16 | 208 | 204 | **0** | 4 | **0.9808** |
| Supplementary: from 12-07 | 12 | 156 | 155 | 0 | 1 | 0.9936 |

- **The four misses hit every book:** 12-03 at 09:30, 10:00 and 10:30 ET, and 12-18 at 15:30 ET. No book has a record for them. They stay in the denominator and are not booked to the arm (H-RES-111).
- 12-03 ran 10 of 13 slots, below the 11 that make a validated session (H-RES-24 section 3.2). It is counted here in full, which lowers the figure.
- **Own failures: none,** in any class, since 12-01 and so since 12-15. Every row finished `STOP` on both legs, on the first attempt, with no JSON repair.

## 2. Identity

All 204 rows: configured `gemini-3.1-pro-preview`, returned `gemini-3.1-pro-preview`, on both the screening and the decision leg. No mismatch and no missing name.

## 3. Book integrity

Every fill replayed from each book's inception and compared with every logged row. The window spans two epochs: 49 of its rows are in the venue epoch and 155 in the paper epoch.

| Epoch | Rows | Fills | Largest cash difference | Largest share difference |
|---|---|---|---|---|
| Venue, 11-06 to 12-04 | 249 | 169 | 0 | 0 |
| Paper, from 12-07 | 155 | 59 | 0 | 0 |

State file against the replay: cash 0, shares 0. The book is not halted. Lowest cash $0.0066, never negative.

## 4. Budget stops

None in 204 rows. Largest output including thinking: 6,875 of 16,384 on the decision leg (12-10), 4,923 on screening (12-14).

## 5. What this is not

A record to date, not the gate outcome. That is computed after the 12-31 close for the Go/No-Go.
