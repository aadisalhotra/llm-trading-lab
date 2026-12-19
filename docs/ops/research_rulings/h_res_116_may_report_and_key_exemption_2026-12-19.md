# H-RES-116 — The May Report PDF, the Key-Check Exemption, and a Correction to H-RES-108

- **Status:** Research's ruling of 2026-12-19 on H-RES-116, with a dated correction to `h_res_108_manifest_and_cohort_options_2026-12-17.md` (`4e1a1140…`). That file is not edited. Zero markers.

## 1. `reports/monthly/2026-05/May_2026_Monthly_Report_rev2.pdf`: listed, not attached

Tier 1 cites it twice, in T1.2. Both times it names the re-rendered artifact of the SPY-anchor erratum (8.0 bp). That defect motivated the registered convention that the persisted series is canonical. The PDF is historical evidence of a past correction. It does not define or bind anything, which is the role of the May `data_layer.json` beside it.

It goes on §2.4 item 11, beside `reports/monthly/2026-05/data_layer.json`, with the same reason and its hash from the tree. Operations' suggestion is adopted.

## 2. The `ALPACA_BASE_URL` exemption: accepted, with one assertion

The venue's endpoint is public, so exempting it is correct. An exemption by variable name, though, would also cover a secret stored under that name by mistake. The generator therefore asserts that the exempted value:

- is an `https` URL;
- has a host ending in `alpaca.markets`;
- has no userinfo and no query string.

It stops if any of these fails. The exemption, and the assertion's result, are printed and stated in the header as you describe. No other name is exempted without a ruling.

## 3. Correction to H-RES-108 §2.3(5)

H-RES-108 §2.3(5) said that on the lane "the only unclassified path was `docs/MODEL_CHANGELOG.md`". That was incomplete.

Research's prototype matched only paths ending in `md`, `json`, `py`, `csv`, `txt`, `jsonl`, `yml` or `yaml`. It never tested the rev2 PDF. Operations' generator matches every extension and found it. The sentence is replaced by:

> On the lane, the unclassified paths were `docs/MODEL_CHANGELOG.md` and `reports/monthly/2026-05/May_2026_Monthly_Report_rev2.pdf`; both are listed in §2.4 item 11.

A re-run of the prototype on the lane with every extension finds no other path. The bare `.html` names in PRE §3.10 are page files that resolve by name into the attached page-capture directories, and the dotted names (`models.gpt.model` and the like) are configuration keys, not paths. The check is the generator's, and it stands as specified.

## 4. Listing

H-RES-115 and this ruling go on §2.4 under "Assembly of the deposit", with their hashes from the tree.
