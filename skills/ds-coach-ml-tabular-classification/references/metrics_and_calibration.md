# Classification Metrics, Calibration & Thresholding Reference

Quick reference for coaching Phases 5, 8, and 11 of `ds-coach-ml-tabular-classification`.

---

## Choosing the Right Metric

| Metric | What It Measures | Best Used When | Common Trap |
|---|---|---|---|
| **Log-Loss (Binary / Multi Cross-Entropy)** | Quality & sharpness of predicted probabilities (proper scoring rule) | Model comparison, hyperparameter tuning, ensembling, expected-value decisions | Heavily penalises confident wrong predictions (clip extremes / calibrate first) |
| **Brier Score** | Mean squared error of probabilities (proper scoring rule) | Comparing probability accuracy and calibration side by side | Less sensitive to very confident tail errors than Log-Loss |
| **ROC-AUC** | Probability a random positive ranks above a random negative | Balanced-to-moderately imbalanced ranking independent of threshold | Can look overly optimistic (`> 0.90`) on rare-event datasets because True Negatives dominate FPR |
| **PR-AUC (Average Precision)** | Precision–recall tradeoff across thresholds (baseline = positive rate) | Strongly imbalanced targets (`< 10%` positive) where false positives are costly | Sensitive to class prevalence — never compare PR-AUC across splits with different base rates without adjusting |
| **F1 / F-beta** | Harmonic mean of precision and recall at a **single threshold** | Reporting performance after locking an operating threshold ($\beta > 1$ favours recall; $\beta < 1$ favours precision) | Ignores probability quality and true negatives; unstable if threshold is tuned on noisy validation folds |
| **MCC (Matthews Corr. Coeff.)** | Balanced correlation between predicted & actual binary labels across all 4 quadrants | Single-threshold summary on imbalanced binary datasets | Still threshold-dependent; pair with a ranking/probability metric |
| **Accuracy** | Fraction of all rows predicted correctly | Roughly balanced classes with symmetric FP/FN costs | **Disqualified on imbalanced data** (99% accuracy on 1% positives misses every positive) |

---

## Probability Calibration Methods

| Method | How It Works | Strengths | Watch-Outs |
|---|---|---|---|
| **Platt / Sigmoid Scaling** | Fits a logistic curve over raw scores/logits | Low variance; works well when calibration error is S-shaped or with small positive counts (`< 1,000`) | Too rigid for complex non-monotonic distortions |
| **Isotonic Regression** | Fits a non-parametric monotonic step function | Captures arbitrary monotonic calibration curves | Overfits quickly on small datasets — inspect reliability curve and fit strictly out-of-fold |
| **Temperature Scaling** *(multiclass)* | Single scalar divisor on logits before softmax | Preserves exact rank ordering; very low overfitting risk | Assumes miscalibration is primarily over-/under-confidence |

**Calibration diagnostics:**
- **Reliability diagram**: plot mean predicted probability vs. observed positive fraction across quantile/equal-width bins (check bin sample sizes!).
- **ECE (Expected Calibration Error)**: weighted average gap between predicted confidence and observed accuracy per bin — sensitive to binning choice, so always inspect the plot too.
- **Fit rule**: Calibrate on **out-of-fold predictions** (or a dedicated calibration split) — never on in-sample training predictions and never on the final holdout test set.

---

## Threshold Selection & Cost Matrix

For binary classification with calibrated probability $p = P(y = 1 \mid x)$:

- **Cost-optimal threshold**:
  $$t^* = \frac{C_{\text{FP}}}{C_{\text{FP}} + C_{\text{FN}}}$$
  where $C_{\text{FP}}$ is the cost of acting on a false alarm and $C_{\text{FN}}$ is the cost of missing a true positive (assuming symmetric benefit of TN/TP = 0).
  - Example: If missing a fraud case costs 9× more than reviewing a false alarm, $t^* = \frac{1}{1 + 9} = 0.10$ — **not** `0.50`!
- **Capacity-constrained threshold**: When a team can only investigate $K$ cases per week, evaluate **Precision@K** / **Recall@K** directly instead of fixing an arbitrary probability cutoff.
- **Non-negotiable rule**: Lock thresholds using OOF calibrated probabilities (or explicit analytical costs), verify fold-to-fold stability, and evaluate the locked threshold **once** on the untouched holdout set.
