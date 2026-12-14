# The Two Claude Identifiers — Which Reading Governs, and What Class C Means for Them

- **Artifact:** `docs/registrations/claude_pin_class_ruling.md` — governing text. Routes via the hub; nothing here pushes without sign-off. Zero markers.
- **Ruled:** 2026-11-18 (Research). Closes item 4 under "Found, not edited" in the consolidated deposit splice of 2026-11-17: `docs/METHODOLOGY.md` and `config/settings.json` say opposite things about `claude-sonnet-4-6` and `claude-opus-4-6`, and pin class C was defined on the config's reading.
- **Basis:** Anthropic's own documentation, retrieved 2026-11-18, quoted below. Operations saved both pages the same day (`docs/ops/anthropic_docs_2026-11-18/`) and checked the five quotations against the saved bytes; all five match. Repo text read at origin `294857a`.
- **Rev. 2, 2026-11-19.** Replaces `747d8ecf…` (7,157 B). Three changes. One quotation was attributed to `METHODOLOGY.md` and is Anthropic's; it is re-attributed (§2). A phrase citing a precedent that does not exist is dropped, and the saved copies are cited by path (§5). A restatement of class C that the first issue missed, in Tier 2's cohort rule, is corrected (§3). The ruling itself is unchanged.

## 1. The two statements

**`docs/METHODOLOGY.md:48`:** "For Anthropic's Claude 4.6-generation models the dateless generation ID is itself the canonical fixed snapshot and weights are never updated under an existing ID."

**`config/settings.json`, `models.claude._pin_status` and `models.claude_opus._pin_status`** (identical strings): "UNPINNED: Anthropic echoes the alias unchanged; current dated snapshot id unconfirmed. Resolve manually before pinning (a wrong id silently changes the running model)."

They cannot both be true. The first says the id is the snapshot. The second says the id is an alias with a dated snapshot behind it that nobody has found.

## 2. Ruled — `METHODOLOGY.md:48` governs; the config note is false

Anthropic, "Model IDs and versioning" (`https://platform.claude.com/docs/en/about-claude/models/model-ids-and-versions`), retrieved 2026-11-18:

> Starting with the Claude 4.6 generation, model IDs use a dateless format

> For the 4.6 generation and later, the dateless ID is the canonical model ID for that release. It maps to a single, fixed model snapshot. Anthropic does not update the weights or configuration of an existing model ID. When an updated version is available, it ships under a new model ID.

> A 4.6-generation ID such as `claude-sonnet-4-6` is not an alias. It is the snapshot.

Anthropic's models overview (`https://platform.claude.com/docs/en/models/overview`), same day: "Every Claude model ID is a pinned snapshot, including the dateless IDs used from the 4.6 generation on."

The config note is wrong on each of its three points:

1. **"UNPINNED".** Both ids are pinned, by the provider's own statement.
2. **"echoes the alias".** Neither id is an alias. The API returns the id sent because that id is the model's identifier.
3. **"current dated snapshot id unconfirmed. Resolve manually before pinning".** There is no dated id to resolve. The page lists dated ids only for models before the 4.6 generation. The instruction is the dangerous part: it tells a future maintainer to go and find a dated id and put it in the config, which is the silent model change the note warns about.

**The same page limits what the pin covers.** Anthropic's wording there: "Model weights are fixed for a given ID, but the serving infrastructure around the model can change over time." `METHODOLOGY.md` makes the same point in its own words, in the paragraph after the one quoted in §1. Nothing in this ruling changes that caveat.

## 3. Ruled — class C stays on both rows; the legend is corrected

The class letters describe the identifier's form: D is a dated id, C an undated canonical id, P a preview alias. Both Claude ids are undated, so C is the right letter and no table cell changes.

The legend's definition of C is the problem. It reads "with no dated snapshot id confirmed beneath it". That wording was written on the config's reading and implies a dated id may exist and has not been found. For the Claude ids none exists, and the provider documents the undated id as fixed. For `deepseek-v4-pro` the registered clause still describes what is known.

**Registered legend text for C** (replaces the C clause in `docs/PRE_REGISTRATION.md` and `docs/METHODOLOGY.md`; exact anchors in the companion splice file):

> C = the provider's canonical undated id, the most specific callable identifier (for the two Anthropic ids the provider documents that the undated id is itself a single fixed snapshot and not an alias, with no dated id beneath it — Anthropic, "Model IDs and versioning", retrieved 2026-11-18 — and for `deepseek-v4-pro` no dated snapshot id is confirmed beneath it); P = preview alias.

**A restatement the first issue missed.** Tier 2's cohort rule (T2.6, "Consequences, registered", item iii) restates the classes and says of the two Claude ids "dated snapshot ids beneath them unconfirmed, config `_pin_status`". That is the reading this ruling rejects, in a deposit document. It takes this text (anchors in the 2026-11-19 splice file):

> (iii) Identifier status: pin class D (dated immutable) for `gpt-5.4-2026-03-05` and `grok-4.20-0309-reasoning`; class C (canonical undated, most specific callable id) for `claude-sonnet-4-6` and `claude-opus-4-6`, each documented by the provider as a single fixed snapshot with no dated id beneath it (`docs/registrations/claude_pin_class_ruling.md`); class P (preview alias) for `gemini-3.1-pro-preview`; DeepSeek, exploratory-only, class C, with no dated snapshot id confirmed beneath it.

The provenance copy of that paragraph in `chain3_placeholder_resolutions.md` follows it in the same landing.

**Why not move the Claude rows to D.** D is defined by a date in the id, and these ids have none. Redefining D by assurance and not by form would touch six cells in three copies of the table and the machine-readable copy, four days before the deposit, to say what one legend sentence says. The legend carries the assurance; the letter carries the form.

**What a reader should take from the table after this.** Four of the five confirmatory identifiers are fixed snapshots by the provider's statement or by a date in the id: both Claude ids, GPT and Grok. One, Gemini, is a preview alias. Before this correction the legend let a reader count the two Claude arms as unresolved.

## 4. The config note — replacement text

Both strings are replaced. Nothing in code reads `_pin_status` (no reference in `src/` at `294857a`), so this alters no order and no model call: a config comment, no S1 cost. `data/dashboard.json` reproduces the note (`:8642`, `:8685`) and regenerates from the config, so the public dashboard data stops saying UNPINNED on its next build.

**`models.claude._pin_status`:**

> PINNED (class C). claude-sonnet-4-6 is Anthropic's canonical model id for this release, not an alias. Anthropic documents that 4.6-generation ids are dateless, that each maps to a single fixed snapshot, and that the weights and configuration of an existing id are not updated; no dated id exists to resolve. Do not replace this id with a dated form. Serving infrastructure can change under a fixed id (docs/METHODOLOGY.md, Pinned-Snapshot Guarantee). Source: https://platform.claude.com/docs/en/about-claude/models/model-ids-and-versions, retrieved 2026-11-18 (docs/registrations/claude_pin_class_ruling.md). Nothing in code reads this note.

**`models.claude_opus._pin_status`:** the same text with `claude-opus-4-6`.

## 5. Two things for Operations

1. **The two pages are saved** at `docs/ops/anthropic_docs_2026-11-18/` (Operations, 2026-11-18). The ruling rests on provider documentation that carries no last-updated date and can change; the saved copies keep the deposit's claim checkable.
2. **`v1.json`** regenerates from the prose under the precedence rule, so its legend follows the corrected one.

## Provenance

- 2026-11-14: R-1 defined pin classes D, C and P and placed both Claude ids in C, on the config's reading that a dated id might exist beneath them.
- 2026-11-17: building the consolidated splice, Research found that `METHODOLOGY.md` and the config contradict each other and listed it as needing a ruling.
- 2026-11-18: ruled from Anthropic's documentation. `METHODOLOGY.md:48` stands as written; the config note is replaced; class C stays on both rows and its legend clause is corrected.
- 2026-11-19: rev. 2. Operations checked the quotations against the saved pages: all five match; one was mis-attributed and is corrected, and a phrase citing a non-existent precedent is removed. Research found the Tier 2 restatement while preparing the Chain 3 re-issue.
