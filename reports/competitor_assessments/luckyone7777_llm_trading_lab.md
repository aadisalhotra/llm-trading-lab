# Competitor Log — LuckyOne7777/LLM-Trading-Lab (ChatGPT Micro-Cap Experiment)

- **Artifact:** `reports/competitor_assessments/luckyone7777_llm_trading_lab.md`. Logged on the hub's H-RES-127 of 2026-12-20, for the competitor log and the paper's related-work section.
- **Repository:** `github.com/LuckyOne7777/LLM-Trading-Lab`. Earlier public links name it `LuckyOne7777/ChatGPT-Micro-Cap-Experiment`, and the README says the repository "started as" that experiment. It is not a fork of this project, and it is not affiliated with it.
- **Classification:** adjacent public experiment, not a competitor to the registered RQs (§2). It has one follow-up (§3) and one name-collision risk (§4).
- **Verification basis:** read by Research on 2026-12-20 from the repository's README, through search snippets of its raw and CDN copies, and from secondary sources: a repository-analytics page, press coverage and the author's Substack. The README and the evaluation paper are read in full before anything is quoted in the paper.

## 1. Design, as reported

- **The experiment.** A six-month live experiment in which ChatGPT managed a real-money micro-cap portfolio under predefined rules. It started with $100 and ran from June to December 2025. The author's Substack names GPT-4o.
- **Rules.** Full-share positions only, in US-listed micro-caps with a market capitalisation under $300 million.
- **How decisions were made.** The author supplied the data and relayed the decisions: "I will only reach out to provide data and get decisions". A person is in the loop as a relay; it is not an automated pipeline.
- **Output.** An evaluation paper in the repository, "Evaluating ChatGPT as a Portfolio Decision-Maker in Micro-Cap Equities", and a separate framework, the LLM Investor Behavior Benchmark (LIBB).
- **Reach.** About 7,456 stars on one analytics snapshot. It reached #2 on GitHub Trending on 2026-01-06.

## 2. Per-RQ overlap

| RQ | Overlap | Reason |
|---|---|---|
| RQ1 (cross-model herding) | None in this experiment | One model. See §3 for the author's later two-model run |
| RQ2–RQ5 | Not established | Performance-focused. Behavioural estimands to be checked in the evaluation paper |
| RQ6 (reproducibility) | None found | Not studied |

## 3. Follow-up before the paper's related-work draft

The author's Substack says a later experiment puts "ChatGPT and DeepSeek against each other with the same concept". Two models on the same concept is the nearest public analogue to a cross-model comparison, so it is read and logged before related work is drafted.

The LIBB framework is read too. A benchmark for "LLM investor behavior" is the nearest public analogue to this project's behavioural RQs.

## 4. The name collision

Its name, "LLM Trading Lab", is this project's name, and it is far better known. Readers, journalists and reviewers will confuse the two. This is a public-text matter for the hub and Reports, not a methodology one. Research's recommendation:

- Every public reference to this project carries the DOI (10.17605/OSF.IO/KX9N5), the repository path `aadisalhotra/llm-trading-lab` and the site llmtradinglab.ai, never the name alone.
- The README states in one line that the project is not affiliated with `LuckyOne7777/LLM-Trading-Lab`.
- The paper cites that repository by full path.

## 5. How the paper distinguishes the design

Suggested sentence:

> Public single-model experiments, such as a six-month real-money test of ChatGPT on micro-cap stocks starting from $100 (LuckyOne7777/LLM-Trading-Lab, 2025), ask whether one model can pick profitable stocks, with a person relaying data and decisions. This study instead runs models from five providers simultaneously on identical inputs through an automated pipeline with no human intervention, over a fixed universe of 79 assets (75 US large- and mega-cap equities and 4 commodity ETFs), with five books of $2,000 each; it tests behavioural hypotheses (herding, disposition, calibration, factor exposure, drawdown response, reproducibility) fixed in advance at DOI 10.17605/OSF.IO/KX9N5.

The universe description follows PRE §1's table row.
