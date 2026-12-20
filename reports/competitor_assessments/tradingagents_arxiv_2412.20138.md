# Competitor Log — TradingAgents (arXiv 2412.20138)

- **Artifact:** `reports/competitor_assessments/tradingagents_arxiv_2412.20138.md`. Logged on the hub's H-RES-128 of 2026-12-20, for the competitor log and the paper's related-work section.
- **Paper:** Xiao, Sun, Luo and Wang, "TradingAgents: Multi-Agents LLM Financial Trading Framework", arXiv 2412.20138, q-fin.TR.
  - First version 2024-12-28; latest version v7, 2025-06-03.
  - UCLA, MIT and Tauric Research.
  - Oral, Multi-Agent AI in the Real World workshop at AAAI 2025.
  - Code: `github.com/TauricResearch/TradingAgents`.
  - Successor by the same group: Trading-R1, arXiv 2509.11420, to be logged when read.
- **Classification:** related work, not a competitor. There is no overlap with any RQ (§2).
- **Verification basis:** read by Research on 2026-12-20, from the arXiv abstract pages (v1, v6, v7) and the latest PDF, through a summarising fetch of a copy stored 2026-11-02. The figures below are as that read gives them. Before they are quoted in the paper, they are checked against the PDF's Table 1 and §5.1 by eye.

## 1. Design, as reported

- **Architecture.** One stock-trading framework organised like a trading firm: analyst agents with different roles, bull and bear researchers who debate, a trader, a risk-management team, and a reflective agent.
- **Models.** OpenAI only: "quick-thinking" gpt-4o-mini and gpt-4o, and "deep-thinking" o1-preview. **There is no comparison across providers.**
- **Evaluation.** A backtest, "from January 1st to March 29th, 2024", on large technology stocks. Table 1 reports AAPL, GOOGL and AMZN against rule-based baselines.
- **Reported Sharpe ratios.** AAPL 8.21, GOOGL 6.39, AMZN 5.60. A footnote says these exceed the authors' expected range, and attributes them partly to few pullbacks in the short test period.
- **Not stated in the text as read:** initial capital, and how transaction costs are modelled. A chart label reads "BuySell (True, 0.015)" without explanation.
- **No pre-registration** is mentioned.

**Correction to the hub's relay.** H-RES-128 gave the backtest as June to November 2024. The latest version's §5.1 gives 1 January to 29 March 2024. An earlier version may differ; the paper cites the version it quotes, by version number.

## 2. Per-RQ overlap

| RQ | Overlap | Reason |
|---|---|---|
| RQ1 (cross-model herding) | None | One provider. Agreement among agents built on the same model family is not cross-model convergence |
| RQ2 (disposition) | None | No realization-asymmetry measurement |
| RQ3 (calibration) | None | No stated confidence tested against outcomes |
| RQ4 (factor exposure) | None | Single-stock trading, with no portfolio to load on factors |
| RQ5 (drawdown response) | None | Maximum drawdown is reported as an outcome only |
| RQ6 (reproducibility) | None | Not studied |

## 3. Related-work use

It is the clearest foil for the paper's evaluation design. Sharpe ratios of 5.6 to 8.2 from one backtest of about three months on three stocks are what deflated Sharpe exists to discount. Against them the paper sets:

- a year-long, forward, live window (2027-01-04 to 2028-01-03);
- Sharpe deflated for the registered number of trials;
- block-bootstrap intervals;
- a design fixed in advance at DOI 10.17605/OSF.IO/KX9N5.

**The contrast is on evaluation, not on architecture.** TradingAgents studies how to organise agents. This project holds the agent fixed and varies the model across five providers on identical inputs.

Suggested sentence:

> Multi-agent frameworks such as TradingAgents (Xiao et al., 2024) report Sharpe ratios of 5.6 to 8.2 from a three-month backtest of three stocks using one provider's models; the authors attribute the magnitude partly to the short window. We instead hold the agent fixed, compare models from five providers on identical inputs, trade forward with real capital for a year, and report Sharpe ratios deflated for the number of registered trials.
