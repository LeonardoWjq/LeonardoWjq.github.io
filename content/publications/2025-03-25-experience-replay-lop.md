---
title: "Experience Replay Addresses Loss of Plasticity in Continual Learning"
authors: "**Jiuqi Wang**, Rohan Chandra, Shangtong Zhang"
venue: "arXiv Preprint (arXiv:2503.20018)"
venue_short: "arXiv 2025"
year: 2025
date: 2025-03-25
category: preprint
topics: Continual Learning, In-Context RL
featured: false
arxiv_url: https://arxiv.org/abs/2503.20018
tldr: "Demonstrates that pairing experience replay with Transformers eliminates plasticity loss across continual learning benchmarks without altering backpropagation."
---
Loss of plasticity is one of the main challenges in continual learning with deep neural networks, where neural networks trained via backpropagation gradually lose their ability to adapt to new tasks and perform significantly worse than their freshly initialized counterparts. The main contribution of this paper is to propose a new hypothesis that experience replay addresses the loss of plasticity in continual learning. Here, experience replay is a form of memory. We provide supporting evidence for this hypothesis. In particular, we demonstrate in multiple different tasks, including regression, classification, and policy evaluation, that by simply adding an experience replay and processing the data in the experience replay with Transformers, the loss of plasticity disappears. Notably, we do not alter any standard components of deep learning. For example, we do not change backpropagation. We do not modify the activation functions. And we do not use any regularization. We conjecture that experience replay and Transformers can address the loss of plasticity because of the in-context learning phenomenon.

```bibtex
@misc{wang2025experiencereplayaddressesloss,
  title         = {Experience Replay Addresses Loss of Plasticity in Continual Learning},
  author        = {Jiuqi Wang and Rohan Chandra and Shangtong Zhang},
  year          = {2025},
  eprint        = {2503.20018},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2503.20018}
}
```
