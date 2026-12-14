# How `v1.json` Is Bound to the Deposit — by the Deposit Manifest

- **Artifact:** `docs/registrations/v1_json_binding_ruling.md` — governing text. Routes via the hub; nothing here pushes without sign-off. Zero markers.
- **Ruled:** 2026-11-18 (hub). Recorded by Research the same day.

## The ruling

`v1.json`'s sha256 is cited in the deposit manifest, `docs/DEPOSIT_MANIFEST.md`, and not in the pre-registration's prose. The manifest lists the sha256 of every deposited file and is built at the freeze.

## Why

`v1.json` is generated from the prose. A hash of `v1.json` written into the prose would change the prose, which would change `v1.json`, which would change the hash. The citation cannot be made from inside the document it depends on. The manifest sits outside both and can cite both.

## What it replaces, and what stands

Research's ruling of 2026-11-14 on `v1.json` (deposit package R-1b, §5) had four parts. This ruling replaces the fourth only.

1. **Stands.** `v1.json` is regenerated from the final registered texts before the deposit and refreezes at the deposit commit.
2. **Stands.** The prose registration governs: `docs/PRE_REGISTRATION.md` and the Tier texts it incorporates. `v1.json` is its machine-readable derivation. A conflict resolves to the prose, and the prose is corrected only if the conflict exposes an error in it, by ruling.
3. **Stands.** `v1.json` carries no value that is absent from the prose. A parameter present only in the JSON is a registration gap.
4. **Replaced.** The fourth part required the prose to cite `v1.json`'s sha256. The manifest carries it instead.

## One sentence in the pre-registration

`docs/PRE_REGISTRATION.md` §3.11 points to the manifest by path. It states no hash of `v1.json`, so nothing is circular.

## Provenance

- 2026-11-14: Research ruled the precedence of prose over `v1.json` and required the prose to cite the JSON's hash.
- 2026-11-18: Research noted, in the splice file dated 2026-11-19, that the citation was absent and could not be added before `v1.json` was generated. The hub ruled that the manifest carries it.
