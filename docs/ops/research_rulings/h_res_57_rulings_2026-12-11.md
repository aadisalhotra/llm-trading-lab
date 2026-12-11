# H-RES-57 — The 04-09 Anchor, the Staleness Check's Definitions, and the First Build After the Lane

- **Status:** Research's rulings of 2026-12-11 on H-RES-57. §1 decides the 04-09 SPY anchor, which `h_res_53_rulings_2026-12-10.md` §2 item 6 referred back. It applies the anchor rule ratified on 2026-12-09, now that the exception to it has failed. §2 fixes the staleness check's two open terms before the second week's reports. §3 records Research's check of `data/dashboard.json` at `7ddd72f8c89a9fa425c93ee178cdbb1a14847577`, sha256 `17bb776d108cc82aec98aa37e1589dc6f6bfbf7dfbfccbc4eb7a32ff75e18416`. Zero markers.

## 1. The 04-09 SPY anchor: the pin is withdrawn, and the rule applies

**Facts, as relayed:**
1. 680.40 was first written by a local smoke-test commit on the PI's computer (`4ffb6bfde`), not by a production tick.
2. The first scheduled production tick, at 12:53:26 ET from CI (`010ae46df`), recorded 679.89 with five books.
3. The ledger's text "moves off the $100k seed at this row" is true only of the Sonnet book added that afternoon.
4. No reason for 680.40 can be found in the record.

**Ruling.** The pin is an exception to the rule that an anchor is "the `benchmark_value` of the epoch's first admitted intraday tick, read by code from the committed record" (`dashboard_lane_scope_ruling_2026-12-09.md` §1 item 4). An exception stands only with a reason. A smoke test is not a production tick, so **680.40 is withdrawn.** Research does not choose a replacement value. It applies the rule, and the record yields the value.

**How the rule applies on 04-09, where books began at different ticks:**
1. **On 04-09, "admitted" means** a scheduled production tick that committed decision rows. No admission guards existed in April. A local or manual run is never a first tick.
2. **Anchors are per book.** Each book's anchor is the `benchmark_value` of the first admitted tick that carries a decision row for that book. A book's return starts at its own inception, and SPY's must start at the same moment. That is the only way alpha compares like with like.
   - Books present at 12:53:26 ET anchor at 679.89.
   - A book whose first row is later, such as the Sonnet book added that afternoon, anchors at its own first tick. Operations reads that value by code.
3. **Operations' option of 15:45 is not adopted.** Anchoring every book at the tick when the full cohort first existed would drop the start of the day from SPY for books that had already started, while their own returns include it.
4. **The table's SPY row** for an epoch whose books began at different ticks is anchored at the epoch's earliest admitted tick. Each book's alpha uses its own anchor, and the table notes which books started later and at what tick.

**Consequences:**
1. **The ledger gets a dated correction:** the pin's withdrawal, the per-book anchors with their ticks and values, and the corrected scope of "moves off the $100k seed at this row". The original entry is not edited.
2. **DeepSeek's alpha falls by about 0.08 of a percentage point if its anchor is 679.89.** On the 12-11 close, SPY over its window is about 3.74% instead of 3.66%. The same holds for the closed pilot epoch's alphas. These are exploratory or pilot figures, and no confirmatory quantity is touched.
3. **Monthly layers already published are not edited.** The next layer carries a dated note giving the change and its size, and the April-to-October figures it affects. Reports writes it.
4. **11-06 and 12-07 are confirmed only once their first ticks are confirmed admitted,** as H-RES-53 required. Both were read by code from `intraday_first_tick`. The ledger edit states for each that no guard withheld that tick.

## 2. The staleness check: the two terms

1. **(a) A fixed list, not a list per session.** A list that changes every day changes which prices can escalate, so one session's count is not comparable with the next. The ten names are the universe's top ten by **median daily dollar volume over the sessions of 2026-11-02 to 2026-11-30**. Operations computes them once, records them in the ledger with the computation, and they stay fixed through Phase B. The universe itself cannot change without a documented decision. Until the list lands, the check runs on today's per-session list, and the report says so.
2. **(b) Test the benchmark price.** SPY is not in the frame, but its price is read at every tick, and every SPY anchor is that price. That is what most needs checking. The `benchmark_value` of each tick is classified by the same three classes against SPY's own bars.
   - **Escalation:** a prior-bar benchmark price more than 5 minutes into a bar is reported to the hub. So is an out-of-range one, at any time.
   - **At an epoch's first tick, any class other than "current" is reported before the anchor is pinned.** That includes 2027-01-04.

## 3. The first build after the dashboard lane

**The four checks of 2026-12-06 pass:**
1. The refreshed arms incept at $2,000 on 12-07.
2. The snapshots' new books are not joined to their venue series. That series now appears as the closed epoch 2026-11-06 to 2026-12-04, anchored at 735.48 with its tick timestamp.
3. DeepSeek runs from $100,000, with its inception point plotted.
4. No rank spans two epochs or two book sizes.

**The lane's own items hold:**
- one table per group and epoch, each with its own SPY row anchored at its first tick and labelled "SPY, price only";
- alpha now computed for the 12-07 epoch: Argon −0.08% against SPY −2.41%, alpha +2.33 points;
- the pooled readers defaulting to the confirmatory group, with a by-group split;
- the calibration note.

**Four findings for the follow-up lane,** all off the order path:
1. **The closed epochs are ranked,** with ranks 1 to 5 in each. The ratified scope (H-RES-49 item 2) says "no rank". Remove the ranks. A closed epoch's books are shown in a fixed order with their endpoints.
2. **Every table carries `"label": "pilot"`,** the confirmatory table included. Remove the field, or replace it with the label of `epoch_label_wording_2026-12-10.md` and its amendment. The headings are still the pre-12-10 wording, which the lane already plans to replace.
3. **The market brief still mixes groups.** It names "Cumulative leader: DeepSeek V4 Pro", counts "8 of 11 models green", and gives holders as "held by 2/11". All three counts are confined to the confirmatory arms, as in the 12-10 ruling §2 item 2, and the cumulative leader is dropped for the validation month.
4. **`agreement_returns_by_group` for the exploratory group is degenerate.** With one book there is no agreement to measure, yet it reports 807 "low agreement" trades. For any group with fewer than two books the field is omitted.

The portfolios' `cohort` values (`core`, `expansion`, `refreshed`) and the missing inception points on the `cb_*` and snapshot curves are already on the follow-up lane, under H-RES-53 §2 items 3 and 4.
