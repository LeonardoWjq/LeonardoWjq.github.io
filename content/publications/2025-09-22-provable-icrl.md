---
title: "Towards Provable Emergence of In-Context Reinforcement Learning"
authors: "**Jiuqi Wang**, Rohan Chandra, Shangtong Zhang"
venue: "Neural Information Processing Systems (NeurIPS)"
venue_short: "NeurIPS 2025"
year: 2025
date: 2025-09-22
category: peer-reviewed
topics: In-Context RL, RL Theory
featured: true
paper_url: https://proceedings.neurips.cc/paper_files/paper/2025/hash/24e07a062e1043fbf360c6933ad201da-Abstract-Conference.html
arxiv_url: https://arxiv.org/abs/2509.18389
tldr: "Proves that global minimizers of multi-task policy evaluation pretraining loss enable in-context TD learning in Transformers."
---
Typically, a modern reinforcement learning (RL) agent solves a task by updating its neural network parameters to adapt its policy to the task. Recently, it has been observed that some RL agents can solve a wide range of new out-of-distribution tasks without parameter updates after pretraining on some task distribution. When evaluated in a new task, instead of making parameter updates, the pretrained agent conditions its policy on additional input called the context, e.g., the agent's interaction history in the new task. The agent's performance increases as the information in the context increases, with the agent's parameters fixed. This phenomenon is typically called in-context RL (ICRL). The pretrained parameters of the agent network enable the remarkable ICRL phenomenon. However, many ICRL works perform the pretraining with standard RL algorithms. This raises the central question this paper aims to address: Why can the RL pretraining algorithm generate network parameters that enable ICRL? We hypothesize that the parameters capable of ICRL are minimizers of the pretraining loss. This work provides initial support for this hypothesis through a case study. In particular, we prove that when a Transformer is pretrained for policy evaluation, one of the global minimizers of the pretraining loss can enable in-context temporal difference learning.

```bibtex
@inproceedings{NEURIPS2025_24e07a06,
  author    = {Wang, Jiuqi and Chandra, Rohan and Zhang, Shangtong},
  booktitle = {Advances in Neural Information Processing Systems},
  doi       = {10.52202/085713-0873},
  editor    = {D. Belgrave and C. Zhang and H. Lin and R. Pascanu and P. Koniusz and M. Ghassemi and N. Chen},
  pages     = {25873--25908},
  publisher = {Curran Associates, Inc.},
  title     = {Towards Provable Emergence of In-Context Reinforcement Learning},
  url       = {https://proceedings.neurips.cc/paper_files/paper/2025/file/24e07a062e1043fbf360c6933ad201da-Paper-Conference.pdf},
  volume    = {38},
  year      = {2025}
}
```
