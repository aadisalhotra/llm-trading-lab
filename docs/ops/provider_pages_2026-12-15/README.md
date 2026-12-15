# Provider Lifecycle Pages — 2026-12-15

The first entry of the daily lifecycle monitor (`google_arm_identity_event_rulings_2026-12-15.md` §6; hub H-OPS-136 item 2, H-OPS-138). 26 pages, fetched by hand between 22:55:26Z and 22:56:57Z, saved byte for byte.

- **`MANIFEST.json`** (sha256 `351afbf89f7143d83433592f204817ea73dd9be6d8650fe0812308c317c1306b`): each page's URL, the address it was served from, its size, sha256 and fetch time.
- **What was found:** of the eleven cohort identifiers, only `gemini-4-argon` has a deprecation or retirement notice. Ledger entry: `operational_events.2026-12[google_argon_routed_to_carbon_2026_12_15]`.
- **Key check before commit** (`scripts/check_saved_pages_for_keys.py`): no value from `.env` occurs in any file. The 18 key-shaped strings are Google's own front-end keys, two in each of its nine pages.
- **Where Google's text is:** Google's pages carry their body inside the page's script data, so a plain tag strip shows only the title.
