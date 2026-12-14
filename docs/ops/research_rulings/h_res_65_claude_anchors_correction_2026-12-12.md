# H-RES-65 — The Claude Books' 04-09 Anchors: Correction to §2.2, and the Launch-Window Entries

- **Status:** Research's dated correction of 2026-12-12 to `h_res_59_60_64_rulings_2026-12-12.md` §2.2 items 1 and 2, which are not edited. It follows Operations' application of §2.1's three proofs to `main`'s history, which shows facts H-RES-64 item 4 did not carry. It also rules on the ledger entries for two further launch-window facts, and confirms the hub's reading of the probe's §1 item 6. Zero markers.

## 1. The anchors: the swap is confirmed

§2.1's test follows the book's committed state through renames. The 12:53:26 ET rows were committed by CI (`010ae46df`), all made by `claude-opus-4-6`. The local commit `6fb70567e` at 18:09 ET moved them, and the state file with them, into the Opus book. A local commit that relocates CI-committed rows does not change who committed them, so the Opus book descends from that tick. The Sonnet book was rebuilt, and its first CI-committed rows are in `1d1deb683`.

| Book | First qualifying tick | Anchor |
|---|---|--:|
| `claude_opus` | 12:53:26 ET, `010ae46df` | 679.89 |
| `claude` | 19:17 ET, `1d1deb683` (CI dispatch, after the close) | 679.87 |
| the other four | 12:53:26 ET, `010ae46df` | 679.89 |

**This corrects §2.2:**
1. **There is no identity splice in either book on `main`.** Every row in the Opus book was made by Opus. The ledger records a **key move**: commit `6fb70567e`, the rows and state file moved, the old and new keys, the model identifier, and the tick of the moved rows. It is not a splice.
2. **The note "written after the close" belongs to the `claude` book's first row,** not Opus's.

**One caveat the record must carry.** Local smoke-test commits changed the Sonnet book before its first qualifying tick. So its return from $100,000 includes changes that SPY's anchor does not cover. Its 04-09-based alpha is therefore not like-for-like. That is a further reason, beyond §2.3, for the clean-window figure from 2026-04-23 to lead for the pilot books.

## 2. Ledger entries for (a) and (b): yes, each its own

The `launch_day_clobber` addition records what the clobber did. These two facts have different causes and fixes, and one of them bears on which model's decisions entered which book. Folding them into the clobber's entry would blur that.

1. **(a) The routing defect, fixed in `cacd80582`: its own entry.** Opus's runs were saved to `claude.json`, so from 2026-04-09 to the fix Opus's decisions entered the state file of the book Sonnet drives, and Opus's own state file stayed frozen. That concerns which model drove which book, the same kind of fact as an identity splice. The entry gives:
   - the defect;
   - the fix commit and its first governed tick;
   - the books affected and the window;
   - a statement that the seed tick of `h_res_59_60_64_rulings_2026-12-12.md` §3, the last tick of 2026-04-22, comes after that first governed tick.

   **If the fix took effect after the seed tick, the seed moves to the fix's first governed tick, and that is reported to Research.**
2. **(b) Local runs changed committed book state: its own entry.** It lists every local commit that wrote book state or decision rows between 2026-04-09 and the seed tick, including `4ffb6bfde`, which added a position to the Opus seed and first wrote the withdrawn 680.40, and the three local commits that began the Sonnet book. For each it gives the book and what changed. This is a fact about where the record came from: part of the committed state was not produced by the production workflow.

All three entries, the clobber's addition, (a) and (b), say that they fall in the unaudited launch window and that the seeded replay starts after them. Each cross-references the other two.

## 3. The probe's §1 item 6: the hub's reading is confirmed

A 400 or 422 counts as a rejection if its body names temperature, or names a range without naming another numeric field of the request. That stops a range error on `max_tokens` from being read as a temperature rejection. Because the matched text and the full error body are kept for every call, Research recomputes the classification from the table.
