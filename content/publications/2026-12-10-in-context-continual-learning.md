---
title: "Dissecting In-Context Continual Learning Under Passive and Active Non-Stationarity"
authors: "**Jiuqi Wang**, Tianwei Ni, Hao Sun, Jonathan Cook, Edward Grefenstette, Martin Klissarov"
venue: "arXiv Preprint (arXiv:2612.16519)"
venue_short: "arXiv 2026"
year: 2026
date: 2026-12-10
category: preprint
featured: true
arxiv_url: https://arxiv.org/abs/2612.16519
tldr: "Evaluates 20 LLMs under passive and active non-stationarity, disentangling shift detection, stale-context interference, and exploration."
---
Large language models (LLMs) must adapt in-context to non-stationary environments, spanning passive external shifts (drifting tasks or preferences) and active shifts as agents react to them. Yet it remains unclear how close frontier LLMs are to Bayes-optimal learners, what drives post-shift regret, and whether passive skill transfers to reactive settings. We evaluate 20 LLMs on Non-Stationary Bandit, Exogenous Repeated Rock-Paper-Scissors (RPS), and Endogenous RPS, using counterfactuals to disentangle shift detection, stale-context interference, and stationary exploration or inference. The best model matches a Bayesian change-point Gittins baseline on raw histories and frontier models show no cumulative plasticity loss, yet every frontier model suffers negative transfer from obsolete context. Moreover, passive strength does not reliably transfer to active dynamics: strong passive models can fall below a simple reactive heuristic when "win-stay" backfires, whereas weaker ones often outperform them.

```bibtex
@misc{wang2026dissectingincontextcontinuallearning,
  title         = {Dissecting In-Context Continual Learning Under Passive and Active Non-Stationarity},
  author        = {Jiuqi Wang and Tianwei Ni and Hao Sun and Jonathan Cook and Edward Grefenstette and Martin Klissarov},
  year          = {2026},
  eprint        = {2612.16519},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2612.16519}
}
```
