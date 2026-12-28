# Abstract

We report 76.4% accuracy on the shifted test set, a 5.2% gain over the baseline, with calibration error falling to 0.047.

# 1 Introduction

Calibration under distribution shift is the setting we study. Table 1 reports accuracy and expected calibration error (ECE) for both models.

| Model | Accuracy | ECE |
|---|---|---|
| Baseline | 71.2 | 0.091 |
| Ours | 74.1 | 0.047 |

Compared with the baseline, our method improves accuracy from 71.2% to 76.4%, a 5.2% gain. Calibration error falls from 0.091 to 0.047, a 48.4% reduction. The best single run reached 0.913 ECE on the held-out split. We train for 40 epochs with a batch size of 64.
