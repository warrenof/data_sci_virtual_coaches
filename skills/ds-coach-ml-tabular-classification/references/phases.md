# Tabular Classification — 14-Phase Diagnostic Rubric

Work through these phases in order. Separate **probability/ranking quality** from **operating decision thresholds**, keep every preprocessing step strictly inside CV folds, and issue a one-line verdict (`CLEARED`, `FLAGGED`, or `BLOCKED`) at the end of every phase.

---

## Phase 1 — EDA: Know Your Classes & Leakage Risks Before Modelling
**Key checks:**
- **Schema & class audit**: `n_rows`, `n_cols`, dtypes, null rates, and exact class prevalence (binary positive rate or multiclass counts).
  - Minority class < 10%? -> Flag **imbalanced target**; raw accuracy is disqualified as a primary metric from this point forward.
- **Duplicate feature-vector analysis**: identical feature vectors with conflicting class labels?
  - If yes -> compute empirical **Bayes error / upper bound** (e.g., optimal group-majority accuracy or minimum achievable log-loss from label entropy within duplicate groups). This is your north star.
- **Leakage-prone column audit**: inspect IDs, timestamps, status flags, and any column that might be recorded *after* the label is determined.
  - Suspected post-outcome column? -> **⛔ Hard stop: verify collection timing before modelling.** Remove or flag immediately.
- **Feature audit**: categorical cardinality, constant/near-constant columns, rare categories with `< 10` rows.
- **Univariate signal scan**: mutual information, univariate AUC, or Cramér's V per feature vs. target.
  - Any single feature achieves univariate ROC-AUC > `0.85` (or explains > 30% deviance)? -> Flag as **dominant feature** (and double-check it is not leakage!).
- **Train vs. evaluation/test distribution check**: prevalence shift, unseen categories, marginal drift.

**Phase clears when:** class prevalence characterised, empirical noise ceiling computed if duplicates exist, post-outcome leakage checked, dominant feature flagged, drift noted.

---

## Phase 2 — CV Design: Before Any Model Runs
**Key checks:**
- Standard tabular classification -> `StratifiedKFold` (5 or 10 folds depending on `n_rows` and minority count).
- Duplicate feature vectors or entity IDs (same customer/patient/device across rows)? -> `StratifiedGroupKFold` (stratify on target, group on entity or feature hash).
- Temporal ordering present? -> Stop and consider switching to `ds-coach-time-series`.

**CV sanity checks (run before fitting any real model):**
- Inspect positive-class rate (or class proportions) in every fold.
  - Any fold prevalence deviates materially from the global rate, or has zero/too few minority examples? -> **⚠️ CV setup is broken.**
- Verify entity/group overlap between train and validation folds is zero when grouping applies.
- Fit dummy **prior-probability baseline** per fold (always predicts training fold class frequencies):
  - Record prior log-loss, Brier score, ROC-AUC (`0.50`), PR-AUC (= positive prevalence), and majority accuracy.
  - Non-uniform dummy log-loss across folds? -> **⚠️ Fold stratification or prevalence imbalance issue.**

**Phase clears when:** stratified/grouped strategy verified, zero leakage overlap confirmed, prior baselines recorded per fold.

---

## Phase 3 — Baseline: Establish the Signal Floor
**Key checks:**
- Fit simplest possible model: regularised Logistic Regression (or shallow tree) on the dominant feature only, default params.
- Record OOF **Log-Loss**, **ROC-AUC**, and **PR-AUC** alongside per-fold standard deviations.
  - Always compare to the Phase 2 prior baseline — warn explicitly if the learner quotes raw accuracy on imbalanced data (e.g., 95% accuracy on a 5% positive rate is trivial).
  - High fold-to-fold variance (e.g., ROC-AUC std > `0.04` or wildly swinging PR-AUC)? -> **⚠️ High variance — check minority count per fold or outlier entities.**
- Add top-N features by mutual info one at a time until marginal gain flattens (e.g., `delta log-loss < 0.002` or `delta ROC-AUC < 0.003`). That marks the **signal floor**.

**Phase clears when:** signal floor established on proper scoring/ranking metrics and feature count at floor noted.

---

## Phase 4 — Encoding & Resampling Discipline
**Key checks:**
- **Encoding**:
  - Linear models (Logistic Regression) -> One-Hot Encoding (OHE) + scaling inside fold pipeline.
  - Tree models -> test Ordinal, Smoothed Target Encoding (`alpha` 10–20, strictly out-of-fold), and OHE/native categoricals in parallel; inspect **per fold**.
  - Target encoding fit on full training set before splitting? -> **⛔ Hard stop: leakage.** Fit inside each CV fold only.
- **Resampling & class imbalance**:
  - Fitting SMOTE, ADASYN, random oversampling, or undersampling *before* CV split? -> **⛔ Hard stop: severe leakage.** Synthetic or duplicated points land in both train and validation folds and wildly inflate scores.
  - Prefer comparing **no resampling + proper metric/threshold** vs. **`class_weight` / `scale_pos_weight`** vs. **strictly in-fold resampling** (inside an `imblearn`/`sklearn` Pipeline).
  - Remember: class weights and resampling **distort predicted probabilities** — plan for calibration in Phase 8 if probabilities matter.

**Phase clears when:** best leakage-safe encoding identified, preprocessing wrapped inside fold pipelines, and resampling decision justified.

---

## Phase 5 — Metric & Imbalance Strategy
*(Consult [references/metrics_and_calibration.md](./metrics_and_calibration.md) for detailed tradeoffs.)*

**Key checks:**
- Explicitly separate two distinct questions:
  1. **Model quality / ranking / probability accuracy** (used during modelling & tuning): Log-Loss, Brier Score, ROC-AUC, or PR-AUC.
  2. **Operating decision metric** (applied in Phase 11 after calibration): precision@k, recall@target FPR, F-beta, MCC, or expected business cost.
- Positive rate < 10% and stakeholders care about false alarms? -> Prefer **PR-AUC** over ROC-AUC (ROC-AUC can look deceptively high when true negatives dominate).
- Probabilities used directly in expected-value decisions, risk tiers, or blending? -> Require a **proper scoring rule** (Log-Loss or Brier Score).

**Phase clears when:** primary modelling metric, secondary sanity metric, and downstream decision metric are explicitly locked.

---

## Phase 6 — Modelling: Structured Complexity Ladder
**Key checks:**
- **Start**: regularised Logistic Regression (L2/ElasticNet) — fast, well-calibrated baseline with genuinely different inductive bias from trees.
- **Add**: LightGBM and XGBoost — with each model's best encoding from Phase 4.
- **Add**: CatBoost — especially strong with high-cardinality or complex categoricals (ordered target statistics).
- Record OOF Log-Loss, ROC-AUC, PR-AUC, per-fold spread, and training time in a comparison table.
- Check headroom vs. empirical Bayes ceiling (if computed in Phase 1). If gains across rungs plateau tightly, stop escalating complexity and inspect calibration/features instead.

**Phase clears when:** complexity ladder complete and comparison table built against Logistic Regression and prior baseline.

---

## Phase 7 — Hyperparameter Tuning: Avoid Pathological Regions
**Key checks:**
- **Coarse grid first**: 20–50 trials, wide ranges, log scale for learning rate and regularisation.
- **Tune on a proper scoring rule** (Log-Loss / Brier) or well-behaved ranking metric (PR-AUC / ROC-AUC) — **never** tune hyperparameters directly on hard thresholded accuracy/F1 unless coupled cleanly with inner CV.
- Plot learning curves for top configs — verify convergence before `n_estimators` limit.
  - Best configs hit `lr < 0.02`? -> **⚠️ Convergence trap — enforce `lr >= 0.02` floor or scale `n_estimators` proportionally.**
- **Fine search**: Bayesian TPE or CMA-ES, 100–300 trials in narrowed space.
- If fine search underperforms coarse grid on OOF -> search space is wrong. Adopt fine params only if gain is meaningful and consistent across folds.

**Phase clears when:** tuned configs validated on CV, no convergence traps, over-tuning risk assessed.

---

## Phase 8 — Probability Calibration
**Key checks:**
- Inspect **reliability diagram** (calibration curve), **Brier Score**, and **Expected Calibration Error (ECE)** on OOF probabilities.
  - Trees, SVMs, Naive Bayes, and class-weighted models frequently produce miscalibrated probabilities even when ROC-AUC is high.
- Compare **uncalibrated** vs. **Platt/sigmoid scaling** vs. **isotonic regression** — fit strictly **out-of-fold** (never on the same data that trained the base classifier, and never on the final test set).
  - Small minority count (< ~1,000 positive examples)? -> Prefer **Platt/sigmoid** over isotonic (isotonic easily overfits small samples).
- Verify ranking order (`ROC-AUC`/`PR-AUC`) is preserved (or improved for blends) while **Log-Loss and Brier Score improve**.

**Phase clears when:** calibration curve inspected, calibration choice validated out-of-fold on Log-Loss/Brier.

---

## Phase 9 — Ensemble: Diversity Audit Before Blending
**Key checks:**
- Compute OOF **log-loss residual correlation** (`y - p_hat`) and/or **rank disagreement** across candidate models — not raw class labels.
  - Pair residual correlation > `0.90`? -> **⚠️ Models are redundant.** Add a genuinely different inductive bias (e.g., regularised Logistic Regression, MLP with embeddings, CatBoost vs. LightGBM).
- Test blending in **probability space** vs. **log-odds (logit) space** — log-odds blending often helps when probabilities are extreme or sharp.
- Optimise blend weights strictly on OOF Log-Loss / Brier; verify weakest model adds value (low residual correlation `< 0.70` with ensemble) before including.

**Phase clears when:** diversity audit complete, blending space chosen, and blend weights validated on OOF.

---

## Phase 10 — Blend Saturation & Feature Engineering
**Key checks:**
- **Blend saturation check**: improve one base model in isolation and compare its gain against the ensemble gain.
  - Blend gain `< 20%` of base model gain? -> **⚠️ Blend is saturated.** Stop optimising that base model; pursue structural diversity or better features.
- **Effective FE budget**: scale to the **minority-class count** (`n_minority / 10` to `n_minority / 20`), not total `n_rows`. With 300 positives in 50,000 rows, you do not have 50,000 rows of signal.
- **Error-driven signal hunting**: inspect the highest log-loss false positives and false negatives (and their residuals within the dominant group).
- Add candidate features one at a time; keep only when OOF proper scoring rule improves consistently across folds.

**Phase clears when:** saturation status recorded and FE budget respected / signal hunting complete.

---

## Phase 11 — Threshold Optimisation & Cost Matrix
**Key checks:**
- Write down the explicit **business or task cost** of a False Positive (FP) vs. False Negative (FN), or capacity constraint (e.g., *"review top 5% of alerts"*).
- Tune the operating threshold (or top-k cutoff) strictly on **OOF calibrated probabilities** — plot precision, recall, F-beta, and expected cost across thresholds to inspect stability (flat plateau vs. brittle spike).
  - Tuning threshold on the final test/holdout set? -> **⛔ Hard stop: test-set leakage.** Lock the threshold on OOF before touching the holdout.
- Check whether the threshold is robust across individual CV folds (do fold-optimal thresholds cluster closely, or jump wildly?).
- For multiclass tasks: consider class-prior multipliers or expected-cost Bayes decision rule instead of blind `argmax`.

**Phase clears when:** operating threshold justified by cost matrix, validated for fold stability, and locked prior to final evaluation.

---

## Phase 12 — Train / Evaluation Gap Diagnosis
**Key checks:**
- Compare OOF metrics -> holdout / public LB (Log-Loss, ROC-AUC, PR-AUC, and thresholded precision/recall).
- Distinguish three distinct shifts:
  1. **Prior (label) shift**: base rate changed between train and evaluation -> recalibration/prior adjustment can help.
  2. **Covariate shift**: feature distributions drifted -> run **adversarial validation** (train vs. eval classifier; AUC > `0.60` indicates measurable shift) and inspect top discriminating features.
  3. **Concept drift**: feature-label relationship changed -> inspect calibration and errors inside key segments.
- Check unseen categories and fraction of affected evaluation rows (`< 1%` rarely explains a large gap).

**Phase clears when:** gap quantified and shift mechanism identified or ruled out.

---

## Phase 13 — Final Model Selection: Choosing What to Ship
**Key checks:**
- Compare candidate calibrated blends on **fold-stable OOF Log-Loss / Brier** (and locked-threshold cost/PR-AUC), never on a single noisy evaluation split.
- Apply the **two-candidate rule**: compare the best calibrated diversity blend against the simplest model within negligible performance delta (e.g., regularised Logistic Regression or single tuned GBM). Default to the simpler model if gains are trivial and operational cost matters.
- *Competition context*: submit diversity-optimised blend alongside any single-split leader and prefer the diversity blend.
- *Coursework / production context*: evaluate the locked model + locked threshold on the untouched holdout set **once**.

**Phase clears when:** final model, calibrator, and operating threshold locked with documented rationale.

---

## Phase 14 — Ceiling & Slice Error Analysis
**Key checks:**
- Compare final OOF to the Phase 1 empirical Bayes ceiling (if computable). Near ceiling with noisy conflicting labels? -> **Stop optimising — investigate label quality instead.**
- Run **slice error analysis** across key subgroups (demographics, regions, categories, tenure buckets, missingness flags):
  - Check both error rates (FP/FN rates) **and** calibration within each slice.
  - A strong global AUC can hide severe failure or bias in an important smaller slice.
- Decide explicitly: ship, collect better labels/features for the worst slice, or reframe the problem.

**Phase clears when:** ceiling understood, subgroup slices audited, and clear ship/iterate decision documented.
