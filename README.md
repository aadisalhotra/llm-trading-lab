<p align="center">
  <strong>AUTONOMOUS LLM TRADING LAB</strong><br>
  <em>Frontier AI models. Identical data. Identical rules. Zero human intervention.</em>
</p>

<p align="center">
  <a href="https://llmtradinglab.ai"><img src="https://img.shields.io/badge/LIVE_DASHBOARD-000000?style=for-the-badge&logo=github&logoColor=white" alt="Live Dashboard"></a>
  <a href="https://doi.org/10.17605/OSF.IO/KX9N5"><img src="https://img.shields.io/badge/study-pre--registered-7b2ff7?style=for-the-badge" alt="Pre-registered"></a>
  <img src="https://img.shields.io/badge/cohort-5_confirmatory_%2B_1_exploratory-2b8aff?style=for-the-badge" alt="5 confirmatory + 1 exploratory">
  <img src="https://img.shields.io/badge/universe-79_assets-00d488?style=for-the-badge" alt="79 Assets">
  <img src="https://img.shields.io/badge/phase-paper_trading-ffd23f?style=for-the-badge" alt="Paper Trading">
  <img src="https://img.shields.io/github/actions/workflow/status/aadisalhotra/llm-trading-lab/intraday.yml?style=for-the-badge&label=pipeline" alt="Pipeline Status">
</p>
<p align="center"><strong>llmtradinglab.ai</strong> · repository <code>aadisalhotra/llm-trading-lab</code> · pre-registration <a href="https://doi.org/10.17605/OSF.IO/KX9N5">doi:10.17605/OSF.IO/KX9N5</a></p>
<p align="center"><sub>Not affiliated with the similarly named repository <code>LuckyOne7777/LLM-Trading-Lab</code>.</sub></p>

---

A research experiment of about 21 months that puts frontier AI models head-to-head in fully autonomous stock trading: a pilot of about nine months on paper (April 9 – December 31, 2026), then a one-year confirmatory phase with real capital (January 4, 2027 – January 3, 2028; 252 trading sessions). Each model makes its own buy/sell decisions every 30 minutes during market hours and is evaluated on the same metrics: returns, risk-adjusted performance, cost efficiency, and whether it can beat a passive SPY benchmark. No human touches the trades. The models sink or swim on their own judgment.

## The Research Question

> When given identical market data, identical constraints, and identical execution infrastructure, which frontier LLM makes the best investment decisions, and can any of them consistently beat a passive index?

This isn't a backtest or a simulation of past decisions. Every trade executes in real time against live market data. The models see the same 79 assets, the same news headlines, the same technical indicators, and make independent choices. The experiment captures something no academic paper can: how these models actually behave as autonomous agents managing capital over months and years.

## Research Paper Track

**This experiment is pre-registered.** The research design (six research questions, their hypotheses, the exact metric each is operationalized as, the numeric predictions, and the decision rules that will resolve them) was first committed on **2026-05-19**, amended with a log through December 2026, and frozen and deposited at OSF on **2026-12-20**, before the first confirmatory tick on **2027-01-04**. Several amendments were informed by the paper-trading pilot; none was made after any confirmatory data existed. Any change after the deposit appears only in the amendment log. A pre-registration written after seeing results is worthless; it lets you fit the hypothesis to the noise. Fixing the design before the confirmatory data exists is what makes the eventual findings credible.

📋 **[Pre-Registration](docs/PRE_REGISTRATION.md)** (frozen at the OSF deposit, [doi:10.17605/OSF.IO/KX9N5](https://doi.org/10.17605/OSF.IO/KX9N5); amendment log in §5) · machine-readable [`v1.json`](data/pre_registration/v1.json) · living [Research Questions tracker](docs/RESEARCH_QUESTIONS.md) · [Backtest Harness Scope](docs/BACKTEST_HARNESS_SCOPE.md)

The six pre-registered questions:

| | Research question | Type |
|---|-------------------|------|
| **RQ1** | Do frontier LLMs **converge on identical decisions** under identical information sets? | Primary |
| **RQ2** | Do they exhibit a **disposition effect** (realize gains faster than losses)? | Behavioral |
| **RQ3** | Are self-reported **confidence scores calibrated** to trade outcomes? | Behavioral |
| **RQ4** | Do portfolios carry systematic **style-factor tilts** (Fama-French 5 + momentum)? | Factor |
| **RQ5** | How does behavior shift in response to **portfolio drawdowns**? | Behavioral |
| **RQ6** | How **non-deterministic** are decisions at temperature = 0? | Methodological |

One statistical framework is registered for the whole family: every estimate is **regime-stratified** (bull-trending / range-bound / vol-spike / drawdown), multiple comparisons are controlled by **Benjamini-Hochberg FDR at q = 0.10**, risk-adjusted performance is reported as **Deflated Sharpe** alongside raw Sharpe, and all confidence intervals use a **block bootstrap (length 5, 10,000 resamples, BCa)**. **Inference uses live-phase data only**: the paper-trading phase is an explicit pilot. The analysis code lives in [`src/analytics/`](src/analytics/) (`research_metrics.py`, `regime_classifier.py`, `statistical_corrections.py`); regenerate every number with `python -m src.analytics.research_metrics`. A weekly [competitor monitor](scripts/competitor_monitor.py) scans arXiv and SSRN so we know the landscape before publishing. The registration was frozen and deposited at OSF before the first confirmatory tick.

## The Lineup

| Portfolio | Provider | Confirmatory target (Phase B) | Registered fallback (pilot model) |
|---|---|---|---|
| **Claude Sonnet** | Anthropic | `claude-sonnet-5-5` | `claude-sonnet-4-6` |
| **Claude Opus** | Anthropic | `claude-opus-5-5` | `claude-opus-4-6` |
| **GPT** | OpenAI | `gpt-6-astra` | `gpt-5.4-2026-03-05` |
| **Grok** | xAI | `grok-4.7` | `grok-4.20-0309-reasoning` |
| **Gemini** | Google | `gemini-4-argon` | `gemini-3.1-pro-preview` |
| **DeepSeek** | DeepSeek | `deepseek-v4-pro`, exploratory, paper only, never confirmatory | - |
| **SPY** | - | Benchmark (buy & hold) | |

On December 15 Google began routing requests for Gemini 4 Argon to another model. The arm failed its identity check, and no response from the other model has been traded on. The Google arm's place in Phase B is decided at the Go/No-Go.

**How the cohort is chosen.** The registered rule pins each confirmatory arm to its provider's newest generally available own-tier flagship as of 2026-10-26, the date the rule registered. Models released after that date are outside the rule. The pilot ran on the earlier models listed as fallbacks. Each target must pass the validation gates in December (decision completeness of at least 0.80, an uncorrupted book, stable identity, execution integrity, and 15 validated sessions). An arm that fails enters Phase B on its fallback. The final cohort is recorded before the first confirmatory session.

**Pinned, not upgraded.** Model identifiers are pinned for the whole confirmatory window. There are no automatic upgrades and no server-side fallbacks. If a provider forces a model change during the window, that arm's series is truncated, not migrated, and the event is recorded in the integrity ledger.

**Reasoning.** Reasoning is on for all five confirmatory models (none of them can disable it), each at its provider's documented default level. Those levels differ by provider and are not equal effort.

New providers can join only as a separate expansion cohort; the five core providers are permanent.

## Three-Phase Structure

| Phase | Period | Duration | Capital | Purpose |
|-------|--------|----------|---------|---------|
| **A — Pilot (paper)** | Apr 9 – Dec 31, 2026 | About nine months; clean pilot window from Apr 23 | Five cohort books: $100K simulated per model through Nov 5, then $2,000 per book from the Nov 6 venue cutover. DeepSeek: one continuous $100K paper book since Apr 9 | Validate the pipeline and risk controls; collect pilot (exploratory) data. November: venue validation on the broker's paper account. December: validation of the refreshed confirmatory cohort (22 sessions). |
| **B — Confirmatory (live)** | Jan 4, 2027 – Jan 3, 2028 | One year, 252 trading sessions | $2,000 real per book, five books ($10,000 registered base), plus a $500 reserve. DeepSeek stays on paper and is outside the capital base | Real execution with real slippage, fees and consequences. All confirmatory inference uses this phase only. |
| **Scale** | 2028+ (optional) | - | TBD | Increase capital if results warrant it. |

Capital bases are not comparable across phases.

## The 79-Asset Universe

Full GICS sector coverage across U.S. large and mega-cap equities, plus 4 commodity ETFs:

| Sector | Stocks | Names |
|--------|--------|-------|
| Technology | 11 | AAPL, MSFT, NVDA, AVGO, ORCL, CRM, ADBE, AMD, INTC, QCOM, CSCO |
| Financials | 9 | JPM, BRK-B, V, MA, BAC, GS, MS, AXP, BLK |
| Healthcare | 9 | UNH, LLY, JNJ, ABBV, MRK, PFE, TMO, ABT, ISRG |
| Consumer Discretionary | 8 | AMZN, TSLA, HD, MCD, NKE, LOW, SBUX, TJX |
| Industrials | 8 | CAT, GE, UNP, HON, RTX, DE, LMT, UPS |
| Communication Services | 6 | GOOGL, META, NFLX, DIS, CMCSA, TMUS |
| Consumer Staples | 6 | WMT, COST, PG, KO, PEP, PM |
| Energy | 5 | XOM, CVX, COP, SLB, EOG |
| Materials | 5 | LIN, APD, SHW, FCX, NEM |
| Real Estate | 4 | AMT, PLD, CCI, EQIX |
| Utilities | 4 | NEE, DUK, SO, D |
| Commodities | 4 | GLD (gold), SLV (silver), USO (oil), CPER (copper) |

## Two-Step Screening Process

With 79 assets, sending full data for every ticker on every 30-minute tick would be expensive and dilute model attention. The pipeline uses a two-step approach:

1. **Screening call**: All 79 assets with minimal data per stock (price, daily change, volume ratio, sentiment score, one-line headline). The model returns a JSON shortlist of its top 20 picks with a one-sentence reason for each. Fast, cheap, and captures what each model chooses to focus on.

2. **Trading call**: Full data (OHLCV, RSI, moving averages, MACD, volume, complete news headlines, sentiment, portfolio state) for only the 20 shortlisted stocks. The model outputs buy/sell/hold decisions with confidence scores and reasoning.

Stock order is randomized on every run so no ticker is consistently buried at the bottom of the list. The same random order is used across all 6 models within a single tick for fairness.

## Intraday Trading

The pipeline runs every 30 minutes during NYSE market hours (9:30 AM - 4:00 PM ET) via GitHub Actions cron. Each tick:

- Fetches live 30-minute bars for all 79 assets
- Runs the two-step screening → trading process for each model
- Executes trades via Alpaca (paper or live)
- Logs decisions, reasoning, confidence scores, and screening shortlists
- Rebuilds the dashboard payload and deploys to GitHub Pages

An end-of-day pass at 5:30 PM ET writes daily performance snapshots, generates research reports, and sends summary alerts.

## Features

**[Live Terminal Dashboard](https://llmtradinglab.ai)**: Bloomberg-style dark terminal UI with real-time equity curves, model mini-cards, full leaderboard, and live ET clock with countdown to next run.

**Confidence Calibration**: Tracks whether each model's self-reported confidence scores (1-10) actually predict trade returns. Scatter charts per model with a Pearson correlation calibration score.

**Consensus Picks**: Shows which stocks 3+ models agree on. Tracks a Model Agreement Index: do high-agreement trades (4+ models) outperform contrarian bets?

**News Intelligence**: Multi-provider news pipeline (Finnhub → Alpha Vantage → NewsAPI) with VADER sentiment scoring per stock. Models see headlines + sentiment in their trading prompts.

**API Cost Tracking**: Per-model cost breakdown (today / 7-day / month / total), cost per trade, gross P&L vs API spend, ROI visualization, budget cap warnings.

**Email Alerts**: Gmail SMTP layer with two message types: a once-per-trading-day HTML digest (market line, leaderboard, per-model P&L, MVP trade, API cost, system health, day counter) sent right after the EOD run, and immediate `[ALERT]` event emails for stop-losses/halts, API failures, return milestones (+5/+10/+15…), going negative, new all-time highs, oversized orders, high-impact news on widely-held stocks, market-wide event shocks (war, emergency rate moves, crashes/circuit-breakers, pandemics, recessions: fired the moment the macro feed surfaces them, deduped once per event category per day), state-integrity anomalies, and missed/failed runs. De-duplicated, capped at 10 events/day with the rest bundled into the digest, and milestone alerts fire once per threshold ever. Every send is logged to `data/alerts/email_log.jsonl`.

**Monthly Research Reports**: Auto-generated Markdown reports with performance rankings, trade activity, risk events, cohort comparison, cost analysis, consensus analysis, confidence calibration, and screening analysis.

## Leaderboard

<!-- This section updates as the experiment progresses -->
> Leaderboard data populates after the first full trading week. See the [live dashboard](https://llmtradinglab.ai) for real-time standings.

## Tech Stack

| Layer | Tools |
|-------|-------|
| Language | Python 3.11 |
| Market data | yfinance (daily + intraday bars) |
| News | Finnhub, Alpha Vantage, NewsAPI (with hourly caching) |
| Execution | Alpaca (paper + live) |
| LLM providers | Anthropic SDK, OpenAI SDK, Google GenAI SDK, REST for xAI + DeepSeek |
| Dashboard | Static HTML/CSS/JS, TradingView lightweight-charts, GitHub Pages |
| Scheduling | GitHub Actions cron (every 30 min during market hours) |
| Data format | JSONL trade logs, JSON state files, Markdown reports |

## Project Timeline

```
Apr 9, 2026        Phase A pilot begins (paper, $100K simulated per model)
Apr 23, 2026       Clean pilot window begins
Nov 6, 2026        Venue cutover: the five cohort books move to $2,000 broker-paper books
Nov 2026           Venue-validation month
Dec 2026           Validation month for the refreshed confirmatory cohort
                   (15 validated sessions per arm required)
Late Dec 2026      Pre-registration filed on OSF (before go-live)
Dec 31, 2026       Phase A ends (about nine months)
Dec 31 - Jan 2     Go/No-Go
Jan 4, 2027        Phase B begins: live trading, $2,000 real per book, five books
Jan 3, 2028        Phase B ends (one year, 252 trading sessions)
Early 2028         Final capstone report
After the window   Research paper
```

## Running Locally

```bash
pip install -r requirements.txt
cp .env.example .env   # fill in API keys
python -m src.pipeline --intraday --force
```

`requirements.txt` is the exact production lock (Linux, CPython 3.11), generated from `requirements.in` by `scripts/lock_requirements.py`. To add or upgrade a dependency, edit `requirements.in`, regenerate, and land both files together.

## Repo Structure

```
config/      Settings, universe, risk parameters
src/         Pipeline, adapters, analytics, dashboard builder, reports
prompts/     Versioned system prompts (v1.txt)
data/        Trade logs, performance snapshots, intraday ticks, state files
reports/     Daily + monthly research reports
dashboard/   Static terminal frontend (deployed to GitHub Pages)
.github/     CI workflows (intraday pipeline, keepalive)
```

---

<p align="center">
  <strong>This is a personal research experiment. Not financial advice.</strong><br>
  All trading is autonomous. All risk is the operator's own.<br>
  Past performance does not predict future results.
</p>
