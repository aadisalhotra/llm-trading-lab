# H-RES-117 — Review of the Manifest Generator at `6603f1dfd`

- **Status:** Research's review of 2026-12-19 of `scripts/build_deposit_manifest.py` on `review/deposit-manifest-2026-12-19` at `6603f1dfd`, against H-RES-108 §2, H-RES-109, H-RES-110 §1 and H-RES-116. Two changes are required (§2, §3). Zero markers.

## 1. What was run

The generator was read in full and then run on a local worktree. Nothing was pushed.

**The worktree:** `6603f1dfd`, with the `v1.json` branch (`be4b735ea`) merged in. Before the trial run, one local commit added H-RES-116's PDF to item 11. Without it the generator stops at citation closure on that PDF, as it should.

**The run's inputs:** `--v1-sha256 034dc4dc…`, a dummy `.env` with two values, and the output folder outside the repository.

1. **All checks pass.**
   - 804 files, 38,480,178 B;
   - section counts 5 / 2 / 36 / 48 / 15 / 698;
   - 85 cited hashes, all attached;
   - 128 cited paths, all covered;
   - 631 directory-manifest rows, all matching;
   - the checker at 36 / 36 / 0;
   - both archives extracted and re-hashed, 99 and 698 members;
   - 10 uploads, re-read from disk.
2. **Determinism.** A second run into a new folder writes byte-identical files.
3. **Fail-closed, tested.**
   - **A planted value.** A dummy `.env` value was appended to an attached calibration file and committed. The generator stops and writes nothing, naming only the path and the variable.
   - **Unit tests.** The tests cover every encoding of a value, key shapes outside saved pages, a short account number, archive members, unreadable table rows and the required `v1.json` hash.
4. **H-RES-109 is met.**
   - All bytes come from git objects at HEAD.
   - The archives are built with `core.autocrlf=false`, `core.eol=lf` and `--format=tar`, then extracted and re-hashed member by member.
   - The script refuses a dirty tree, and refuses to run unless it is the script committed at C.
   - The manifest does not list itself, and the header names C.
5. **The not-deposited table** renders H-RES-108 §2.4 in order, with every file's hash, including all 11 splice files. Items 14 to 16 are H-RES-108, 109 and 110.

## 2. Required: every ruling in `docs/ops/research_rulings/` is incorporated or listed

At C there are 59 files in `docs/ops/research_rulings/`. Of these, 47 are in §3.12 and 9 are on the list. Three are neither:

- `h_res_111_session_10_missed_slot_ruling_2026-12-18.md`
- `h_res_112_eod_occurrence_and_h_res_111_correction_2026-12-18.md`
- `h_res_113_correction_to_h_res_112_2026-12-18.md`

Nothing in the generator notices, because they are not cited by the five texts. Every ruling that lands before filing would slip through the same way.

1. **List them** under one item, with the reason: "Applies registered rules (H-RES-24 §3.2–3.6; slot-identity guard §3.2) to the session-10 occurrence of 2026-12-18, after the registered texts were frozen. Not incorporated; the facts are in the integrity ledger (section 5)."
2. **List H-RES-115, H-RES-116 and this ruling** under "Assembly of the deposit", as already ruled for H-RES-115 and H-RES-116.
3. **Add a standing check.** Every file under `docs/ops/research_rulings/` is either a §3.12 row or a not-deposited entry. Otherwise the generator stops. Registrations and amendments are already held to PRE's §3.11 table by the checker (36 rows, 36 files).

## 3. Required: evidence files are checked as written once

Of the 698 evidence files, only 81 are tied to a hash fixed in the generator or cited in the registered texts: the three page-capture MANIFESTs of 12-15 to 12-17 and the files they list. The other 617 have nothing outside the repository to anchor them. They include:

- all 529 files of the temperature-probe capture, which PRE §2 and the configuration table rely on;
- the calibration run (38 files);
- the 11-21 page captures.

Their own MANIFESTs make each directory internally consistent. They cannot catch a file edited together with its MANIFEST, or a directory re-captured over itself.

These are captures, and none should have changed since it landed. **Check 7:**

> `git log --format=%H --diff-filter=MDRT -- <the 13 evidence directories>` must print nothing.

That is: since landing, no file in section 6 has been modified, deleted, renamed or changed in type. The check runs on the full history, as on the filer's clone; a shallow clone is a stop. Any hit stops the generator and comes to Research with its commit. It is ruled on, not exempted in code. The same test runs on §3.12's 48 files only as information: their hashes are pinned by PRE, so a hit there cannot pass check 2.

## 4. Research's check on Sunday

1. **Rerun the generator** on the filed C, with the signed-off `v1.json` hash and the same `--generated-utc`. Every per-file row and the not-deposited table must be byte-identical to the filed manifest.
   - Research's `.env` holds none of the project's values. The secret scan is therefore Operations' run, with the `ALPACA_BASE_URL` assertion of H-RES-116.
   - The header's git-version line and the two archive rows depend on the local git version. For those, the generator's own extraction check stands.
2. **Compare with the lane verified on 12-17** (`6e589705d`). The comparison covers sections 1, 3, 4 and 6 and the four hash-fixed files of section 5 (the Gemini document, the checker, `prompts/v4.txt`, `replay_calls.csv`). The expected differences are none, apart from `v1.json`, the ledger, and any file named in a hub sign-off since.
3. **Check the manifest commit.** Its parent is C, it changes only `docs/DEPOSIT_MANIFEST.md`, and the committed bytes equal upload 8.
