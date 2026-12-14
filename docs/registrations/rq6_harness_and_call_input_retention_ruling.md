# RQ6 — The Harness, the Shakeout Run, and Retaining What Each Model Call Was Sent

- **Artifact:** `docs/registrations/rq6_harness_and_call_input_retention_ruling.md` — governing text. Routes via the hub; nothing here pushes without sign-off. Zero markers.
- **Ruled:** 2026-11-19. §1 and the retention requirement of §2 are the hub's rulings. The storage design in §2 and the chart-image finding in §3 are Research's and need the hub's ratification.
- **Rev. 2, 2026-11-20.** Replaces `74821d28…` (8,407 B). §3 described the chart as 30 bars and the text block by its column labels. Both were wrong: every tick is given the current session's 30-minute bars only. §3 is corrected and now points to `market_data_window_ruling.md` for the finding. §2's image size is replaced by Operations' measurement, and the hub's ruling on it is recorded. Nothing else changes.
- **Rev. 3, 2026-11-21.** Replaces `29e20ed0…` (9,464 B). The hub decided on 2026-11-21 to restore daily history to the prompt frame (`market_data_window_ruling.md` §4). §3's description of the chart is put in the past tense for the session-only frame; §2 limits RQ6's eligible pool to the input frame registered for the confirmatory phase and notes that the image is re-measured. Nothing else changes.
- **Basis:** code and data at origin `294857a`; rev. 3 changes no code reference.

## 0. Three gaps between RQ6 as registered and what exists

RQ6 is registered as: re-send "the byte-identical logged prompt" of 30 logged decision points, ten times each, at the deployed configuration.

1. **The harness is not built.** `scripts/determinism_probe.py` runs each model at temperature 0 on a 5% sample of the universe. That is the design RQ6 replaced.
2. **No prompt is logged.** A decision row carries `prompt_version` and `data_inputs_hash`, and no prompt text. Nothing a model was sent can be re-sent.
3. **A call's input is more than its text.** The trading call to five arms carries a chart image (§3). It is not logged, and no row records whether it was sent.

## 1. The shakeout run (hub ruling)

**"One shakeout run in the validation month" becomes "one shakeout run before the first confirmatory-window run".** The harness cannot be built, and its inputs cannot exist, before the validation month ends.

**`scripts/determinism_probe.py` is not the registered harness.** Nothing it produces is RQ6 data. The registered harness must:

- take its contexts from the retained inputs of §2, and send each one unchanged, checking the sha256 of every text and image against the hash on the decision record before sending;
- call through the production adapters at the deployed configuration, with no temperature;
- make K = 10 calls per context in one time-clustered batch, off-cycle and off-peak, for the same M = 30 contexts for all six models;
- tag every call as an induced test, so it is excluded from production cost and from every behavioural series.

A context whose hashes do not match is not used; the next in the pre-drawn order replaces it, and the count is reported.

## 2. Call-input retention (hub ruling; design by Research)

**Ruled by the hub:** from the output-budget boundary, the full prompt text of every model call, screening and trading, is retained. It lands with Friday's logging commit. RQ6's sample window starts at that boundary.

**Design.**

1. **Where: a per-cycle file, not the decision row.** One file per cycle at `data/prompts/{YYYY-MM}/{cycle_id}.jsonl`, one line per model call, written in the same commit as that cycle's decision rows. Each line carries the cycle id, the model key, the stage (`screen` or `trade`), the prompt version, the system text and the user text exactly as passed to the adapter, the sha256 of each, and for each image its sha256 and byte length.
2. **What the decision row gains:** the sha256 of the trading call's system text and user text, the sha256 of the screening call's two texts, `image_count`, and the image's sha256 and byte length. The row is where the hash lives; the file is where the text lives.
3. **Why not in the row.** Every consumer reads the decision logs, and `data/trades/` is already 246 MB. Adding about 40 KB of prompt to each row would several times enlarge the files that every tick rewrites and every analysis loads. A per-cycle file is written once and never touched again. The hash on the row is also the test RQ6 needs: byte-identity is a hash comparison.
4. **Image bytes: on two tick slots per session** (hub ruling, 2026-11-20, on Operations' measurement). Operations rendered the chart for the 2026-11-19 15:33 ET tick: 81,874 bytes, 20 panels, 13 bars. Keeping every image is about 1.4 GB a year of data that does not compress, above the hub's limit of 0.5 GB. That size is of a session-only image. Operations re-measures on the daily frame, and the rotation stands unless the hub rules otherwise on the new figure. So:
   - the image's **hash and length** are recorded for every call;
   - the image's **bytes** are kept, at `data/prompts/{YYYY-MM}/images/{sha256}.png`, for every trading call on two tick slots per session. Number the session's scheduled intraday ticks 1 to 13. On the n-th session from the boundary, counting from 0, the slots are 1 + (n mod 13) and 1 + ((n + 6) mod 13). A slot that a short session does not reach keeps nothing.
   The rotation covers every tick position equally, is fixed in advance, and depends on nothing the models do. It costs about 0.2 GB a year.
5. **RQ6's eligible pool** is the decision points, from the boundary on and on the input frame registered for the confirmatory phase (`market_data_window_ruling.md` §7), at which every arm's trading-call input is retained in full: both texts for all six, and the image bytes for the arms that were sent one. With two slots a session the pool is about 126 ticks a quarter, from which 30 are drawn.
6. **The registered text defines the pool by what was retained**, so it would not change if the retention rule were later widened.

**RQ6 re-sends the trading call only.** The screening call chooses the shortlist the trading prompt is built from, so its variability is upstream of what RQ6 measures. Its prompts are retained for provenance.

**Class.** Logging. It alters no model input and no order, and uses no S1 budget. Two conditions: the file is written from the same objects that are passed to the adapter, so it cannot differ from what was sent; and a failure to write it does not stop the tick. The tick proceeds, the row carries `input_retention_failed: true`, and that decision point is not eligible.

## 3. The chart image — found while ruling §2

**As run.** `src/pipeline.py:379–397` builds the trading prompt with `include_chart_image=True` and passes the image to every arm configured `vision_capable`. Five arms are (`config/settings.json:73–78`); DeepSeek v4-pro is not. The image is one composite candlestick chart of the tickers in that model's prompt, drawn from the frame behind the text block. Until the daily-history boundary that was the current session's 30-minute bars: one bar at the first tick of the day, up to thirteen by the close. From the boundary it is daily bars, of which a panel shows the last 30 (`src/charts/chart_images.py:124`; `market_data_window_ruling.md` §1). The screening call carries no image.

**It is information, not only format.** The text block is computed from the same bars and gives each ticker's last price, three changes, a high, a low and a mean volume. The image shows those bars one by one, so the five arms that receive it see a path that the text does not state: within the session before the daily-history boundary, across 30 sessions after it. Before the boundary both the column headings and the prompt's sentence about the chart named longer windows than the data covered. That finding, the restoration and their handling are in `market_data_window_ruling.md`.

**No registered text mentions it.** `docs/METHODOLOGY.md` says all six models receive identical information. Research wrote the current form of that sentence on 2026-11-14, correcting the Grok claim, and called the result "unqualified". It was not checked against the call path.

**Consequences.**

1. **The five confirmatory arms are treated identically.** All five receive the image. No confirmatory comparison is affected.
2. **DeepSeek's information set is smaller.** It is the exploratory arm. Every pilot comparison of DeepSeek with the other five carries this caveat, and it joins the registered execution-environment and information differences for that arm.
3. **Whether an image was sent is unrecorded before the boundary.** A chart that fails to render is caught and the call goes ahead without it (`src/prompt_builder.py:833–835`). On such a tick the five arms would have had no image, and no decision row says so. From the boundary `image_count` is on every row.
4. **`data_inputs_hash` does not cover the image.** It hashes the market data the image is drawn from.

**What is not changed.** The image is part of the deployed configuration. Removing it, or sending it to DeepSeek, would be a treatment change and is not proposed.

## 4. Registered texts this changes

In the companion splice: the RQ6 Parameters line and §3.8 of `docs/PRE_REGISTRATION.md`, the "Identical information set" definition, the information-set paragraph of `docs/METHODOLOGY.md`, and one amendment-log row.

## 5. To confirm (conditional until computed)

1. Resolved 2026-11-20: Operations measured a production image at 81,874 bytes (§2).
2. When the chart image was first sent. Research's clone is shallow; Operations states the date from history, and the methodology sentence takes it.
3. Whether any pilot tick ran without its image. The run logs may show chart-render failures; the decision logs cannot.

## Provenance

- 2026-11-19: Research reported that the probe script is not the registered design. The hub ruled the shakeout amendment, found that no prompt is logged, and ruled retention from the output-budget boundary, leaving the storage form to Research. Reading the call path to design it, Research found the chart image.
- 2026-11-20 (rev. 2): Operations' render showed thirteen bars, not thirty. The hub traced it to the one-session fetch, ruled disclosure without change, and ruled that the two-slot rotation stands on the measured size. §3 corrected.
- 2026-11-21 (rev. 3): the hub decided to restore daily history. §3 put in the past tense for the session-only frame; the eligible pool limited to the confirmatory input frame; the image size to be re-measured.
