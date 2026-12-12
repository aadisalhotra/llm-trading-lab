# The Pilot Timeout Count, Groups 1 and 2 — Record and Rulings

- **Status:** Research's record and rulings of 2026-12-09 on H-RES-52. This completes `pilot_timeout_classification_ruling_2026-11-23.md` §2 item 5. It also carries a dated correction to `pilot_timeout_count_record_2026-12-09.md` §2, which is not edited. The three rulings of §3 apply the test fixed on 2026-11-23 and add no new test. Everything here is folded into `api_call_timeout.md` §3 and the pilot's data-integrity section at the December freeze. Zero markers.
- **Basis:** H-RES-52 as relayed. That covers the adapters' history up to the 300-second constant (`8f6adf03d`, 2026-09-17 22:42 ET), the sweep of every failed pilot row on all six arms, and the two rows whose recorded latency spans two attempts.

## 1. The client timeout in force, by arm and period

`pilot_timeout_classification_ruling_2026-11-23.md` §2 item 2 gave 120 seconds for every arm before the constant. **That holds only for xAI and DeepSeek.** The figures in force were:

| Arm | Period | Client timeout in force |
|---|---|---|
| `claude`, `claude_opus` | 2026-04-08 to 2026-09-17 | Anthropic SDK default: 600 s per attempt (5 s connect), 2 automatic retries |
| `gpt` | 2026-04-08 to 2026-09-17 | OpenAI SDK default: 600 s per attempt (5 s connect), 2 automatic retries |
| `gemini` | 2026-04-08 to 2026-08-02 | `google-generativeai` default: 600 s, with retries inside it |
| `gemini` | 2026-08-02 to 2026-09-17 | none: `google-genai` sent `timeout=None` (migration `441e7a580`), so only Google's server deadline applied |
| `grok`, `deepseek` | 2026-04-08 to 2026-09-17 | `requests`, 120 s |
| every arm | from 2026-09-17 | 300 s, or less where cut to the time left before D |

**Three consequences for the pilot's disclosures:**
1. **Gemini had no client timeout from 2026-08-02 to 2026-09-17.** Any Gemini timeout in that window is provider-side by construction. This joins the pilot's configuration history.
2. **The Anthropic and OpenAI clients retried twice automatically.** That was at 600 seconds per attempt before the constant and at 300 seconds after it, until `5ef0b2a6d` (2026-11-29). A Claude or GPT call could therefore run to about three times its per-attempt timeout before failing. This extends the retry disclosure to 12-01 with the per-attempt figures. Neither arm has a timeout row, so no count changes.
3. **The defaults were read from the installed sources,** not from each historical version, because the SDKs floated until 2026-10-24. Gemini's 600 seconds is confirmed directly by its error text. For the Anthropic and OpenAI arms the figure is the current default and is reported as that. It affects no count, since those arms have no timeout rows.

## 2. The counts

**Group 1, rows of class `TIMEOUT` from 2026-11-15:** 0 on every pilot arm.

**Group 2, rows read as timeouts from their error text before 2026-11-15:** 11 rows, tested against §1's figures. No connection failures.

| Arm | Date | Elapsed | Timeout in force | Result |
|---|---|---|---|---|
| `grok` | 04-24, 08-20, 08-25, 09-17 | 120.1–120.2 s | 120 s | stand (the four xAI calls of `api_call_timeout.md` §2) |
| `grok` | 11-05 | 300.1 s | 300 s | stands |
| `deepseek` | 04-22 | 120.2 s | 120 s | stands |
| `gemini` | 06-05, 06-08 15:23Z, 11-10 | — | — | provider-returned deadlines (§2 item 1) |
| `gemini` | 06-08 14:52Z | 600.0 s | 600 s | stands |
| `gemini` | 07-07 | 654.4 s over two attempts | 600 s | **unresolved** (§3.1) |

Every xAI and DeepSeek row reads "Read timed out", not a connect error, so the connection had opened.

**Group 3, the 148 Gemini rows:** see the correction of §4.

## 3. Rulings

### 3.1 Elapsed time spanning two attempts: unresolved

Two rows record latency from the start of attempt 1 to the failure of attempt 2, retry delay included:
- Gemini 2026-07-07, attempt 2, 654.4 seconds;
- `gemini_2026-05.jsonl` line 171, 2026-05-20, attempt 2, 733.4 seconds, one of the 148.

**The failing attempt's own elapsed time is not recorded.** The test of 2026-11-23 is applied to the call that failed, so for that call no elapsed time exists. Under §2 item 4 both rows are **unresolved**.

**The error text points to a deadline, and the record says so.** But the arithmetic cannot confirm it. Attempt 2 reached a 600-second deadline only if attempt 1 and the retry delay together took no more than 54.4 seconds (07-07) or 133.4 seconds (05-20). A fast first failure would fit that, and nothing in the retained record shows one. The run logs that might have shown it have expired.

**Neither row is reclassified as a connection failure.** Unresolved is its own category, which is why §2 item 4 exists. The test was fixed before the count, and reading a deadline into the error text now would be choosing after the fact.

### 3.2 DeepSeek 2026-09-09: not in group 2

A 504 page from DeepSeek's CDN after 30.3 seconds ("can't connect to the server") was never read as a timeout. It is a provider-edge failure delivered as an HTTP response. **Group 2 is defined as rows read as timeouts from their error text, so the row is not in it.** It is named in §3.3's list. In the causal decomposition it is provider-side. Its text describes the edge failing to reach DeepSeek's own servers, not the client failing to reach DeepSeek.

### 3.3 Connection-like failures never read as timeouts: named

These rows were never read as timeouts, so the test did not cover them. They are counted as failures in every completeness denominator. The note names them so that it does not imply the pilot had no connection failures:

| Arm | Error | Rows |
|---|---|--:|
| `gemini` | "Server disconnected without sending a response" | 4 |
| `grok` | `RemoteDisconnected` | 1 |
| `deepseek` | "Response ended prematurely" | 4 |
| `deepseek` | CDN 504, "can't connect to the server" (§3.2) | 1 |

The first three kinds are connections closed during the exchange. The record cannot say whether the provider or the network closed them. They are recorded as "connection closed, provider or network not separable". The CDN 504 is provider-side (§3.2).

## 4. Correction to `pilot_timeout_count_record_2026-12-09.md` §2

That record gave "Unresolved: 0" and counted every client-side row by its recorded elapsed time. Under §3.1, `gemini_2026-05.jsonl` line 171 (2026-05-20, 733.4 seconds recorded over two attempts) is **unresolved**. It moves out of its category line, whose count falls by one, and onto a new line: "unresolved: elapsed time spans two attempts", count 1.

**The 148 then read:** 58 provider-returned deadlines, 89 client-side deadlines tested and standing, 1 unresolved, and no connection failures.

**What does not change:** under `pilot_timeout_classification_ruling_2026-11-23.md` §3 item 4, the §3.10 paragraph is restated only if connection failures are found. None were. **The paragraph stands.** The note records 147 rows resolved and 1 unresolved, with the error text of the unresolved row.

## 5. Summary for the note

Across the pilot's timeouts, every row was tested against the client timeout actually in force for its arm and period. No timeout was found to be a connection failure.

**Two rows are unresolved,** both because their recorded latency spans two attempts (§3.1): 07-07 in group 2 and 05-20 in group 3.

**Ten further failures** are connection closures or a provider-edge failure. They were never read as timeouts and are named in §3.3.
