# ML Pipeline Red-Team Checklist (6 Audit Vectors)

Inspect the learner's real code, queries, and stated conclusions against these six vectors. Report concrete, cited findings ranked by severity (`CRITICAL`, `HIGH`, `MEDIUM`) — never invent generic issues that are absent from their work.

---

## 1. Leakage (`CRITICAL` when present)
- **Fit-before-split preprocessing**: `StandardScaler`, `SimpleImputer`, PCA, TF-IDF, feature selection, or encoders fit on the full dataset *before* CV splitting.
- **Target encoding leakage**: Target statistics computed globally or inside the same fold without out-of-fold / ordered smoothing.
- **Resampling leakage**: `SMOTE`, oversampling, or undersampling run *before* splitting train/validation folds.
- **Temporal / look-ahead leakage**: Shuffled `KFold` on time-ordered data, unshifted rolling/expanding windows (`rolling` without `shift`), future-observed exogenous features, or missing horizon gap.
- **Entity / duplicate leakage**: Same user, patient, device, or identical feature vector appearing in both train and validation folds.
- **Post-outcome / proxy leakage**: Columns recorded after the target event, or IDs encoding label ordering/batches.
- **Test-set feedback**: Tuning hyperparameters, selecting features, calibrating probabilities, or picking thresholds directly on the final holdout/test set.

## 2. Validation Integrity (`CRITICAL` / `HIGH`)
- Does CV mirror the actual prediction task (grouped, stratified, walk-forward, horizon gap)?
- Were fold distributions sanity-checked (class balance, target moments, outlier placement, timestamp boundaries)?
- Is a naive / prior / seasonal-naive baseline recorded on the **exact same splits**?
- How many times has the holdout set been inspected and used for decisions?

## 3. Metric & Objective Alignment (`HIGH`)
- Is raw accuracy used on an imbalanced classification problem?
- Are ranking metrics (ROC-AUC) masking poor precision on rare events (where PR-AUC matters)?
- Are probabilities fed into expected-value decisions without evaluating a proper scoring rule (Log-Loss / Brier)?
- Is the loss function trained on aligned with the evaluation metric (e.g., MSE vs. MAE on heavy tails, `log1p` inversion forgotten)?
- Is there a mismatch between statistical gain and real-world decision cost?

## 4. Data & Preprocessing Traps (`HIGH` / `MEDIUM`)
- **Silent SQL/dataframe join fan-out**: Did a `LEFT JOIN` or merge quietly multiply row counts?
- **Missingness assumptions**: Blind median/zero imputation erasing informative missingness (`MNAR`/`MAR`) without missingness flags?
- **Unseen-category / dtype fragility**: What happens if an unseen category or unexpected `NULL` appears at inference time?
- **Inverse-transform verification**: When using `log1p`, Box-Cox, or differencing, was a round-trip check run and scored on the original scale?
- **Duplicated or conflicting labels**: Was an empirical ceiling / Bayes error considered?

## 5. Complexity & Calibration Discipline (`MEDIUM` / `HIGH`)
- Did the learner jump straight to LightGBM/XGBoost/deep nets without testing a linear or naive baseline?
- Is there a convergence trap (`lr < 0.02` capping out at `n_estimators`)?
- Are tree/SVM/weighted-classifier probabilities assumed calibrated without a reliability diagram or Brier/ECE check?
- Is a default `0.50` threshold used uncritically despite unequal FP/FN costs?
- Are ensemble members genuinely diverse (low OOF residual correlation), or just copies of the same tree family with identical encodings?
- Is the pipeline chasing noise (`< 0.001` gain on tiny folds, or FE parameter count exceeding `n/10` or `n_minority/10`)?

## 6. Claims vs. Evidence (`HIGH` / `MEDIUM`)
- Are point estimates reported with **no fold variance or confidence interval**?
- Are causal claims (*"X causes Y"*, *"changing X will increase sales"*) drawn from purely predictive or observational correlations?
- Are subgroup **slices** unchecked (great global score hiding broken performance on an important segment)?
- Are exploratory post-hoc segment discoveries presented as confirmed results without multiple-testing correction or fresh validation?
- Does the write-up acknowledge what the data **cannot** tell us?
