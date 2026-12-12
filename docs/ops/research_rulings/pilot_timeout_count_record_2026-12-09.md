# The Pilot Timeout Count — Record, and a Correction to the 11-23 Ruling

- **Status:** Research's record of 2026-12-09 on H-RES-50, with a dated correction to `pilot_timeout_classification_ruling_2026-11-23.md` §2 item 2. The ruling's text is not edited. The record is folded into `api_call_timeout.md` §3 and the pilot's data-integrity section at the December freeze. Zero markers.
- **Basis:** H-RES-50 as relayed: Operations' count of the 148 Gemini pilot failures that `docs/PRE_REGISTRATION.md` §3.10 describes.

## 1. Correction to §2 item 2

§2 item 2 gave the client timeout in force before the 300-second constant as 120 seconds. **For the pilot's Gemini arm that is wrong.** The pilot Gemini adapter passed no timeout, so the SDK's default of 600 seconds applied, and 90% of it is 540 seconds. Operations applied the test at 600 seconds.

**The test itself is unchanged:** a client-side timeout stands as a timeout if it reached at least 90% of the timeout in force for that call. Only the figure for that arm was misstated.

**The other providers' timeouts in force before the constant are not yet established.** The ruling's single figure of 120 seconds may be wrong for them as well. Operations states, from the adapters' history, the client timeout in force for each pilot arm and period. Groups 1 and 2 of §1 are tested against those values. Groups 1 and 2 are the rows of class `TIMEOUT` from 2026-11-15, and the rows classified as timeouts from their error text before that date, including the four xAI calls. If their count has not been made, it is still owed. If it was in H-RES-48, which Research has not received, it is re-sent.

## 2. The Gemini count

**Connection failures: 0. Unresolved: 0.** Every row has an elapsed time.

| Error | Side | Rows | Elapsed |
|---|---|--:|---|
| `504 Deadline expired before operation could complete` | provider-returned deadline (§2 item 1) | 58 | not tested; provider-side by construction |
| `504 Deadline Exceeded` | client deadline | 47 | ≥ 600.0 s |
| `Timeout of 600.0s exceeded, last exception: 503` (high demand) | client deadline on a retry sequence | 31 | ≥ 593.2 s |
| `Timeout of 600.0s exceeded, last exception: 503 Connection reset by peer` | client deadline on a retry sequence | 1 | 599.5 s |
| `499 The operation was cancelled` | client cancellation at the deadline | 11 | ≥ 597.2 s |
| **Total** | | **148** | |

The 148 are exactly the Gemini failure rows up to 2026-05-22, less 44 quota failures and 11 parse failures.

**The one connection reset.** A retry sequence whose last exception was a connection reset ran to 599.5 seconds, past the 540-second threshold. It stands as a timeout under §2 item 2. Its last exception says the network may have played a part. The record names it so that a reader of the raw row is not surprised. It is not reclassified, because the test was fixed before the count and this row passes it.

## 3. Consequences

1. **The Gemini paragraph of §3.10 stands,** under §3 item 4 of the 11-23 ruling. The note records that it was checked: 148 rows, no connection failures, none unresolved.
2. **The split goes in the note, not the deposit paragraph:** 58 deadlines returned by the provider, and 90 client-side deadlines at the SDK's 600-second default. Of the 90, 32 were retry sequences that ended at the deadline. In 31 of those the last exception was a provider 503 for high demand, which supports §3.10's attribution to provider capacity.
3. **Those 32 rows are also evidence for the pilot retry disclosure.** The pilot Gemini client retried failed calls inside its 600-second budget. Retries were turned off for every arm from 2026-12-01. The disclosure of the retry asymmetry to 2026-12-01 cites them.
4. **Completeness and latency figures do not change** (§3 items 1 and 2).
