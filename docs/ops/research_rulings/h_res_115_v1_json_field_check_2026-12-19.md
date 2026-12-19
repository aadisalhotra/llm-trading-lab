# H-RES-115 — Field Check of the `v1.json` Patch

- **Status:** Research's field check of 2026-12-19 on H-RES-115, against `v1_json_values_ruling_2026-12-16.md` (`e59c1811…`). It rules on the two flagged fields and the four choices, and adds two fields. Zero markers.
- **Checked:**
  - branch `review/v1json-2026-12-19` at `be4b735ea`, parent `eb6e3edbc` (main);
  - `data/pre_registration/v1.json` `034dc4dc37ed22d446f576ff2f73aec2b5d71ee9033a0b9070176bbf58550b4a`, 52,427 B;
  - prose `docs/PRE_REGISTRATION.md` `4b6f027f…` (as on main).

## 1. What was checked, and the result

1. **Reproduction.** `v1json_from_prose.py --write` was run on the parent's tree with main's `v1.json` (`925a2741…`). It writes `v1.json` and `field_check.md` byte-identical to the branch (`034dc4dc…`; `d8810cca…`). The file parses.
2. **Replaced and added fields, checked independently of the script's anchors.** Every string value in the 25 replaced and 5 added fields was searched for in the prose, normalised only for links, emphasis and code marks.
   - 299 of 337 strings are found verbatim.
   - The other 38 are keys, units and source labels; the six literals the ruling fixes; RQ4's alternative, with the ruling's word "profitability" (§2(d)); and the two log paths (§2(e)).
   - No prose-bearing string differs from the prose.
3. **Ruling items.**
   - **§1.1** the eleven models: keys, identifiers and roles as tabled, checked against `config/settings.json`.
   - **§1.2** the RQ6 table: 8 columns, 11 rows, and the Phase A as-run table as its own field (6 rows).
   - **§1.3** `amendments`: 17 of 17 dated rows, in the prose's order.
   - **§1.4.1** `portfolio_rules`: nine entries covering every sentence of the four bullets. The halt's value is 0.7 of the running peak, which is the prose's "at or below 70%", with `DRAWDOWN_HALT`.
   - **§1.4.2** `news_coverage`: cutoff 60, 19 names, BRK-B, and the +0.00 presentation.
   - **§1.4.3** `eligible_pool`.
   - **Part B (a)–(f), B69 and §4** (`n_trials` 7 with the rule's text).
4. **The 145 unchanged leaves were read against their prose.** They restate it without adding to it.
   - B120 holds: the field's "daily-std * sqrt(252)" is the first clause of §3.1's method as now stated.
   - RQ4's `decision_rule` omits the prose's last sentence, "Loadings are reported per regime where data allow". That is an omission in a paraphrase and is accepted.
   - The exceptions are the two fields the hub flagged (§2), and §3.7's Reasoning row (§3.2).

## 2. The two flagged fields

1. **`status`:** the prose header's text, verbatim: "First committed 2026-05-19; frozen for deposit on 2026-12-20". This follows Part A.
2. **`phases.paper.capital_usd`:** the Phases table's Capital cell for Phase A, verbatim and read by script. **No typed structure.** A typed structure would be a second, hand-written wording of the epochs, which is exactly the drift Part A exists to prevent. Under §1, a field that is a number takes the prose's literal. Here the prose has no single literal, so the field takes the prose's text. `phases.live.capital_usd` stays 2000, which is the prose's literal.

## 3. The four choices

1. **The identity_event pointer: accepted.** The script replaces the one substring "(Identity event, below)" with "(pre-registration §3.10, Identity event)" and asserts it occurs exactly once. `field_check.md` records this as a resolved cross-reference, like the stripped links, not as a change of wording. It points to §3.10's paragraph "Identity event, gemini-4-argon".
2. **RQ6 `metric_primary`, the full prose metric:** agreed.
3. **Code marks stripped:** agreed.
4. **Agreed for RQ1's shared-inputs limit, which is an interpretation limit and not a definition. Not agreed for the other two:**
   - **§3.7 Reasoning row.** `locked_definitions` mirrors §3.7's table row by row. With Part 1's Reasoning row it holds five of six, which tells a machine reader there are five locked definitions. Part A's method covers it: add `methodological_commitments.locked_definitions.reasoning`, the row's text verbatim, read by script like `decision_unit`.
   - **§3.12 in `disclosures_ref`.** The field exists to name the prose that governs but is not mirrored (§1.4.4). §3.12's incorporated rulings are such prose. The manifest attaches their files, but it does not tell a reader of `v1.json` that the section exists. Add a fourth entry, generated like the other three from the §3.12 heading.

## 4. Expected diff, and the re-check

Against `034dc4dc…`, the new file differs in exactly five places:
- `status` (replaced);
- `phases.paper.capital_usd` (replaced);
- `experiment.models[4].identity_event` (one substring);
- `methodological_commitments.locked_definitions.reasoning` (added);
- `disclosures_ref[3]` (added).

Every other field stays deep-equal. The counts become 27 replaced and 6 added, or 28 and 6 if the pointer is counted as a replacement.

Research re-checks the new commit as soon as it is pushed, on the same evening:
- by reproduction;
- by a deep diff against `034dc4dc…`;
- by the verbatim search.

The `v1.json` hash given to the manifest generator is the re-checked file's. It is not `034dc4dc…`.
