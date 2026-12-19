---
title: "Transformers Can Learn Temporal Difference Methods for In-Context Reinforcement Learning"
authors: "**Jiuqi Wang***, Ethan Blaser*, Hadi Daneshmand, Shangtong Zhang"
venue: "International Conference on Learning Representations (ICLR)"
venue_short: "ICLR 2025"
year: 2025
date: 2025-04-24
category: peer-reviewed
topics: In-Context RL, RL Theory
featured: true
paper_url: https://proceedings.iclr.cc/paper_files/paper/2025/hash/2e3435554b430bd8fe92a60c509929a0-Abstract-Conference.html
arxiv_url: https://arxiv.org/abs/2405.13861
note: "Spotlight Award at ICML 2024 In-Context Learning Workshop · Contributed Talk at RLC 2024 Workshop"
tldr: "Proves by construction and shows empirically that Transformers implement TD learning—and broader policy evaluation algorithms—in their forward pass."
---
In-context learning refers to the learning ability of a model during inference time without adapting its parameters. The input (i.e., prompt) to the model (e.g., transformers) consists of both a context (i.e., instance-label pairs) and a query instance. The model is then able to output a label for the query instance according to the context during inference. A possible explanation for in-context learning is that the forward pass of (linear) transformers implements iterations of gradient descent on the instance-label pairs in the context. In this paper, we prove by construction that transformers can also implement temporal difference (TD) learning in the forward pass, a phenomenon we refer to as in-context TD. We demonstrate the emergence of in-context TD after training the transformer with a multi-task TD algorithm, accompanied by theoretical analysis. Furthermore, we prove that transformers are expressive enough to implement many other policy evaluation algorithms in the forward pass, including residual gradient, TD with eligibility trace, and average-reward TD.

```bibtex
@inproceedings{ICLR2025_2e343555,
  author    = {Wang, Jiuqi and Blaser, Ethan and Daneshmand, Hadi and Zhang, Shangtong},
  booktitle = {International Conference on Learning Representations},
  editor    = {Y. Yue and A. Garg and N. Peng and F. Sha and R. Yu},
  pages     = {18247--18299},
  title     = {Transformers Can Learn Temporal Difference Methods for In-Context Reinforcement Learning},
  url       = {https://proceedings.iclr.cc/paper_files/paper/2025/file/2e3435554b430bd8fe92a60c509929a0-Paper-Conference.pdf},
  volume    = {2025},
  year      = {2025}
}
```
