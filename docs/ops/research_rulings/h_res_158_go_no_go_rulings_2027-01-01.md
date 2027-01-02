# H-RES-158 (2027-01-01) — Go/No-Go Rulings: Lineup, Daily Frame, Venue Check, Decision-Day Rows, Barrier Correction

- **Status:** Research's rulings of 2027-01-01 on the H-RES-158 dated 2027-01-01. They follow the numbers, and apply rules fixed before them. The number H-RES-158 was also used on 2026-12-29; that answer was `h_res_158_osf_update_draft_2026-12-29.md` (`59691c0b…`), which this file and `osf_update_text_2027-01-02.txt` replace. Zero markers.
- **Evidence:** `gate_evidence_2026-12-31_rev2.md` (`d6aabc47…`), and Research's own recount from `main` at `1c19924b4`. The two agree on every figure both contain.

## 1. The lineup: confirmed

**`cb_sonnet`, `cb_opus`, `cb_astra`, `cb_grok`, `gemini`.** It is the only lineup the gates give.

| Book | Slots decided | Validated sessions | Fills replayed | Replay differences | Other model named |
|---|---|--:|--:|--:|--:|
| `cb_sonnet` | 227 of 228 | 18 | 9 | 0 | 0 |
| `cb_opus` | 227 of 228 | 18 | 33 | 0 | 0 |
| `cb_astra` | 227 of 228 | 18 | 7 | 0 | 0 |
| `cb_grok` | 227 of 228 | 18 | 25 | 0 | 0 |
| `claude`, `claude_opus`, `gpt` | 276 of 280 each | not applicable | 81, 55, 39 | 0 | 0 |
| `grok` | 275 of 280 | not applicable | 139 | 0 | 0 |
| `gemini` | 276 of 280 | not applicable | 114 | 0 | 0 |

- **Nothing in the evidence fails a gate.** `grok`'s failed call is a missed decision: 0.9821 against 0.80. It returned no response, so it is not an identity event.
- **Execution, targets:** 74 of 74 venue orders filled in full, and 245 of 245 reconciliation rows are clean.
- **Book integrity** is read under H-RES-154. All nine pass. The Go record carries the lines that ruling asks for on `gpt`, `claude` and `claude_opus`.
- **A target that passes cannot be replaced.** The four pilot snapshots that also pass are not used.

## 2. The daily-frame gate: met

| Condition | Result |
|---|---|
| 1. Window check | 26 of 26 daily files valid: exact sessions, 80 symbols, 30 bars. 335 ticks, none with mixed inputs |
| 2. Fallback ticks | One session, 2026-12-23, 13 ticks, explained by a cause outside the pipeline. The limit is fewer than two sessions |
| 3. Standing gates | Met for every venue book: 0.9730 in November and 0.9956 in December, no parse failure. `cb_argon` is read in two parts, as H-RES-143 set out. Fetch-to-decision times are reported: median 134.7 s before and 147.8 s after. These times are Operations' figures |
| 4. Three full sessions | 22 |

Phase B begins on the daily frame.

## 3. The venue check on 2026-12-31: H-RES-155 §3 is met

Seventy records: 13 slots and the end-of-day pass, one for each of the five venue books. All *proceed*, none enforcing, venue reached each time. **The switch-on stands.** Since 2026-11-20 there are 1,880 verdicts over 28 sessions, all *proceed*.

## 4. The two rows

They are applied by `amendment_2027-01-02_go_no_go_edits.py`, in one commit, in this order.

```
| 2027-01-02 | Final cohort: the registered rule of `docs/registrations/cohort_refresh_ruling.md` §3 is applied at the Go/No-Go to the December 2026 record. Claude Sonnet 5.5 (`claude-sonnet-5-5`), Claude Opus 5.5 (`claude-opus-5-5`), GPT-6 Astra (`gpt-6-astra`) and Grok 4.7 (`grok-4.7`) pass all four gates and enter on their targets: for each, 18 validated sessions and 227 of 228 scheduled slots decided from 2026-12-07 to 2026-12-31, a book that replays exactly, no response naming another model, and every venue order filled and reconciled. The Google arm enters on its registered fallback, `gemini-3.1-pro-preview`: its target, `gemini-4-argon`, failed the identity gate on 2026-12-15 (§3.10), and the snapshot passes its three gates, with 276 of 280 scheduled slots decided from 2026-12-01. The fallback is a preview build with no announced retirement date and carries the undated supersession risk stated in §3.10. The confirmatory phase has five books of $2,000, a registered base of $10,000, and 7 trials for the Deflated Sharpe Ratio. | Pre-tick, before any Phase B data exist. §3.10 requires the Google arm's outcome to be recorded here before the first confirmatory tick, and the row of 2026-12-17 says the same of the final cohort. The gate results decided the cohort; nobody chose it. This applies a registered rule and changes none. Gate results: `data/state/go_live.json`, and ledger `go_no_go_2027_01_02`. No estimand, test, threshold or family membership changes. |
```

```
| 2027-01-02 | Market-data window: the validation gate of `docs/registrations/market_data_window_ruling.md` §6 is met at the Go/No-Go, and the confirmatory phase begins on the daily frame. From 2026-11-23 to 2026-12-31, 322 of 335 ticks ran on the daily frame, in 26 of 27 sessions, 22 of them full regular sessions with all 13 slots on it. The other session, 2026-12-23, ran all 13 of its ticks on the intraday fallback, because the primary vendor lacked the 2026-12-22 bar for all 80 symbols. No session was filled from SIP bars. | Pre-tick, before any Phase B data exist. §3.9 requires this row to record which frame the confirmatory phase begins on. The gate allows fallback ticks in fewer than two sessions when each is explained by a cause outside the pipeline. Condition 1's words, every decision row from the boundary, are read as every daily-frame row, because condition 2 governs fallback ticks; that reading was fixed after the fallback session (`h_res_143_daily_frame_gate_checklist_2026-12-23.md`). The decision rows carry the window's interval, bar count and first and last dates only from 2026-12-28; for earlier sessions the committed daily files prove the same facts. Gate results: ledger `go_no_go_2027_01_02`. No estimand, test, threshold or family membership changes. |
```

**Expected output:**

| File | Before | After | Bytes after |
|---|---|---|--:|
| `docs/PRE_REGISTRATION.md` | `e532a74e9e56c406d277f0b8bd8545f2ff5885a0eb9fb3fa6cabe0ec4003b24b` | `399eedc30152a9356a36f4ed0478b8392ad1026489bae88783523890e17c86a5` | 122,372 |
| `data/pre_registration/v1.json` | `ac97c8c5553afb3b68cbd1202c8e5a34e938487127abc0e1e1854036c01d1083` | `c2001583ef84bba2ea6f0a9a33e3f28bb8b6b5ad33fcfba3d9624c940325658e` | 61,660 |

**Conditions for applying it:**

1. **Only after the Go is decided on 2027-01-02,** with the lineup of §1. The rows state the decision as made. On any other outcome or date the script is not used.
2. **The ledger entry has the id `go_no_go_2027_01_02`,** exactly, and holds the gate results for all nine books and for the daily frame. Both rows cite it.
3. **The entry and `data/state/go_live.json` reach `main` before the rows, or with them.** Otherwise the rows cite records that do not exist.
4. **Google's deprecations page is read again before the script runs.** The cohort row says `gemini-3.1-pro-preview` has no announced retirement date. A copy of the page captured about four days ago shows none. Research could not open today's live page. If a date has appeared, stop and send it to Research.

## 5. The barrier paragraph: corrected

**Operations is right: 4 cycles, not 11.** Research recounted it. From 2026-12-07 to 2026-12-18, 38 cycles sent orders, and in 4 of them more than one book traded the same ticker. Eleven is the number of tickers that more than one book traded at any time in those sessions. The error is Research's, made in `h_res_126_go_live_rulings_2026-12-20.md` §3 and carried into `h_res_131_barrier_wording_correction_2026-12-20.md`. The finding is unchanged: no cycle was contended.

**The final paragraph, with the count through 2026-12-31.** It replaces the quoted paragraph in both files:

> The cross-book barrier, which serializes opposite-side orders on one ticker within a cycle, never engaged on venue traffic (broker paper) before Phase B. In the venue-validation period no order-sending cycle contained opposite-side orders on the same ticker: 0 of 147 cycles in November 2026 and 0 of 52 from 7 to 31 December 2026 (in 5 of the 52, more than one book traded the same ticker, always on the same side). No `BARRIER_DELAYED` record and no post-barrier wash rejection occurred; with no contended cycle, those zeros carry no information about the barrier. Its behaviour under contention rests on code review, four unit tests and a five-book `CycleBarrier` measurement of 2026-11-08, not on evidence from venue traffic. Phase B reports the count of contended cycles each month, and the first contended cycle is recorded in the integrity ledger with its outcome.

**Where it goes:**

- **Reports** prints it verbatim wherever the barrier is disclosed. Any draft that holds the old paragraph is replaced.
- **The repository:** this file is committed to `docs/ops/research_rulings/`. H-RES-126 and H-RES-131 are not edited.
- **Nowhere else.** On `main` the wrong figure appears only in those two rulings. Both are later than the deposit, so no registered text, §5 row or OSF text contains it.

## 6. The OSF text

`osf_update_text_2027-01-02.txt` is ready to paste, with (V) enforcing. Two values wait for Saturday:

| Blank | What | Places |
|---|---|--:|
| `__ROWS_COMMIT__` | The commit that applies the script of §4 | 2 |
| `__MERGE_COMMIT__` | The merge that puts it on `main` | 3 |

If the rows land without a merge commit, both take the same hash. Every other hash in the text is final, because the script's output is fixed.

- It is added after the end of the filed Summary, and no filed word changes.
- It is submitted only after the merge is on `main` and both file hashes there match §4.
- It is approved before 09:00 ET on 2027-01-04, and the approved timestamp goes in the ledger.
- Any further §5 row before the first tick needs its own OSF update before that tick.

## 7. The status sheet

Research has no objection to moving item 1, the dashboard build, to after go-live with the 270.0 s trigger kept. The change touches `src/pipeline.py`, so it then falls under the rerun rule of H-RES-141.
