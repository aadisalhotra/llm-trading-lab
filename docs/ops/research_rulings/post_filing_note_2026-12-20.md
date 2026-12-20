# Post-Filing Note — the OSF Registration of 2026-12-20

- **Status:** Research's dated note of 2026-12-20, for commit with the rulings held during the freeze. It records how the deposit was filed and why its upload set differs from the planned one. It changes no registered text and no byte of the deposit. Zero markers.
- **Source of the OSF facts:** the hub's H-RES-125 and the project's filing record. Research could not read the registration page itself, because it renders only in a browser. Every hash below was produced or reproduced by Research from git objects at C.

## 1. The registration

| | |
|---|---|
| Address | https://osf.io/kx9n5 |
| DOI | 10.17605/OSF.IO/KX9N5 |
| Registered | 2026-12-20, 17:03 ET |
| Template | Open-Ended Registration, OSF Registries |
| License | MIT, 2026, Aadi Salhotra |
| Author and PI | Aadi Salhotra, sole author |
| Filing account | the PI's father's OSF account, which OSF requires to be an adult's. It is the visible contributor, and the Description states that he is not an author. The PI did not operate the account. |
| Source commit C | `0533e72addba07ce30bc9f19d35f04bf4e8be422` |
| Manifest commit | `f676306daad894390f44a88aaddeae4af387eb23`. Its only parent is C, and it adds only `docs/DEPOSIT_MANIFEST.md` |
| Data-existence answer | "Data does not yet exist". Confirmatory analyses use only Phase B live data from 2027-01-04. The Summary discloses the Phase A pilot data, including the December validation sessions of the confirmatory arms, as observed, analysed, publicly reported and design-informing, and as exploratory only. |

## 2. The five uploads

| File | Bytes | sha256 |
|---|--:|---|
| `PRE_REGISTRATION.md` | 114,035 | `4b6f027fa5d8d405ed34224dee0e2728872b8b9ecb7f89b4c750b36d70fb40b5` |
| `DEPOSIT_MANIFEST.md` | 142,639 | `44b1e9c91a31f5a6da941e222c1cfce67078a4d2bb5d4252ce2be10be2dd926d` |
| `deposit_texts.tar` | 256,000 | `914ce65366167e8a780b9581a2e6568792e15161ab532c568dc4edcb397ae0ac` |
| `deposit_registrations_and_rulings.tar` | 1,699,840 | `6272c0cd59185b716703491f8aa7295700dc10ec0585aea5b6b1c6aca9c6f241` |
| `deposit_evidence.tar` | 37,048,320 | `5607cd8cf8098df33ff5bc38ed6c5f08b419820795fca25e5bda8eaaa6555aee` |

**`deposit_texts.tar` holds six members,** named by repository path. Each matches its row in the manifest:

- `docs/METHODOLOGY.md`
- `docs/RQ5-RQ6-specification.md`
- `docs/prereg/tier1_novel_sections.md`
- `docs/prereg/tier2_novel_sections.md`
- `data/pre_registration/prompt_golden_reference_v4.json`
- `data/pre_registration/v1.json`

It was built from C like the other two archives:

`git -c core.autocrlf=false -c core.eol=lf archive --format=tar 0533e72ad -- <the six paths>`

Research, the hub and Operations built it independently and got identical hashes. The other two archives are byte-identical to those Research built at C.

## 3. Why five uploads, not ten

`h_res_109_upload_set_conditions_2026-12-17.md` planned ten uploads: seven single files, the manifest, and two archives. At filing, OSF no longer allowed new projects (from 2026-11-16, as relayed). A registration made without a project has one upload field, which takes at most five files.

The seven planned single uploads therefore went up as `PRE_REGISTRATION.md` alone, plus the other six in `deposit_texts.tar` (ruled in chat on H-RES-124).

- **The manifest is unchanged.** Its "Upload set" section ("Ten files are uploaded") describes the planned set. Its 804 per-file rows, its not-deposited table and its two archive rows are unaffected.
- **Every deposited file remains checkable against its own row,** whether it was uploaded alone or extracted from an archive.
- **The OSF Summary states all of this:** the bundling, the reason for it, the new archive's bytes and sha256, and the manifest's commit, sha256 and size.

## 4. From here

- The methodology is locked as filed.
- Any change to a registered text goes in the amendment log of `docs/PRE_REGISTRATION.md` §5, dated and with its reason, and is recorded on OSF against this registration by whatever means OSF then offers.
- Rulings written after C are not part of the deposit, including those committed with this note.
