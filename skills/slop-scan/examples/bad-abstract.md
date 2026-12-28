# Abstract

Accurate uncertainty estimates are crucial for deploying machine learning in clinical settings. In this work, we delve into the problem of calibration under distribution shift and propose a method that is not just more accurate but also far more robust than existing approaches. Our approach leverages a novel reweighting scheme, and it is extremely effective across a wide range of benchmarks. The result? A model that is significantly better than the baselines. Overall, these results demonstrate that careful reweighting plays a crucial role in achieving reliable calibration, highlighting the importance of distribution-aware training. It is important to note that our method may potentially generalize to other modalities.

# 1 Introduction

Calibration matters. Prior work has studied this problem extensively [12], but existing methods fail under shift. We propose a simple fix. The improvement is significant. We evaluate on three datasets and report accuracy in Table 1. Compared with the baseline, our method improves accuracy from 71.2% to 76.4%, a 5.2% gain. We use a temperature scaling step rather than a learned head, because it is cheaper.

```python
# code blocks are skipped: this is not prose and very sloppy indeed
model = load("baseline")
```

The proposed estimator is robust to label noise, comprehensive in its coverage, and efficient in its implementation. Taken together, these findings underscore the value of our approach and shed light on a growing body of work on calibration.
