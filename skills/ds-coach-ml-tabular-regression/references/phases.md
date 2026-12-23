# Tabular Regression — 14-Phase Diagnostic Rubric

Work through these phases in order. For each phase, ask the key diagnostic questions conversationally, judge the learner's findings against the decision criteria, and issue a verdict (`CLEARED`, `FLAGGED`, or `BLOCKED`) before advancing.

---

## Phase 1 — EDA: Know Your Data Before Modelling
**Key checks:**
- **Schema audit**: `n_rows`, `n_cols`, dtypes, null rates.
- **Target analysis**: skew, kurtosis, outliers, range.
  - If skew > 1.5 -> flag `log1p`/sqrt/Box-Cox for Phase 5 — do not apply yet.
- **Feature audit**: categorical cardinality, binary prevalence, constant/near-constant columns.
- **Duplicate row analysis**: identical feature vectors with different target `y`?
  - If yes -> compute theoretical $R^2$ ceiling: `1 - within_group_var / total_var`.
  - This becomes the north star for all downstream evaluation.
- **Univariate signal scan**: correlation and mutual information per feature vs. target.
  - If any single feature explains > 30% variance -> flag as **dominant feature**; all encoding and CV decisions must account for it.
- **Train vs. evaluation/test feature distribution check**: prevalence shift, unseen categories, marginal drift.

**Phase clears when:** schema understood, target characterised, ceiling computed if applicable, dominant feature identified if present, distribution shift noted.

---

## Phase 2 — CV Design: Before Any Model Runs
**Key checks:**
- Duplicate feature vectors present? -> `GroupKFold` on feature-vector hash.
- No duplicates? -> Standard `KFold` or binned `StratifiedKFold`.
- Dominant categorical feature? -> `StratifiedGroupKFold`.

**CV sanity checks (run before fitting any real model):**
- Plot target distribution per fold: mean, std, min, max.
- Plot dominant feature distribution per fold (if present).
- Any fold mean deviating > 2x std from grand mean? -> **⚠️ CV setup is broken.**
- Fit null model per fold (predict fold mean): OOF $R^2$ should be $\approx 0$.
- Null $R^2$ non-uniform across folds? -> **⚠️ CV setup is broken.**

**Phase clears when:** fold strategy confirmed, sanity checks pass, null model behaves cleanly.

---

## Phase 3 — Baseline: Establish the Signal Floor
**Key checks:**
- Fit simplest possible model: dominant feature only, no tuning.
- Record OOF $R^2$ and per-fold variance.
  - OOF std across folds > 0.05? -> **⚠️ High variance — investigate CV or data issue before blaming the model.**
- Add top-N features by mutual information one at a time:
  - Keep adding while $\Delta R^2$ per feature > 0.005.
  - Stop when $\Delta R^2$ drops below — that is the **signal floor**.

**Phase clears when:** signal floor established and feature count at floor recorded.

---

## Phase 4 — Encoding Strategy: The High-Leverage Decision
**Key checks:**
- **Tree-based models**: test Ordinal, Smoothed Target Encoding (`alpha` 10–20, fit strictly inside each fold), and One-Hot Encoding (OHE) in parallel.
- **Linear models**: OHE only — ordinal scale is meaningless.
- **Neural models**: embedding layer for high cardinality, OHE for low cardinality.
- Compare OOF $R^2$ per encoding — inspect **per fold**, not just the average.
  - Ordinal beats TE on the dominant feature? -> **⚠️ Model is reconstructing group structure from binary proxies.** Inspect feature importance for proxy features; note this may be the performance ceiling for this model family.
  - TE winning -> verify smoothing parameter (`alpha` 10–20 is a typical starting point) and verify strictly out-of-fold computation.

**Phase clears when:** best encoding identified per model family and proxy risk assessed.

---

## Phase 5 — Target Transformation: When and Why
**Key checks:**
- Skew > 1.5 flagged in Phase 1? If not, skip this phase.
- If yes: apply `log1p`, refit the exact same model, compare OOF (on the original target scale after `expm1`).
  - $\Delta R^2 > 0.002$ or RMSE visibly better? -> Adopt log transform (remember to invert predictions before scoring).
  - No meaningful gain? -> Model handles skew natively; do not force a transform.
- If transform adopted: check within-group residual skew.
  - Worse after log? -> Possible Simpson's Paradox — group-specific transforms may be needed.

**Phase clears when:** transform decision made, inverted metrics verified, and within-group residuals checked.

---

## Phase 6 — Modelling: Structured Complexity Ladder
*(Consult [references/algorithms.md](./algorithms.md) for algorithm tradeoffs and library notes.)*

**Key checks:**
- **Start**: `sklearn` GradientBoostingRegressor (or HistGBM), default params — fast, predictable baseline.
- **Add**: LightGBM and XGBoost — test with each model's best encoding from Phase 4.
- **Add**: CatBoost if categoricals are complex — native ordered target encoding; test raw `y` vs. log `y`.
- Record OOF $R^2$, per-fold scores, and training time in a comparison table.
  - Any model within `0.005` of theoretical $R^2$ ceiling? -> **Near the noise floor.** Flag clearly and do not over-invest in complexity.

**Phase clears when:** complexity ladder complete and comparison table built.

---

## Phase 7 — Hyperparameter Tuning: Avoid Pathological Regions
**Key checks:**
- **Coarse grid first**: 20–50 trials, wide ranges, log scale for learning rate.
- Plot learning curves for top configs — do trees converge before the `n_estimators` limit?
  - Best configs have `lr < 0.02`? -> **⚠️ Convergence trap — set `lr` floor >= 0.02 or scale `n_estimators` proportionally.**
- **Fine search**: Bayesian TPE or CMA-ES, 100–300 trials in narrowed space.
- **Validate**: if fine search is worse than coarse grid, the search space is mis-specified.
  - Fine search gain > `0.003` $R^2$? -> Adopt. Otherwise coarse grid was sufficient.

**Phase clears when:** tuning complete, best params validated, over-investment risk assessed.

---

## Phase 8 — Ensemble: Diversity Audit Before Blending
**Key checks:**
- Compute **OOF residual correlation matrix** — residuals (`y - y_hat`), not raw predictions.
  - Any pair residual correlation > `0.90`? -> **⚠️ Models are redundant — blending will not help.** Seek genuinely different inductive bias (linear/Ridge, hierarchical Bayesian, neural/MLP, rule-based).
- If blend is worthwhile: weighted average starting from equal weights.
- Grid-search or optimise blend weights to minimise OOF MSE (note: optimal weights rarely match individual accuracy ranks).
- Test whether adding the weakest model improves OOF:
  - OOF residual correlation `< 0.70` with ensemble -> include even if individually weaker.
  - Above `0.70` -> exclude (redundant, not diverse).

**Phase clears when:** diversity audit complete and blend weights determined.

---

## Phase 9 — Blend Saturation Diagnosis
**Key checks:**
- Improve one base model in isolation and record its $\Delta$ OOF.
- Recompute ensemble OOF with the improved base model.
  - Blend gain `< 20%` of the single model's gain? -> **⚠️ Blend is saturated** — other models already cover that signal. Stop tuning that base model; either seek structural diversity or accept the current ceiling.
  - Not saturated? -> Continue improving base models.

**Phase clears when:** saturation status known for each base model.

---

## Phase 10 — Feature Engineering: Signal Hunting
**Key checks:**
- Estimate supportable FE parameter budget: `n / 10` to `n / 20` rule of thumb.
- Compute within-dominant-group residuals.
- Correlate candidate binary/interaction features with **residuals**, not raw `y`.
  - Residual correlation > `0.15`? -> Candidate interaction found; test within-group rather than globally.
  - No correlations above threshold? -> Candidate features add little beyond what trees already capture.
- Add interaction features one at a time and measure OOF delta per feature:
  - $\Delta R^2 > 0.001$ per feature -> keep and continue.
  - Below threshold -> stop (you are fitting noise).

**Phase clears when:** FE budget exhausted or signal hunting complete.

---

## Phase 11 — Post-Processing: High Risk, Handle With Care
**Key checks:**
- **Exact matched training feature groups in test/holdout?**
  - Check group size:
    - Group size $\ge 30$ -> group mean *may* beat the model; validate on holdout before applying.
    - Group size `< 30` -> **⛔ Hard stop: do not replace predictions.** Group-mean variance exceeds model variance below ~30 rows.
- **Pseudo-labelling tempting?**
  - Only consider if model accuracy/fit is very high (> 0.90) AND clear distribution shift exists — and use high-confidence predictions only (> 0.80).
  - Otherwise -> **⛔ Hard stop: skip.** OOF gains will be artificially inflated while true holdout / private LB drops.

**Phase clears when:** post-processing decision made and risk explicitly acknowledged.

---

## Phase 12 — Train / Evaluation Gap Diagnosis
**Key checks:**
- Measure OOF $R^2$ -> holdout / public LB degradation (typical expected gap: `0.005–0.015`).
  - Gap > `0.015`? -> Investigate distribution shift before tuning further.
- Compare train vs. evaluation/test feature prevalence: binary rates, categorical frequencies, target/proxy moments.
  - Dominant feature has unseen categories in test? -> Verify TE fallback to global mean and prefer smoothed TE to dampen variance.
  - No unseen categories? -> Run a two-sample drift check (e.g., adversarial validation or Maximum Mean Discrepancy) to locate the drifting feature subspace.
- Quantify impact: what fraction of evaluation rows are affected? If `< 1%`, the gap has another cause (e.g., CV leakage).

**Phase clears when:** evaluation gap characterised and root cause identified or ruled out.

---

## Phase 13 — Final Model Selection: Choosing What to Ship
**Key checks:**
- Review the OOF residual correlation table across all candidate models.
- Select the blend that minimises **OOF MSE** — not the model that happens to spike highest on a single holdout or public leaderboard split.
  - Single-split leader has high OOF residual correlation with other models? -> **⚠️ Likely overfitting that split — lower its weight.**
  - Leader has genuinely low residual correlation and consistent per-fold gains? -> Higher weight justified.
- *Competition context*: submit two blends (one public-LB-optimised, one diversity-optimised) and pick the **diversity blend** as the primary final submission.
- *Coursework / production context*: lock the diversity-optimised blend on CV before running the final untouched holdout evaluation once.

**Phase clears when:** final model/blend selected with documented rationale.

---

## Phase 14 — Ceiling Analysis: Know When to Stop
**Key checks:**
- Compare best OOF to the Phase 1 theoretical $R^2$ ceiling (and perform the *simplest model test*: if a plain GBM with ordinal encoding and `log(y)` is within `0.005` of your best ensemble, complexity was never the constraint).
  - Gap to ceiling `< 0.05`? -> **Noise-floor territory.** Remaining gap is largely irreducible; stop optimising and ship.
  - Gap > `0.05`? -> Diagnose irreducible noise vs. closable signal.
- Fit model to non-duplicate rows only and inspect residual distribution shape:
  - Residual variance scales with group mean? -> **Heteroscedasticity** — group-specific transforms or Weighted Least Squares (WLS) may help.
  - Noise is uniform across groups? -> Gap is likely closable with better feature engineering or additional data.

**Phase clears when:** ceiling understood and clear stop-or-continue decision documented.
