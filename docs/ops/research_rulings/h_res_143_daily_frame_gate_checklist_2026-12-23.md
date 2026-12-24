# H-RES-143 — The Daily-Frame Gate: Go/No-Go Checklist

- **Status:** Research's checklist of 2026-12-23 on H-RES-143, for the live conditions of `docs/registrations/market_data_window_ruling.md` §6. It sets no new condition. Two readings are stated where the text leaves a question (items 1 and 3). Zero markers.
- **Scope:** every slot from 2026-11-23 to the close of 2026-12-31. The gate is met only if all four conditions hold. If it is not met, §6 applies: Phase B begins on the session-only frame, and the amendment log records it before the first tick.
- **"Now"** is Research's own count from main at `9dfeb86a3`, through the 14:00 ET slot of 2026-12-23. The full record decides.

| # | Condition | Evidence for the Go record | Now |
|--:|---|---|---|
| 1 | **Window check.** Every daily-frame row has, for every ticker, 30 completed sessions ending at the previous NYSE session, plus the current bar | (a) Every file in `data/market/daily/` re-validated against the NYSE calendar: exact sessions, 80 symbols, valid bars. (b) Every daily-frame session has its file. (c) One `data_inputs_hash` and one `prompt_frame` per tick across all arms | (a) 21 of 21 files pass. (b) None missing. (c) 273 ticks, none mixed |
| 2 | **Fallback ticks:** none, or each explained by a cause outside the pipeline; and fewer than two sessions with any | A list of every fallback slot with its recorded reason. The vendor's response of 2026-12-23, saved. For each filled session: the acceptance test, the cache file's hash and the ledger entry | One session, 2026-12-23. **Any second session fails the gate** |
| 3 | **Standing gates** hold for every venue book: completeness of at least 0.80, and parse. Time from fetch to last decision is reported before and after the boundary | Per book: decisions over scheduled slots, and parse failures. Fetch-to-last-decision times for the sessions before 2026-11-23 and from it | Not computed by Research |
| 4 | **At least three full regular sessions** on the daily frame | The list of sessions with all 13 slots on the daily frame | Met: 18 |

## Readings

1. **Condition 1 is read over daily-frame rows.** Its text says "every decision row from the boundary", which taken literally would fail on any fallback row and leave condition 2 nothing to allow. Condition 2 is the specific rule for fallback ticks, so it governs them. This reading is stated after the first fallback session, and the Go record says so.
2. **Condition 3 and `cb_argon`.** From the 14:00 ET slot of 2026-12-15 its failures are the provider's retirement of the identifier, not the frame. Its figures are reported in two parts, split at that slot, and the later part is not counted against the frame. Its own gate outcome is unchanged: it failed identity.
3. **The rows lack fields §6 asked for.** Its pre-landing item 4 requires each row to carry the bar interval, the bar count, and the first and last bar dates. The rows carry only `prompt_frame` and the two hashes. The committed cache files prove the same facts, so condition 1 can be read. The gap is disclosed, and the four fields are added in the standing build of 2026-12-27 with the filled-session field.

## Who does what

- **Operations** supplies the evidence for items 2 and 3 after the close of 2026-12-31.
- **Research** recomputes items 1 and 4, and the fallback count in item 2, independently from main.
- **The hub** records the outcome in the Go record, with a ledger entry.
