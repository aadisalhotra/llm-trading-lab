# Monitoring — liveness dead-man's-switch

## What this is

The intraday pipeline pings an **external watchdog** every time a decision tick
lands. If the watchdog stops hearing pings during market hours, *it* alerts —
over its own infrastructure, independent of this pipeline, GitHub Actions, and
the Gmail alerter.

This exists because of the 2026-05-26 outage: the self-chain silently dropped a
dispatch at 15:00 UTC, the workflow reported `success`, and the lab made **zero
decisions for ~2 hours** with no alert. The in-process email alerter can't catch
that — it only runs when a tick runs. A monitor that watches for the *absence*
of decisions, from outside, is the only thing that does.

The ping fires from `src/alerts/heartbeat.py`, called in `src/pipeline.py` at
exactly one place: the successful completion of an **intraday** tick, after the
market-hours guard has passed and all models have run. A market-closed no-op
does not ping. EOD does not ping (it runs outside the watchdog's window). A
fatal intraday abort (no prices) pings `/fail` to trip the watchdog instantly.

**Until `HEARTBEAT_URL` is set, the code is a clean no-op** — it logs
"HEARTBEAT_URL not set" and returns. Deploying it changes nothing about trading.

## Provisioning (one-time, ~10 minutes)

### 1. Create the check (Healthchecks.io — free tier is enough)

1. Sign up at <https://healthchecks.io> and create a new check named
   `llm-trading-lab — intraday liveness`.
2. Set the schedule to a cron expression scoped to the NYSE regular session.
   **Use the `America/New_York` timezone, not UTC** — Healthchecks evaluates the
   cron in that zone and so handles the EDT/EST shift automatically. A fixed-UTC
   schedule would be an hour off all winter and false-alarm every day from
   November to March.

   - **Schedule (cron):** `0,30 9-15 * * 1-5`
   - **Timezone:** `America/New_York`
   - **Grace period:** `45 minutes`

   This expects a ping on each :00/:30 boundary from 9:00–15:30 ET Mon–Fri. The
   last decision tick of the day is the 15:30 ET tick (the 16:00 ET boundary is
   the close, so `is_market_open_now()` returns false and it makes no decision);
   after it, the next expected slot is 9:00 ET the following weekday, so evenings
   and overnight raise no alarm.

   **Why 45 minutes, not tight:** the 9:00 ET slot is a phantom — the pre-open
   tick at 9:00 ET runs but the market isn't open until 9:30, so it makes no
   decision and sends no ping. The first real ping of the day lands ~9:38 ET
   (the 9:30 tick plus ~6–8 min of model runtime). A 45-min grace bridges that
   9:00→9:38 morning gap with margin, and absorbs slow ticks the rest of the
   day, so there are **no routine false alarms**. The cost is detection latency:
   a genuine silent outage is caught in roughly **45–75 minutes** (one to two
   missed ticks plus grace). That's a night-and-day improvement over the ~2-hour
   *silent* gap that triggered this — and the arm/disarm enhancement below is
   what lets you drop the grace to ~12 min (≈30–40 min detection) without
   reintroducing the morning false alarm.

3. Point the check's **Integrations** at a *loud* channel — not just email.
   Email + SMS (or Telegram / a phone-push app like Pushover) means a 2-hour
   outage reaches you in ~12–15 minutes even if you're away from the inbox.

4. Copy the **ping URL** (looks like `https://hc-ping.com/<uuid>`).

### 2. Wire the secret

- **GitHub Actions:** repo → Settings → Secrets and variables → Actions → New
  repository secret. Name: `HEARTBEAT_URL`. Value: the ping URL.
- **Local `.env`:** add `HEARTBEAT_URL=https://hc-ping.com/<uuid>`.
  ⚠️ On Windows, confirm the file is actually `.env` and not `.env.txt` —
  Explorer hides the real extension. If it's `.env.txt`, `load_env()` won't find
  it and the local test below will report the URL unset.

### 3. Test the wiring

```
python -m src.alerts.heartbeat
```

Should print `Test heartbeat SENT` and the check on healthchecks.io should flip
to a green "up" state with a fresh ping timestamp.

## Holiday handling (a known limitation of the v1 schedule)

The cron schedule above does not know the NYSE holiday calendar, so on the ~10
market holidays per year (and the afternoon of early-close half-days) the
pipeline correctly makes no decisions, the watchdog still expects pings, and you
get a single false "down" alert on a day you already know the market is shut.

This is the deliberate v1 trade-off: zero extra secrets, zero extra code, ~10
predictable false positives a year. The clean fix — **arm/disarm**, where the
pipeline tells the watchdog to start expecting pings at the first tick of a
trading day and to pause after EOD — needs the Healthchecks management API key
(a second secret) and pause calls in the pipeline. It's tracked as a future
enhancement; v1 ships without it.

## Settings

`config/settings.json` → `alerts.heartbeat`:

```json
"heartbeat": { "enabled": true, "timeout_seconds": 10 }
```

`enabled` gates the ping independently of `alerts.enabled` — muting email must
not blind the liveness monitor. `timeout_seconds` caps how long a ping can stall
the tail of a tick (it never blocks trading; the tick is already complete).

## Relationship to the other monitoring layers

- **`notify-failure` job (intraday.yml):** catches workflow *failure*. Blind to
  a successful-but-decisionless run — the exact 2026-05-26 case. The heartbeat
  closes that gap.
- **B-secondary, in-repo log verifier (planned):** reads the committed decision
  logs and emails a diagnostic-rich alert; holiday-accurate via
  `is_market_open_now()`. Complements this watchdog; does not replace it (it runs
  on GitHub, so it can't survive a GitHub-wide outage the way this can).

## The go-live switch (2027-01-04)

`src/config_loader.py` decides paper or live for the whole run, from the slot
the run started in. It is live only if both hold:

1. the slot is at or after `go_live.from_slot` in `config/settings.json`;
2. a valid Go record is committed at `data/state/go_live.json`.

| On `main` | From the go-live slot |
|---|---|
| No record | Paper. The run log says "no Go record, staying on paper". |
| A valid record and the fresh live books | Live. |
| A record or `go_live` block that cannot be used | Paper, with a CRITICAL each day. |
| The record without the books, or the books without the record | No live book runs or orders. With (V) enforcing, one CRITICAL covers the withheld books ("(V) check did not run"); any other live book raises its own. With (V) in shadow, each live book raises its own. DeepSeek's paper book goes on, and the end-of-day pass fails. |

**The lineup** is five books, one an arm: `cb_sonnet`, `cb_opus`, `cb_astra`,
`cb_grok` and `gemini`. The gates decide it (H-RES-152). The Go record states all
nine books' results (`gates`) and the lineup (`cohort`), and the lab works the
lineup out again: an arm's target if it passed, else its registered fallback
(`claude`, `claude_opus`, `gpt`, `grok`, in that order) if that passed, else the
arm is left out. A record whose lineup is anything else cannot be used, nor can
one with fewer than three arms. The Google arm has only `gemini`. A live fallback
takes its target's place in the barrier's rotation.

The four fallbacks and `cb_argon` end at the same slot (`models.<key>.ends_at_slot`),
except a fallback the Go record chose: its December book is closed and archived
like the rest, and it starts a fresh $2,000 live book. A target not chosen ends
at the slot too. An ended book still counts in the paper account's
reconciliation, because its shares and cash are still there.

The first live run reads the account back before any order and writes
`data/state/live_baseline.json`. "Live account is not as registered" means it
stopped and placed nothing: correct the account, and the next run tries again.
The account must hold exactly $2,000 a live book, the $500 reserve and the idle
cash the Go record states: "0.00" with five books, and "2000.00" for each arm
left out, less any the account was never funded for. One cent off stops it. No book can trade the idle
cash, it is in no return, and it is recorded apart from the reserve (`idle_cash`).
If the owner withdraws it: outside market hours, with a ledger entry and the Go
record's figure changed the same evening (H-RES-151).

Never delete the Go record to stop trading: the runs would then fail on the live
books, and nothing would watch their stops.

The books and the record are written by `scripts/golive_transition.py`, after a
Go and only on the hub's sign-off.

## Known blind spot — data completeness is not deploy freshness

**Logged 2026-08-10 for the mid-month batch. Not fixed; scoped here so the next
fix targets the right symptom.**

`scripts/check_dashboard_staleness.py` answers one question: *is the published
artifact keeping up with what we built?* It fetches the live dashboard's
`generated_at` and compares it to the **locally committed** dashboard build. It
does not, and cannot, answer *did today produce a full trading day of data?*

Those come apart when the chain stops committing. On **2026-08-06** the intraday
chain halted after 5 of 13 decision cycles (~11:35 ET) and never ran the EOD
wrap — no performance row, no daily report, no digest, for all six models. The
staleness monitor stayed quiet and was *correct* to: the pipeline committed its
5 ticks and then stopped, so the public artifact and the local build were
equally fresh. Nothing failed to publish. The day published **current-but-stale**
and the monitor has no vocabulary for that.

The uncomfortable part is that this is the *same property* that makes the
monitor holiday-safe. Measuring public-vs-local rather than public-vs-wall-clock
is exactly why a market holiday doesn't page us — the pipeline commits no new
tick, so both sides age together. A mid-session chain death is indistinguishable
from a holiday by that test. The holiday-safety and the blind spot are one
mechanism, so this is not a threshold to retune; a completeness check is a
different instrument.

This is the same wrong-symptom class as the pre-fix Gemini blind spot: an alert
that fires reliably on the symptom it watches, while the failure that actually
costs data expresses itself as a different symptom entirely. Getting the
threshold right on the wrong quantity buys nothing.

What would actually close it: a check on **expected vs logged cycles for the
trading day** — count the day's decision records against the session's expected
boundary count and page when the session ends short. That is squarely the
planned **B-secondary in-repo log verifier**'s job (above); it reads the
committed decision logs, which is the surface where this failure is visible.
Fold this requirement into that build rather than bolting a second check onto
the staleness monitor, whose contract is deliberately narrow.

Incident record: `scripts/phase_a_integrity_ledger.json` →
`operational_events["2026-08"].cycle_gap_2026_08_06`.

### Mid-month batch item 2 — `_previous_leaderboard()` must validate completeness

**Logged 2026-08-10 from the same incident. FIXED 2026-08-10** — the predicate
now gates on a complete cohort EOD (`_complete_eod_dates()`), walking back when
a date is incomplete. The published 2026-08-07 arrows are unchanged: the fix
skips 08-06 and lands on 08-05, which is the same answer the old selector
reached by content. Kept below as the record of what was wrong and why.

`src/reports/daily_report.py::_previous_leaderboard()` selects the previous
day's rank baseline by globbing `data/leaderboard/*.json`, keeping stems
strictly less than the run date, and taking the newest. The predicate is
**"prior-dated"**. It needs to be **"prior-dated AND a complete six-model EOD
snapshot."**

The 2026-08-06 file satisfies the current predicate and is not an EOD snapshot
at all — it is a mid-session intraday write, frozen when the chain halted,
carrying the 2026-08-05 close. The 2026-08-07 report consumed it for rank
arrows. Those arrows came out **correct**, because that file holds the 08-05
ranks and 08-05 was the true prior close — correct by content, not by rule.

The rule fails on a case only slightly different from the one we got: a chain
halt *later* in a session, after some models had written updated rows and
others had not, produces a snapshot that is genuinely mixed — part today, part
yesterday — and the selector would propagate it as "yesterday" with no
complaint. Same failure at a different clock time, no longer benign.

Fix shape: gate selection on the day having a complete EOD — all six models
present in `data/performance/{model}.jsonl` for that date — and walk further
back when it doesn't, rather than trusting the filename. Note this is the same
defect as the blind spot above wearing different clothes: an instrument
selecting on an available-but-wrong predicate (freshness there, file date here)
when the predicate that matters is data completeness. Worth fixing both against
one definition of "a complete trading day" rather than twice, separately.

The 2026-08-06 file itself now carries a per-row `_staleness` marker
(`data_as_of: 2026-08-05`, `is_observation_for_file_date: false`, ledger ref) so
it discloses its own staleness to anything that opens it. That marker is a
one-off disclosure on a known-bad artifact, **not** the fix — the selector must
not come to depend on hand-annotated files.

## Per-boundary idempotency — and the concurrency-group tripwire

`src/logging/boundary_ledger.py` enforces exactly-once decision-making per
30-minute **intraday** tick. The pipeline records each boundary in
`data/state/handled_boundaries.json` once its decisions are made, and checks that
ledger before prompting any model, so a duplicate run for the same boundary
(a Fix A dispatch retry, a manual force-run, a backup-cron double-fire, or
multi-trigger redundancy) cleanly no-ops instead of double-trading. The ledger is
committed in the same commit as the decision logs, so a boundary's marker exists
iff its decisions were durably committed.

The **EOD wrap-up is guarded under its own key** (`"EOD"`, one per session;
`tick_admission_guards_ruling.md` rev. 5 §2). It places no *model* trades, but
it **can submit per-position stop orders**: `run_one_model` runs the stop sweep
before its `is_eod` branch, and in broker modes a triggered stop goes to the
venue. Before that sweep the pipeline checks this ledger under the EOD key, the
spacing guard's fail-closed blocking conditions, and the pre-trade venue check
(V; shadow by default, enforcing when `venue_check.enforced` is `true` in
`config/settings.json` and the pass's slot is at or after the slot identifier
in `venue_check.enforced_from`, such as `2027-01-04T09:30`; the EOD pass's slot
is `<day>TEOD`). An unreadable guard file withholds, an enforcing (V)
withhold suspends the withheld books, and an EOD key already handled this
session suspends: either way **only the stop sweep** is suspended,
and the closing snapshot and report still run. An EOD withhold is recorded in
`data/admission/{YYYY-MM}.jsonl` with `scope: "EOD"`; it is not a G-COMPLETE
miss and counts toward unprotected time. Every (V) withhold, intraday or EOD,
also writes one administrative row per withheld book in that book's decision
log, carrying the class and the slot identifier; the slot watcher counts an
intraday one as the book's record for the slot. The EOD key is marked at the end of the
pass, and never over an unreadable ledger (the mark would self-heal the file and
silently re-arm the intraday guard).

The EOD pass also evaluates the **30% drawdown halt** (70% of the book's running
peak). It places no order for it: a trigger is recorded on the day's
`data/performance/{book}.jsonl` row (`drawdown_trigger`) and paged, and the next
admitted tick flattens the book after its stop sweep and before any model call,
whatever the price did overnight. Until the flatten completes the book is **halt
pending**: not called, its stop sweep still running, the flatten retried every
tick. Each attempt writes a `DRAWDOWN_HALT` row (`drawdown_halt.state`,
`attempt`, `remaining`, `dust`). Dust is a holding below the venue's minimum
sellable quantity for its symbol ($1 of notional at the mark): it is not
ordered, the book counts as flat once everything else is sold, and the dust is
listed on the row with its quantity and value and raises no alarm. If the book is already halted by reconciliation, nobody
places the flatten: reconcile the book and clear `halted`, leave
`drawdown_trigger` in the state file, and the next tick flattens it.

> ⚠️ **TRIPWIRE — do not remove the intraday concurrency group.** The guard is a
> read-check-then-write and is race-free *only* because
> `concurrency: group: intraday-pipeline, cancel-in-progress: false` in
> `.github/workflows/intraday.yml` serializes runs — each run checks out the
> prior run's committed ledger before it starts, so two runs for the same
> boundary never execute at once. **The future Path 2 (stateless external
> scheduler) rework must keep that concurrency group, or first add the atomic
> claim-commit hardening** (commit+push a claim before the model loop; abort if
> the push is rejected non-fast-forward). Without serialization, two concurrent
> runs could both pass the check before either writes — and both would trade.

**Known limitation — marking at completion** (`tick_admission_guards_ruling.md`
§§1–3). The boundary is marked when the run completes and reaches origin only in
the end-of-run commit. In Phase B the venue is durable state outside that
commit, so the hazard is any venue order the committed record does not account
for. Four routes reach it: a kill mid-loop; a raise after the first order; a
completed run whose push fails five times; one book raising inside a run that
then commits. In the first three, the **next** slot also trades on stale books,
which no slot-keyed marker can see. Per-model marking in the working tree does
not fix this and is not a conforming construction (P2).

What has landed against it is the **workflow fail-stop** (job `fail-stop` in
`intraday.yml`, `scripts/fail_stop.py`). On failure **or cancellation** of a run
in a broker mode, it asks the venue for orders whose ids carry a venue book and a
`cycle_id` inside the run's window. If there are any, or if that cannot be
determined, it disables the intraday workflow and cancels queued runs. The
workflow stays disabled until a person has reconciled the books to the venue
and ledgered the re-enable. Limits: it keys on run failure, so it does not see
the fourth route (the run succeeds). There, post-cycle reconciliation covers only
the pre-save half, by halting every venue book; the post-save half is visible
only to the pre-trade venue check (V), which has not landed. Gate B is met by (V)
enforcing. On the fail-stop alone, go-live also requires the nightly offline
order-id set difference.

**The nightly set difference and capture** (`nightly_venue.yml`, started by
cron-job.org at 21:45 ET after every session, with GitHub's schedule as the
backup at 21:45 and 03:15 ET, an hour later in summer;
`scripts/nightly_venue_record.py`, read-only at the venue). It runs the set difference and records every account
activity (fees of every type, fills with book tags), append-only, under
`data/venue_nightly/<mode>/`. A finding, or a venue it could not read, reds the
run and sends one CRITICAL email. The comparison counts orders up to the end of
the session's ET date. A run GitHub starts late, between 09:00 ET and that day's
end-of-day commit, compares nothing and records `not_run`. The night's reconciliation is written by hand
from `docs/ops/nightly_reconciliation_template.md`.

**The session's daily cache** (`daily_cache.yml`, started by cron-job.org at 06:15,
07:00 and 08:04 ET, Monday to Friday, with GitHub's schedule as the backup at 03:15
and 07:15 ET, an hour later in summer; `scripts/build_daily_cache.py`). It builds
`data/market/daily/<session>.json` before the open, so the first tick only reads
it, and checks every symbol's last close against SIP with the paper key. It carries
sessions already filled and fills no new one: a newly missing session, a failed SIP
check or an unreadable source means no cache, a red run and one CRITICAL email. One
exception: before 06:00 ET on the session's day, if only the newest session is
incomplete, the run logs it, writes no cache, sends no email and ends green, because
the vendor may still be completing that bar. So a green run is not proof of a cache:
look for the file on main. The 08:04 run is the check: it confirms the cache, tries
once more if there is none, and emails if it still cannot. Then retry by hand
(`python scripts/build_daily_cache.py --allow-new-fill`), on main before 09:00 ET:
required on 2026-12-28 to 12-31, optional from 2027-01-04, when the first tick retries
the vendor and fills. Nothing is written from 09:00 ET on a session day, by schedule or
by hand (h_res_149_morning_cache_timing_2026-12-24.md).

**Re-enabling after a fail-stop:** reconcile every venue book to the venue by
order id, ledger the repair and the re-enable, then
`gh workflow enable intraday.yml` (or the Actions tab → *Enable workflow*).
Positions in every venue book are unprotected by the tick-driven stop while the
workflow is disabled, so time-to-repair is a risk parameter (ruling §2).

**Unreadable guard files fail closed (Gate A).** If the ledger is present and
cannot be parsed as a ledger, or the spacing guard's registered blocking
conditions hold (any enabled book's present decision log raises on read,
including a final row that is not valid UTF-8; or logs are present and none
yields a usable final row), the tick is **withheld**: no model is prompted, no
order is possible, a CRITICAL email and a watchdog `/fail` ping go out, and a
`TICK_WITHHELD_GUARD_UNREADABLE` event is appended to
`data/admission/{YYYY-MM}.jsonl`. The run exits 0 so that event is committed.
Every tick withholds until the file is repaired. An **absent** file is normal
(the first tick of a day or month) and proceeds. One torn final row while other
books' logs answer is still an answer: the tick proceeds, and the torn file is
still paged.

---

## Competitor paper monitor — delivery loop (permanent, ratified 2026-08-13)

`scripts/competitor_monitor.py` runs every Monday 14:00 UTC
(`.github/workflows/competitor_monitor.yml`) and writes
`reports/competitor_digest_YYYY-WW.md` plus the queryable
`reports/competitor_index.jsonl`.

**The relay expectation is part of the monitor, not an afterthought.** Each
weekly digest *and its heartbeat line* is surfaced to the Synthesis Hub through
the PI relay — **including weeks with zero hits**. A monitor whose output
reaches no reader is not a monitor; that is the exact defect diagnosed on
2026-08-13, when the structured index turned out never to have been written by
any scheduled run because the feature landed hours after that week's run.

**Heartbeat format**, emitted to both the digest body and the CI log so an empty
week is visible without opening a file:

```
[heartbeat] 2026-08-17T14:00:03Z — week of 2026-34: 0 escalations, 3 digest, 5 silent
```

**Escalation is same-day, not weekly.** An ESCALATE-tier hit means a paper may
threaten a registered RQ; it goes to the hub when found, carrying title, link,
venue, date, and a two-line overlap assessment naming the threatened RQ(s). The
weekly digest and the silent log ride the normal Monday cadence.

**Reading the tiers:**

| Tier | What it means | Delivery |
|---|---|---|
| ESCALATE | Meets criterion (a)–(d) of the 2026-08-13 triage spec | Same day, to the hub |
| Digest | Adjacent subject matter — single-model agents, simulated markets, sentiment, benchmarks | Weekly digest, one line each |
| Silent | RL-only, crypto, human-subject, or query-matched but unclassifiable | Logged to the index only |

**Retroactive triage:** `python -m scripts.competitor_monitor --retro-triage`
re-runs the full history through the current criteria and writes nothing. It
reads `competitor_index.jsonl` when present and falls back to parsing the digest
markdown when it is not, reporting which source it used — weeks 22–33 predate
the index and are only recoverable from markdown, where abstracts are truncated
at ~600 characters. That truncation is a real limit on retroactive escalation
and is reported with the results rather than hidden.
