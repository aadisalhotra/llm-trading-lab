# H-RES-35 — The Recompute's Overhead Method, the Configuration Table, Temperature on Claude

- **Status:** Research's rulings of 2026-12-04 on H-RES-35. §1 reads a ruling already applied to the 12-04 recompute. §4 fixes decision rules before the comparison and the probes they govern. All of it is folded into `cohort_refresh_ruling.md` §5 and §7, the configuration tables and the ledger at the December freeze. Zero markers.
- **Basis:** `deadline_overhead_ruling_2026-11-22.md` §1 and §2; `tick_deadline_and_calibration_rulings_2026-11-21.md` §1.3 and §3; `api_configuration_verification.md` §1, §2 and §4; `cohort_options_ruling_2026-11-21.md` §7; `cohort_refresh_ruling.md` §7; `h_res_28_rulings_2026-12-02.md` §2.5 and §3; `calibration_outcomes_record_2026-11-26.md` §3; the 12-04 recompute as the hub relayed it (summary sha256 `bcfc794ad098959d0407b62c18e0a46676daf67a31b0fb982a4ec28ca62abcf0`, not yet read by Research).

## 1. The 12-04 recompute

### 1.1 The book term: the same reading, with one condition

**Agreed.** §1 defines overhead as the time per tick not spent waiting on a call, the barrier or a fill. A venue book's row is written only after the barrier releases, so its timestamp contains barrier wait. Taking the book term from books off the barrier is the reading §1 requires, and reproducing 99 seconds on November's data confirms the tool matches the figure D was first built on.

**The condition.** A venue book also does work a paper book never does: the pre-trade venue check, order submission and reconciliation by order id. These are requests to the broker. They are not model calls, not barrier waits and not fill waits, so under §1 they are overhead, and no execution bound covers them. If the pipeline term already contains them, nothing changes. If they sit only in venue-book rows, the paper-only book term leaves them out and understates overhead.

1. Operations states where the venue-side work is measured.
2. If it is not in the 122.8 seconds, it is measured on the snapshots' venue ticks of 2026-12-01 to 2026-12-04 and added tick by tick, and the maximum is taken again.
3. **D stays at 810 unless the worst tick's total exceeds 210.0 seconds,** that is, unless the venue-side work adds more than 12.2 seconds to it. If it does, D falls by the formula before the open of 2026-12-07. It cannot rise.

### 1.2 The arithmetic

1,800 − 720 − (122.8 + 75) − 60 = 822.2 seconds, rounded down to 30 seconds: **810.** This takes the log push at its November bound of 75 seconds. Operations confirms that no shakedown tick's log push exceeded 75 seconds. If one did, its measured value replaces the bound for that tick.

The tick that moved D, `20261201T173408Z`, counts. The rule takes the maximum and has no exclusion.

**What follows from 810.**

1. The timeout stays at 300 seconds. It is capped at D, and D is far above it.
2. The calibration bound is not re-run (overhead ruling §2.3).
3. The bound on a run falls from 1,734 to about 1,728 seconds, so the start-time edge of the contingencies ruling §3 moves about six seconds later. The flag at 8.5 minutes stays on the safe side and does not change.
4. From the open of 2026-12-07, the check under the overhead ruling §2.5 uses the same method. In December the book term comes from the snapshots and DeepSeek, which are then the books off the barrier.

### 1.3 The other figures

They agree with the rules. Each R is at or above its calibration value: Astra 232 to 233, Argon 858 to 890; Sonnet 537, Opus 649 and Grok 10,462 are unchanged. The largest allowance is Argon's, 2 × 890 = 1,780, under the 4,096 floor, so no cap moves. Research has checked the relayed figures, not recomputed them. The summary file and the shakedown's per-call table go into the freeze splice with their hashes, and Research recomputes from them then. Nothing relayed is close enough to a threshold for the recompute to change what freezes on 2026-12-07.

## 2. Which table takes the column

**The hub's proposal is right that the column belongs to a table built and verified at the freeze. It is wrong to leave the RQ6 table as it is.** `cohort_options_ruling_2026-11-21.md` §7, ratified with option B, lists the Per-Model API Configuration table among the sections rewritten under B. A confirmatory registration whose RQ6 table names the pilot models would register the wrong configuration.

1. **The RQ6 table becomes the confirmatory window's configuration table,** in place, with the new column. It has eleven rows. Five are the confirmatory targets. Five are their registered fallbacks, because the deposit registers each arm's target and its fallback so that it is true under every gate outcome (`cohort_refresh_ruling.md` §7). A fallback that enters Phase B runs on the lock. The eleventh row is DeepSeek, marked exploratory, because it runs in the window on the same lock.
2. **The fallback rows are verified on what the record already holds.** Items 1 to 4 of `cohort_refresh_ruling.md` §7 come from their production records from the handover to the close of 2026-12-17. No level is sent to them, so the cell says so with the observed counts (`cohort_refresh_ruling.md` §5 item 3). Their temperature cells read "Not exercised: none sent". The exception is the two Claude snapshots, under §3.
3. **The pilot table, as run, moves to the pilot's disclosures** under the heading "Phase A configuration, as run". It keeps the cells of `api_configuration_verification.md` §4, which fill its VERIFY markers, and it does not take the new column. The pilot's client history belongs in the disclosures that already carry it: the floating installs, the major versions crossed, and the Anthropic API-version boundary of `h_res_28_rulings_2026-12-02.md` §4. A single column would misstate a configuration that changed during the pilot.
4. **Copies.** `api_configuration_verification.md` §4 puts the table in three files: `docs/PRE_REGISTRATION.md`, `docs/METHODOLOGY.md` and `docs/RQ5-RQ6-specification.md`. The hub's message names two. The census at the freeze confirms the count, and all copies carry the same text.

## 3. Temperature on Claude

### 3.1 What the record says

**Production does not send temperature, so the first explanation holds.** `api_configuration_verification.md` §1, read from the adapter code at `294857a` on 2026-11-19: `get_adapter` defaults `temperature` to `None`, and each adapter adds the parameter only when it is set. The Claude adapter's request carries `max_tokens` and no sampling field (§2). The pilot Claude arms have therefore never sent temperature on either API version.

**So six weeks without errors tell us nothing about whether API version 2026-10-21 accepts temperature for those models.** Nothing was sent that the API could reject. Only a probe can test the second explanation.

**One gap.** The code was read at one commit. The claim for 2026-10-21 to 2026-11-19, and after that, rests on the factory and the adapter not having changed. Operations confirms this from the history of `src/adapters/__init__.py` and `src/adapters/anthropic_adapter.py` from 2026-10-21 to the lock. For the refreshed arms the direct evidence is the request bodies captured since raw capture began, which Operations checks for the absence of any sampling field.

### 3.2 The Scope line is restated

**Yes, for two reasons.**

1. **It describes an API version the pilot's Claude arms left around 2026-10-21.** That date falls before the v4 boundary, so it covers the whole v4 window, the part of the pilot that matters most.
2. **"Honours" describes what the provider does when a value is sent.** The pilot sent none, and the 11-19 record marks the cells "Not exercised". The line must not read as a description of the pilot's sampling.

**The restated line,** for the pilot table of §2 item 3:

> Scope. No temperature or other sampling parameter was sent to any arm in production, in either phase (`api_configuration_verification.md` §1). The probe of 2026-11-14 found that the Claude models honour temperature under Anthropic API version 2023-06-01. The pilot's Claude arms were called on API version 2026-10-21 from the first production install of `anthropic` 2.0.0 or later, on or after 2026-10-21, at the time given by the ledger. Anthropic's migration guide for that version removes `temperature`, `top_p` and `top_k`. Production sent none on either version, so the boundary did not change the sampling configuration.

One sentence is added after the §3.4 probe, depending on its result:

- if every call errors: "A probe on the production lock on 2026-12-05 returned an error for every value sent, as documented."
- if any call is accepted: "A probe on the production lock on 2026-12-05 found temperature accepted under API version 2026-10-21, contrary to the migration guide. Whether it is honoured is not established."

If the probe runs on a later date, the sentence carries that date.

### 3.3 A correction to H-RES-28 §3.1

H-RES-28 §3.1 restated the refreshed Claude arms' temperature cells from Anthropic's migration guide alone. `cohort_refresh_ruling.md` §7 item 6 requires a probe outside production. A cell from documentation alone does not meet that condition, and this project has seen documentation and served behaviour diverge before (`xai_probe_followup_ruling_2026-11-22.md` §5).

**The pre-calibration probe may not settle it.** `tick_deadline_and_calibration_rulings_2026-11-21.md` §3.2 records the finding as "any value other than 1 returns an error with reasoning on". That is the behaviour of API version 2023-06-01 with thinking on. Under 2026-10-21 the guide says every value errors, including 1. So:

1. **Operations states which SDK and API version the 11-21 adapter probe ran on.**
2. **If it ran on the lock** (SDK 2.3.0, API version 2026-10-21) and temperature 1 was accepted, that is a divergence from the guide. The cell then states what the probe found, not what H-RES-28 §3.1 wrote.
3. **If it ran on 2023-06-01,** it does not establish the production cell. The cell is established by the §3.4 probe. The text of H-RES-28 §3.1 stands only if that probe agrees with it.

### 3.4 The probe

These are induced tests. They run outside market hours and enter no behavioural series. They run on the production lock and the production runner, through the production adapter with one field added, on one fixed retained input.

| Identifier | Calls | Field added |
|---|--:|---|
| `claude-sonnet-5-5`, `claude-opus-5-5` | 3 each | `temperature: 1`; `temperature: 0`; `top_p: 0.9` |
| `claude-sonnet-4-6`, `claude-opus-4-6` | 3 each | the same |

**Twelve calls.** Each records the HTTP status, the error type and message, and, if the call is accepted, the finish reason and usage. The capture is committed under `docs/ops/` with its hash.

**Timing.** It runs with the comparison of §4 if that is convenient, and in any case before the close of 2026-12-17. It does not gate the open of 2026-12-07, because nothing sent in production changes whatever it finds.

**The other three arms.** `gpt-6-astra` is "rejected" and `grok-4.7` and `gemini-4-argon` are "accepted". Those cells also rest on probes. The probes ran either on the PI's computer or on an unstated environment, and calibration's `openai` was 2.31.0 against the lock's 3.37.0. Their item-6 probes are therefore repeated on the lock in the same batch. If the method for telling "honoured" from "ignored" on Grok and Argon is not yet written, Research specifies it before that probe runs.

## 4. The comparison for Astra, Grok and Argon: decision rules fixed now

The rules below are fixed before the comparison is read. They follow `h_res_28_rulings_2026-12-02.md` §2.3.

1. **No difference in any field that reaches the model, other than the cap:** no replay. The ledger entry on the calibration environment records the comparison, and calibration stands for the arm.
2. **A difference in a field that can change reasoning or output** (the effort or reasoning field, the response format, the meaning of the output cap, or a sampling field): the arm gets a replay of the Claude form, set P only. That is 39 pairs on the registered send subset, built by the production adapter on the lock and the production runner, sent and omitted back to back, alternating by tick. The decision rule is the registered paired test. **Shown:** the arm keeps sending. **Not shown:** the arm omits its level from the open of 2026-12-07. **Not complete by then:** the arm keeps sending, and the record says the test ran only in calibration's environment.
3. **Any other difference** comes to Research, which rules before the open of 2026-12-07.
4. **Astra's reported default.** Route A rests on the API reporting `reasoning.effort: "medium"` when the level is omitted. If it reports anything else on the lock, Route A has failed. Astra then omits the level from the open of 2026-12-07, because omitting is the provider default by definition. The cell then reports the level the API returns, with its counts. No other level is sent, because choosing one after calibration would be choosing after the numbers.
5. **Every valid replay call enters the maximum** for R and the timeout, in a second run of the same rule before the open of 2026-12-07. Under the overhead ruling it does not touch D.

The calibration-environment ledger entry may land on Saturday for the Claude arms. The comparison for the other three is then added as a further entry, not by editing the first.
