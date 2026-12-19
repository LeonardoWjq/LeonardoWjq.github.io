---
title: "Deep Dive on Checkers Endgame Data"
authors: "**Jiuqi Wang**, Martin Müller, Jonathan Schaeffer"
venue: "IEEE Conference on Games (CoG)"
venue_short: "IEEE CoG 2023"
year: 2023
date: 2023-08-21
category: peer-reviewed
topics: Games
featured: false
paper_url: https://ieeexplore.ieee.org/abstract/document/10333165
note: "Oral Presentation"
tldr: "Uses deep learning and transfer learning to compress massive checkers endgame tablebases with ~96% prediction accuracy."
---
For games such as checkers and chess, large endgame databases/tablebases have been constructed to capture the perfect win/loss/draw value for positions near the end of the game. Such databases/tablebases can be used to enhance game-playing performance. However, this approach quickly runs into computational and storage resource limitations. An enticing alternative is to learn from such data and apply the learned evaluation to even larger data sets through transfer learning. This paper reports on research that uses deep learning to a) correctly learn a high percentage of checkers endgame positions; b) learn patterns that can be used for transfer learning; c) demonstrates that learning from a small sample of a large data set is an efficient way to compute a neural net evaluation that achieves most of the benefits; and d) shows that dynamically choosing between neural network prediction and using it in a one-ply search yields about 96% prediction accuracy.

```bibtex
@inproceedings{Wang_2023,
  author    = {Wang, Jiuqi and M{\"u}ller, Martin and Schaeffer, Jonathan},
  title     = {Deep Dive on Checkers Endgame Data},
  booktitle = {2023 IEEE Conference on Games (CoG)},
  year      = {2023},
  month     = aug,
  pages     = {1--8},
  publisher = {IEEE},
  doi       = {10.1109/CoG57401.2023.10333165},
  url       = {https://doi.org/10.1109/CoG57401.2023.10333165}
}
```
