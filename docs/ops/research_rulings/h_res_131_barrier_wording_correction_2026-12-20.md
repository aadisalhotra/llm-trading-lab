# H-RES-131 — Correction to H-RES-126 §3: the Barrier Disclosure's Wording

- **Status:** Research's dated correction of 2026-12-20 to `h_res_126_go_live_rulings_2026-12-20.md` (`fadbfd2f…`) §3, on Reports' point relayed in H-RES-131. H-RES-126 is not edited. Zero markers.

## 1. What changes, and why

The project's public text uses "live" only for real capital. Before Phase B, all venue traffic was on the broker's paper account. Two phrases in the §3 paragraph used "live" for that traffic:

- "never engaged on live venue traffic before Phase B";
- "not on live evidence".

Both are replaced, and nothing else changes. The counts and the conclusion stand.

## 2. The paragraph, final

Reports prints the following verbatim. It replaces the whole of H-RES-126 §3's quoted paragraph:

> The cross-book barrier, which serializes opposite-side orders on one ticker within a cycle, never engaged on venue traffic (broker paper) before Phase B. In the venue-validation period no order-sending cycle contained opposite-side orders on the same ticker: 0 of 147 cycles in November 2026 and 0 of 38 from 7 to 18 December 2026 (11 December cycles had more than one book trading the same ticker, always on the same side). No `BARRIER_DELAYED` record and no post-barrier wash rejection occurred; with no contended cycle, those zeros carry no information about the barrier. Its behaviour under contention rests on code review, four unit tests and a five-book `CycleBarrier` measurement of 2026-11-08, not on evidence from venue traffic. Phase B reports the count of contended cycles each month, and the first contended cycle is recorded in the integrity ledger with its outcome.

The rest of H-RES-126 §3 is unchanged: the paragraph is updated with the count through 2026-12-31 at the Go/No-Go.
