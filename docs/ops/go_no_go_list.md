# Go/No-Go List — Items Owed Before or During Phase B

- **Status:** Operations' working list, opened 2026-12-10 on hub H-OPS-96 item 3, H-OPS-97 item 3 and H-OPS-98, and committed on H-OPS-100 item 1 and H-OPS-104. Each item names its source, its deadline and what closes it. An item closes only when its closing check has been run against the system, not against a script's own report (CLAUDE.md rule 9). Research rules on anything that changes a registered parameter. This list only tracks.
- **Phase B first session:** 2027-01-04 (`config/settings.json` → `phase_b_start_date`).

| # | Item | Deadline | State |
|--:|---|---|---|
| 1 | Dashboard build inside the trading tick | Before Phase B; sooner only if a measured total exceeds 270 s | Open: to be weighed |
| 2 | Phase B SPY total return, pay-date reinvestment | Before SPY's first Phase B ex-dividend date, about 2027-03-19 | Open: labelled, not built |
| 3 | Live account settings read back | Before 2027-01-04 | Open |
| 4 | cron-job.org expiry, both jobs | 2027-04-14 | Open |
| 5 | Venue fees modelled or reconciled | Before the cumulative drift can reach the $1.00 tolerance in Phase B (projected March 2027) | Open: design next week |
| 6 | Every live book decided at the first live slot | 2027-01-04, after the 09:30 ET slot | Open |

## 1. The dashboard build runs inside the trading tick

**What.** The end of each tick rebuilds `data/dashboard.json` (`src/dashboard/build_data.py`) before the commit. The rebuild makes its own yfinance downloads (the ticker tape and the market brief). At 2026-12-08 13:30 ET (run 48131026625, cycle `20261208T183510Z`) that step took 71 s of the tick's 79.7 s Q1. With P, it turned a measured total of 210.5 s into a counted 278.5 s against the 210.0 s threshold (`h_res_47_overhead_exceedance_ruling_2026-12-08.md`). The run's log attributes the excess to the market-data fetch.

**Options to weigh.**
- Build the dashboard after the tick's commit and push, outside the overhead D is built on.
- Reuse the prices the tick already fetched, so the build makes no download of its own.

**Deadline.** Before Phase B. Not this month, unless a validated tick's measured total exceeds 270.0 s (H-RES-47 §2 item 3). In that case it goes to the hub that night.

**Closes when.** The chosen change has landed, and a session's daily report shows Q1 without the dashboard's downloads in it.

## 2. Phase B's SPY is total return with pay-date reinvestment

**What.** Phase A's SPY benchmark is price-only. Phase B's registered benchmark is SPY total return, with dividends reinvested on the pay date (`dashboard_lane_scope_ruling_2026-12-09.md` §2 item 2). The dashboard lane (landed on main in ecaf524dd, 2026-12-10) labels every SPY row and line with its basis. Until the total-return series is built, the 2027-01-04 epoch's SPY reads "price only; the registered benchmark is total return".

**Deadline.** Before SPY's first ex-dividend date inside Phase B, about 2027-03-19. That keeps the public line and the paper's benchmark from ever differing in substance. Before that date the two series are identical, because no dividend has gone ex.

**Closes when.** The total-return series is built from a recorded dividend source (ex-date, pay date, amount). The 2027-01-04 epoch's SPY row and line switch to it, and the label changes with them. A test reproduces one reinvestment by hand.

## 3. The live account's settings are read back before 2027-01-04

**What.** Before the first live session, read the live account's settings back from the venue itself, not from the set-up step's own echo (rule 9). The read-back covers the fields the paper account's records carry:
- `fractional_trading`
- `shorting_enabled` and `no_shorting`
- `multiplier` and `max_margin_multiplier`
- `options_trading_level`, `options_approved_level` and `max_options_trading_level`

Each must match what is registered for Phase B. The venue pin for the live mode must also be set and must match (`src/execution/account_pin.py`; on paper the pinned account is checked before any book runs).

**Deadline.** Before the open of 2027-01-04.

**How.** Actions, "Live account check", run by hand on `main` after the PI has set `ALPACA_LIVE_KEY`, `ALPACA_LIVE_SECRET` and `VENUE_ACCOUNT_LIVE` (`scripts/live_account_check.py`; it only reads). Its choices are the Go record's: a book or "excluded" for each arm (at least three books), and the idle cash. **It is run on 2027-01-03 and again before 09:00 ET on 2027-01-04** (hub H-OPS-248), because the first live run stops if the cash is off by one cent. The first live run makes the same checks again before any order (`src/execution/live_baseline.py`). The account must hold exactly $10,500.00: $2,000 a live book, the $500 reserve, and $2,000 idle for each arm left out. The Go record states the idle cash. For an arm the account was never funded for, both the idle cash and the total are $2,000 lower (H-RES-151).

**First read-back, 2026-12-26.** The PI set the three secrets and ran the check on `main` with the default five books and idle cash 0.00. Every blocking field matched, including cash 10500, `multiplier` 1, `shorting_enabled` false, `no_shorting` true, 0 positions and 0 open orders. One noted difference: `account.options_trading_level` is None, registered 0. `options_approved_level` and `max_options_trading_level` are also null. The hub accepted null as no options approval (H-OPS-262), and the PI confirmed it in the live dashboard the same day: Options "Disabled", Shorting Enabled off, Fractional Trading on, Trades Suspended off. **From now on the check is expected to exit 1 with exactly that one line; any other line is a real problem and goes to the hub.** The item stays open until the 2027-01-03 and 2027-01-04 rechecks.

**Reading the rechecks.** Read the printed lines, not the red mark: the run shows as failed even when all is well. Under `DIFFERS:` there must be exactly `- account.options_trading_level is None, registered 0`. "ALL MATCH" is also a change and goes to the hub. The check prints `options_approved_level` and `max_options_trading_level` but doesn't compare them, so confirm by eye that both still read `null`.

**Closes when.** The read-back is recorded with each field's value and the registered value it was checked against, and the pin check has passed against the live account.

## 4. cron-job.org expiry on both jobs: 2027-04-14

**What.** Two external triggers are set up by the PI at cron-job.org:
- **The market-open kick:** `repository_dispatch` `market-open-kick` at 09:00 ET, which starts the day's chain (`.github/workflows/intraday.yml`).
- **The slot check:** `repository_dispatch` `slot-check` at :20 and :50 ET, which pages on a slot with no decision record (`.github/workflows/slot_watch.yml`).

Both expire on 2027-04-14. If they lapse:
- the first tick falls back to GitHub's own cron, which has run 10 to 20 minutes late;
- an external page for a missed slot stops, and that page is the one that works when the chain itself has stopped (2026-12-03).

**Deadline.** Renewed before 2027-04-14. Set a reminder at least a week ahead.

**Closes when.** cron-job.org shows a new expiry for both jobs, and the next session's market-open run and a slot-check run are seen arriving by `repository_dispatch` (Actions run list, `event` = `repository_dispatch`).

## 5. Venue fees are modelled or reconciled before the drift can reach the tolerance

**What.** Fees are modelled or reconciled before the cumulative drift can reach the $1.00 tolerance in Phase B.

The internal books model no fees: `Portfolio.buy`/`sell` move cash by shares × fill price only (`src/execution/reconciliation.py`). They also carry each order's exact amount, while the venue settles its cash rounded half-up to the cent. Level 2's cash difference therefore only grows. At the 2026-12-10 close it was −$0.064, made up of three terms:
- +$0.010: the handover baseline (89,999.99 registered against 90,000.00 at the venue). This is a registration error, restated to 90,000.00 in the ledger under the principles' §4 (`operational_events.2026-12[unallocated_cash_baseline_restatement]`). `config/settings.json` still reads 89,999.99 until a code lane changes it, and until then level 2 carries the cent;
- −$0.060: the venue's posted fees, CAT $0.01 and REG $0.01 per trading day for 12-07 to 12-09, each posted the following night;
- −$0.014: cent rounding over 35 orders.

At the 2026-12-11 close it was −$0.086. From +$0.007 at the 12-07 close that is about **−$0.023 per session**. At that rate the drift reaches the $1.00 cash tolerance (`reconciliation.cash_tolerance_usd`) in about 40 sessions. `h_res_53_rulings_2026-12-10.md` §3 puts it at roughly 45 sessions, about mid-February 2027, counting on from December without a reset. The live account starts a new baseline on 2027-01-04, and from there the same rate crosses $1.00 around **early March 2027**. Either way it is inside Phase B, and it comes sooner if the books' own sells add REG and TAF fees above the $0.01 floors. On paper the account ends at about −$0.40 on 12-31.

**Design.** It must meet `fee_modelling_principles_2026-12-10.md` (sha256 d8438d39e1b31ae70b93c1fcc1a8d2e8a93a94b5411c4392fc342ec2b7f31a12, 3,907 B, in `docs/ops/research_rulings/`):
- **Posted fees, not estimates (§1).** Fees enter the books from the venue's own fee activities, at the amounts posted. A rate table values a book only provisionally, between the order and the overnight posting. The posted amount then replaces it, and the replacement is logged. A design built on fixed rates does not meet the ruling.
- **Allocation (§2).**
  - A fee posted against an identifiable order goes in full to the book that placed it.
  - A fee posted as an account-level aggregate is split across the books whose orders created it, by each book's share of that fee's own base on the day: sale notional for REG, shares sold for TAF, executed shares for CAT.
  - A cent left over after rounding goes to the book with the largest share, with ties broken in the barrier's rotation order.
  - Fees the barrier probe causes go to the probe's administrative cash, never to a book.
  - No fee is split by equal shares or by capital.
- **Cent rounding (§3).** Each book's cash is rounded half-up to the cent per order, as the venue settles. A test reproduces the −$0.014 of 12-07 to 12-10 book by book.
- **Reporting (§5).**
  - Gross and net P&L for every live book.
  - Fees on their own line in the cost tracker, beside API costs.
  - Paper books (DeepSeek and the December fallbacks) get no venue fees, and the difference is disclosed wherever paper and venue books share a report.
  - Whether the estimands use gross or net returns is for the deposit text, or for Research at the freeze.
- **Before it lands (§6).**
  - A replay from 12-07, using the activity record, agrees with the venue's allocation within one cent per book. The account total is exact after §4's restatement.
  - The design lands outside market hours, staged-and-halt. It is recorded as a book-keeping regime event, not an executor-class one.
  - The tolerance stays at $1.00. Any drift that persists for three sessions in a row goes to the hub, even inside the tolerance.

Research rules on the design before anything is built.

**Deadline.** Landed before the Go/No-Go.

**Closes when.** The design is ruled and landed, the replay from 12-07 meets the principles' tolerances, and a Phase B-shaped reconciliation shows no cumulative drift from fees or rounding.

## 6. Every live book decided at the first live slot

**What.** After the 09:30 ET slot of 2027-01-04, confirm for every book in the Go record's `cohort` (hub H-OPS-260 item 3):
- its decision log on `main` (`data/trades/<book>_2027-01.jsonl`) has a decision record for the slot `2027-01-04T09:30`, with `execution_mode` `live` and `api_success` true;
- it has no withheld row for that slot (`record_class` `ADMINISTRATIVE`, with an `admin_class` that begins `TICK_WITHHELD_`).

**Do not rely on the number of alerts.** With (V) enforcing, one CRITICAL can cover several withheld books.

**Deadline.** 2027-01-04, once the tick is on `main`. The result goes to the hub at once if any book fails either check.

**Closes when.** Both checks are read from the committed decision logs and hold for every live book.
