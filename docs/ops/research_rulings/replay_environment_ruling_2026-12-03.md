# The Replay's Environment, and the Shakedown of 2026-12-03

- **Status:** Research's ruling of 2026-12-03 on H-RES-30, issued before the replay runs. §1 confirms the hub's ruling on the replay's environment, with two additions. §2 records two consequences of the slots missed on 2026-12-03. It is folded into `h_res_28_rulings_2026-12-02.md` §2.3 and the slot-identity registration at the December freeze. Zero markers.

## 1. The replay on Python 3.14: confirmed, with two additions

**The hub's reasoning holds.** The model sees only the request. If every request is shown to be the same bytes as the one the production runner builds, the interpreter cannot have changed what the model was asked. Python 3.11 is not required.

**Two additions.** Both close gaps the body check leaves.

1. **The headers that carry API semantics are checked with the body.** `anthropic-version`, any `anthropic-beta`, and `content-type` must equal the production runner's. Authentication, `user-agent` and the SDK's runtime-telemetry headers (`x-stainless-*`) are excluded: they name the interpreter and will differ, and the API does not read them for behaviour. A mismatch in a checked header stops the replay, as for the body.
2. **The measured quantities come from the provider's own bytes.** For each call, the stream's final usage event and the stop reason are kept as received. Reasoning tokens, total output and the finish class are computed from those. The SDK's parse under 3.14 then plays no part in what is measured.

**The reference requests are built on the production runner,** by the production adapter on 3.11, for all 117 calls per arm: the 39 pairs of set P in both settings, and the 39 calls of set U at 128,000.

**Latencies measured on the PI's network** enter the recomputation as ruled. They can only raise the timeout, which is capped at D. At about 75 seconds the slowest Claude calls are far from binding.

## 2. The shakedown of 2026-12-03

**2.1 The 10:30 tick should not have decided.** It started 784 seconds into its slot. Under the slot-identity guard's start window (`slot_identity_guard_ruling_2026-11-21.md` §2) a run that starts more than 600 seconds into its slot decides for nothing, and the slot is recorded as missed. Either the guard has not landed, or its window measured from some other instant than the pipeline's start (`calibration_contingencies_ruling_2026-11-21.md` §3.1). Operations says which.

**Whichever it is, the guard and its window must be in force at the open of 2026-12-07.** The first validated tick that starts more than 10 minutes late must decide nothing. On 2026-12-03 the day therefore counts 10 slots run under the record as written, and 9 under the rule.

**2.2 Consequences for the snapshots' venue books.** The snapshots traded on the venue path that day.

1. **The missed slots are missed decisions in their completeness.**
2. **Their stops were not evaluated from the open to the 10:30 tick.** The unprotected time is reported, as for a withheld tick (`h_res_24_rulings_2026-11-30.md` §3.4).
3. **The late tick is reported on their rows:** a decision 13 minutes into its slot.

**2.3 In a validated session** this would not have counted: 10 of 13 slots, or 9 under the rule, is below the 11 that the 80% rule requires (`h_res_24_rulings_2026-11-30.md` §3.2). The margin over 15 validated sessions is three. Each defect of this kind in the validation weeks costs one of them.
