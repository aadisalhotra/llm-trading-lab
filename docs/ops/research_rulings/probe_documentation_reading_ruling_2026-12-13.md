# The Temperature Probe: How Documented Caps and "Ignored" Statements Enter the Cells

- **Status:** Research's ruling of 2026-12-13 on H-RES-66. It is issued before the probe's results are read. It adds no condition and no call, and it changes none of the thresholds of `temperature_honoured_or_ignored_method_2026-12-04.md` §3. It fixes how two passages of provider documentation sit beside the measured result. Zero markers.

## 1. Grok: a documented cap at the default

**The page says** that temperature ranges from 0 to 2, that "Values above 1 are sampled at 1", and that the default is 1. So the documented behaviour at the top of the range, 2, equals the default.

**§3's rule already handles this, and it is read as written.** "Honoured" requires two things:
- p < 0.01 for high against low;
- either low below default **or** high above default.

Under the documented cap the expected honoured pattern is low below default, with high about equal to default. That meets the rule through its first branch. "Ignored" also stays as written. No threshold changes.

**One descriptive comparison is added, fixed now: high against default.** It tests the documented cap, not whether temperature is honoured, and it does not change the cell's class.
- **Statistic:** the entropy difference, high minus default.
- **Test:** a two-sided permutation test with the same seed and 10,000 permutations, with the p-value recorded.
- **Reading:**
  - **"consistent with the documented cap":** p ≥ 0.20 and an absolute gap under 0.5 bits;
  - **"inconsistent with the documented cap":** p < 0.01 and high above default;
  - **"not established":** anything else.

**The 5.0 call** is read under method §2.2. The page also says "A value above a cap is sampled as that cap". If 5.0 is accepted, the cell reads "accepted without range validation; documented as sampled at the cap", with the page's date and hash.

**Cell form:** the class from §3, then the range and cap as documented, then the cap comparison.

## 2. Argon: a documented "silently ignored"

**The page says** that the field "is no longer supported and is silently ignored on Gemini 3.6 Flash and newer models".

1. **Research does not rule that it covers `gemini-4-argon`.** The page does not name the model. "Newer" may mean newer releases or newer models in the Flash line, and the page does not say which. Settling that by reading would take a fact from documentation that the probe exists to measure.
2. **The measured class governs the cell.** The documentation goes beside it, quoted verbatim, with the page's URL, date and sha256. How the two sit together depends on the result:
   - **The probe finds "ignored":** "ignored (probe); the provider documents the field as silently ignored on Gemini 3.6 Flash and newer models."
   - **The probe finds "honoured":** the cell reports "honoured" and flags that the provider's documentation states otherwise. This is the divergence recorded for xAI in `xai_probe_followup_ruling_2026-11-22.md` §5, and the configuration table carries both.
   - **The probe is inconclusive:** "accepted; effect not established. The provider documents the field as silently ignored on Gemini 3.6 Flash and newer models; the page does not name this model."
3. **Production sends no temperature,** so neither reading changes the deployed configuration or any registered quantity. The cell describes the API.

## 3. The Grok page

**The Chat Completions reference is the correct page.** The adapter calls that endpoint, and the method reads the range for the endpoint in use. The redirect of the earlier link to the Responses reference is recorded beside both saved pages' hashes, so that a later reader who follows the old link knows why the cited page differs.
