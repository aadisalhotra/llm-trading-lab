# H-RES-28 — The Claude Request in Production Against Calibration's

- **Status:** Research's rulings of 2026-12-02 on H-RES-28, requested by Friday 2026-12-04 at noon. They are folded into `docs/registrations/cohort_refresh_ruling.md` §5, the configuration table and the ledger at the December freeze. §2.3 fixes a decision rule before the run it governs. Zero markers.
- **Seen before ruling:** the hub's summary of Operations' comparison of request bodies, and the shakedown's reasoning counts. Neither is on origin in a form Research has read.
- **Basis:** Anthropic's effort page and its migration guide for API version 2026-10-21, read on 2026-12-02; PyPI release dates; `requirements.txt` and `requirements.in` on `main` at `8a185d85`; the ledger entry `production_dependency_lock`.

## 1. The levels are the documented defaults

**Yes.** Anthropic's effort page says that most Claude models default to high effort, and that Claude Opus 5.5 and Claude Haiku 5.5 default to medium. It also says: "Setting `effort` to the model's default (`"medium"` on Claude Opus 5.5 and Claude Haiku 5.5, `"high"` on other models) produces exactly the same behavior as omitting the `effort` parameter entirely." So `claude-sonnet-5-5` sends `high` and `claude-opus-5-5` sends `medium`.

**The API version does not change this, on Anthropic's documentation.** The migration guide for 2026-10-21 lists every breaking change in it: document blocks in assistant messages, citations in user messages, the removal of `temperature`, `top_p` and `top_k`, renamed Admin API fields, and SDK changes. Nothing in it concerns thinking, effort, `max_tokens`, stop reasons, usage fields or the model field.

Operations saves dated copies of both pages.

## 2. What carries over from calibration

### 2.1 Caps, timeout and D: yes

1. **The caps carry over by construction.** Each is a maximum over observed reasoning, with a floor of 4,096. The recomputation at the close of 2026-12-04 takes that maximum over calibration and the shakedown together, and the shakedown is production-shaped, so whatever production does is in it. A correction can only raise a cap. Both Claude arms sit on the floor, which is about six to eight times their calibration R.
2. **The timeout carries over the same way.** It is cohort-wide, set by Grok's 172.5 seconds, and the recomputation includes every shakedown latency. The slowest Claude call in calibration was 74.6 seconds.
3. **D does not depend on the SDK.** Its overhead is measured on the production runner.
4. **The guard stands.** One budget stop in a validated session reopens that arm's rung.

### 2.2 The send/omit outcome: confirmed on the production shape before the freeze

The registered paired test was run on SDK 0.92.0 with `anthropic-version: 2023-06-01`, and production runs SDK 2.3.0 with `2026-10-21`. Anthropic documents the equivalence and documents no relevant change, but this project has seen a provider's documentation and its served behaviour diverge (`xai_probe_followup_ruling_2026-11-22.md` §5). The test is repeated on the production shape. It is cheap, and it answers a second question, in §2.4.

### 2.3 The replay

**Built by the production adapter, on the production lock and the production runner's environment, for each Claude arm, on the 39 inputs of the registered send subset, trading leg:**

| Set | Calls | Effort | `max_tokens` | Purpose |
|---|--:|---|--:|---|
| P | 78: 39 pairs | sent and omitted, back to back, alternating by tick as registered | 20,480 | the registered paired test, on the production shape |
| U | 39 | sent | 128,000 | descriptive: separates the cap from the SDK and API version |

**Decision rule, fixed now.** The rule is the paired test as registered, on set P: total output, a 90% interval within 0.80 to 1.25, at least 30 valid pairs.

1. **Shown:** the arm keeps sending its level.
2. **Not shown:** the arm omits it from the open of 2026-12-07. Omitting is the provider default by definition.
3. **If the replay cannot be completed before the open of 2026-12-07:** the arm keeps sending, on calibration's test and Anthropic's statement, and the record says the test was run on API version 2023-06-01 only.

**Every valid call of P and U enters the recomputation,** at the close of 2026-12-04 if the replay is done by then, and otherwise in a second run of the same rule before the open of 2026-12-07. The calls are induced tests, enter no behavioural series, and run outside market hours.

### 2.4 Sonnet's reasoning in the shakedown

Sonnet reasoned on 1 of 26 decision calls in the shakedown, against 9 of 39 sent decision calls in calibration (Fisher's exact test, two-sided p = 0.04). The inputs differ. The shakedown runs on books started empty on 2026-12-01, and calibration's inputs carried the snapshots' books. The test therefore does not separate three explanations: the inputs, the SDK and API version, and the lower `max_tokens`.

The replay does. On the same 39 inputs Research compares, call by call, how often each arm reasoned:

1. calibration's sent calls against set U, which tests the SDK and API version at the same cap;
2. set U against the sent calls of set P, which tests the cap.

**This decides nothing about the configuration.** Production runs the production shape whatever the answer, and production's reasoning rates are what the paper reports (`h_res_26_rulings_2026-12-01.md` §3.4). It decides how calibration is described. And if the cap itself changes how much Claude reasons, the paper says so: a cap that shapes reasoning is not a neutral constraint.

### 2.5 The other three arms

**Calibration ran on the PI's computer, and nothing yet shows its SDKs matched the lock for any arm.** Before the freeze, Operations repeats the comparison for `gpt-6-astra`, `grok-4.7` and `gemini-4-argon`. It compares the installed SDK or HTTP client and its version, and the request body as built, field by field, against what calibration sent. Any difference in a field that reaches the model, other than the cap, comes to Research. For Astra this includes the effort that the API reports when it is omitted, the evidence for Route A, re-read on the production lock.

## 3. How the difference is recorded: both

### 3.1 The configuration table

The table gains one column, **client and API version.** For every arm it gives the package and version from the lock, and the API version wherever the provider has one. It also records streaming and that no automatic retry is enabled.

The Claude temperature cells are restated to the API version: "Rejected: under API version 2026-10-21 any `temperature`, `top_p` or `top_k`, at any value, returns an error."

### 3.2 The confirmatory window

**The lock is part of the pinned configuration.** No SDK or API version changes in the window except by a documented regime event, with a boundary before and after and a ledger entry, as for a change of model.

### 3.3 The ledger: two entries

1. **The calibration environment.** Where calibration ran, each arm's SDK and version, and Anthropic's API version (`2023-06-01`, from SDK 0.92.0, released 2026-04-08). Also the comparison with production, the replay, and its outcome.
2. **An addition to `production_dependency_lock`,** which is not edited. That entry lists releases in the week before the lock and omits the one that mattered most. `anthropic` 2.0.0, released 2026-10-21 at 15:51Z, moved both Claude arms from API version 2023-06-01 to 2026-10-21 from the first production install after it. The floating install also crossed other major versions during the pilot: `google-genai` 2.0.0 (2026-05-07), `openai` 3.0.0 (2026-08-12) and `anthropic` 1.0.0 (2026-08-20). The new entry lists them.

## 4. The pilot's Claude series cross an API-version boundary

From the first production run that installed `anthropic` 2.0.0 or later, on or after 2026-10-21, `claude-sonnet-4-6` and `claude-opus-4-6` were called on API version 2026-10-21.

1. **It is recorded as a boundary** in the two Claude arms' pilot series. Anthropic's guide documents no change for requests like this project's, which send no sampling parameters, documents or citations, so no effect is expected. The boundary is recorded because a configuration changed, not because something is known to have moved.
2. **It falls before the v4 boundary of 2026-10-23,** so the v4 window lies wholly after it. Only the last two days or so before v4 straddle it.
3. **Its time is read from the run logs, not inferred.** Operations finds the first intraday run whose install log shows `anthropic` 2.x. GitHub keeps run logs for 90 days by default, so the logs of 2026-10-21 expire around 2027-01-19. They are read and saved now, with the install lines of the other three majors if they are still retained.
