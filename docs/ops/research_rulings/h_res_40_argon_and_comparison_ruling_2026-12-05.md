# H-RES-40 — Argon's Request Differences, Astra's Route A, and the §3 Readings

- **Status:** Research's ruling of 2026-12-05 on H-RES-40. It rules under `h_res_35_rulings_2026-12-04.md` §4.3 before the open of 2026-12-07. §1.2 fixes a decision rule before the check it governs. Everything here is folded into the five-arm configuration verification record, the configuration table and the ledger entry for the calibration environment at the December freeze. Zero markers.
- **Basis:** H-RES-40 as relayed: the local-capture comparison on input `20261124T143319Z:gpt`, calibration's code at `378520273` against `main` on the lock; Operations' readings (a) to (c); the Astra default captured on 2026-12-05 at 15:58:09Z.

## 1. Argon: §4.1 applies, once one check before the open confirms it

### 1.1 The three differences

1. **The cap, 32,768 to 20,480.** This is excepted by §4.1. Calibration's largest Argon total was 2,224.
2. **`x-server-timeout`, 960 to 300.** This is a transport deadline and does not reach the model. Calibration's 960 was the calibration bound, and production's 300 is the cohort timeout. It has one consequence, ruled in §1.3.
3. **`inlineData.mimeType` becomes `mime_type`.** This is the one that needs evidence. The model's input includes the chart, and a part whose type the server misread would change what the model sees.

### 1.2 Why the evidence offered does not settle it, and the check that does

**The proto JSON rule is the right expectation.** A parser accepts the lowerCamel name and the original field name alike. So the expected outcome is "no difference".

**The 49 accepted calls show that the request was valid.** They do not show that the image was read as an image.

**The token share does not isolate the image.** The trade and screening prompts also differ in text, and the books started empty on 12-01 shorten that text. A fall of 594 tokens in the median is of the order that one image costs. It cannot be split between the image and the text from these figures. The empty-books reading is plausible, but it is not shown.

**The check.** Three `countTokens` requests on the lock, which generate nothing, on input `20261124T143319Z:gpt`:

| Body | Image part |
|---|---|
| A | as calibration's client built it (`inlineData.mimeType`) |
| B | as the lock builds it (`mime_type`) |
| C | B with the image part removed |

**Decision rule, fixed now:**

1. **Total(A) equals Total(B), and Total(C) is lower than both.** The server parses both spellings identically, and the check could see the image. §4.1 applies, there is no replay, and calibration stands for Argon. If the response carries a per-modality breakdown, its image count is recorded too.
2. **Total(A) differs from Total(B).** The spellings are not parsed alike. Before the open of 2026-12-07, Argon's adapter sends the part as calibration's client did. The 49 shakedown trade calls are recorded as sent under the other spelling, and Research rules on the shakedown's Argon record. The shakedown was not a validated period, so no validated session is affected.
3. **Total(C) equals Total(B).** The check is blind: the image is not counted either way. Research rules before the open.

The check runs where the Sunday replay would run, under the header and URL checks of `temperature_honoured_or_ignored_method_2026-12-04.md` §4, and its capture is committed with a hash.

### 1.3 The server deadline is classed TIMEOUT

With `x-server-timeout` at 300, an Argon call that runs long may be ended by Google's server with a deadline error, not by the client's timeout. The two are the same event. Otherwise Argon would book as `API_ERROR` what every other arm books as `TIMEOUT`.

**The adapter lists Google's deadline error by name, HTTP 504 or `DEADLINE_EXCEEDED`, and maps it to `TIMEOUT`.** It does not match by pattern (`deadline_overhead_ruling_2026-11-22.md` §4.3). The mapping lands with the handover if it is not already in the adapter. Argon's slowest valid call was 160.6 seconds, so the case is not expected to arise.

## 2. Grok and Astra: §4.1, no replay

**Grok is byte-identical.** **Astra differs only in the cap,** and in `accept-encoding`, which governs only how the response is compressed. Neither arm is replayed.

**The paper notes one limit that follows.** Whether the cap shapes how often an arm reasons was tested only on the two Claude arms (`replay_outcome_record_2026-12-03.md` §4). Astra's cap fell from 128,000 in calibration to 20,480 in production, and Argon's from 32,768 to 20,480, and neither was replayed. Their largest calibration totals were 1,292 and 2,224, far below either cap. The paper states that the cap's neutrality was tested for Claude and inferred for these two.

## 3. Astra: Route A holds, and the cell names the endpoint

**On the lock, with the level omitted, the Responses API reports `medium`.** Route A holds.

**The cell must say where that comes from.** Production calls Chat Completions, which reports no level. The evidence has two parts:

1. the level the Responses API reports when none is sent, on 2026-11-21 and on the lock on 2026-12-05;
2. on the production endpoint, the paired test showing that sending `medium` and omitting the level are equivalent (0.983, 90% interval 0.965 to 1.002).

**Cell text:** "`medium`, sent. The level the OpenAI Responses API reports when none is sent (2026-11-21; on the production lock 2026-12-05). Production calls Chat Completions, which reports no level; there, sending and omitting are shown equivalent by the registered paired test."

## 4. The §3 readings

1. **(a) The 11-21 probe ran on API version 2023-06-01.** Under `h_res_35_rulings_2026-12-04.md` §3.3 item 3, the refreshed Claude cells are settled by the §3.4 probe. Until then, the text of H-RES-28 §3.1 is provisional.
2. **(b) The adapter factory and the Claude adapter did not change between 2026-10-21 and the lock.** The gap of H-RES-35 §3.1 is closed. The pilot's Claude arms sent no temperature on API version 2026-10-21. Commit `ab767f613` of 2026-11-21 is cited in the verification record as the guard that withholds temperature from the refreshed arms.
3. **(c) No sampling key appears in any of the 493 captured request bodies.** That is the direct evidence for the refreshed arms, and it goes in the verification record with the capture's location.

## 5. Also noted

1. **The fallbacks returned only their configured names, on 98 of 98 legs per book.** Each identity list is the configured identifier only. This becomes item 2 of the fallback rows' verification (`h_res_35_rulings_2026-12-04.md` §2 item 2) through the close of 2026-12-17.
2. **The corrected recompute summary of record is `258822a239cc61bb4ccff301b158c2c1a15e99e6fadce1102a0ddc962ce98e6b`.** Research recomputes from it at the freeze.
3. **The 2-second slip in Research's correction note.** The snapshots' venue rows were written at 16:04:59Z, not 16:04:57Z, which was DeepSeek's paper row. The note stays verbatim. At the freeze the companion file carries a dated correction line to that effect. Nothing in the note's conclusions depends on the two seconds.
