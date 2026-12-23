# Time Series Regression — 14-Phase Diagnostic Rubric

Work through these phases in order. Never let any step pass without explicitly checking temporal order and inference-time availability. Issue a one-line verdict (`CLEARED`, `FLAGGED`, or `BLOCKED`) at the end of every phase.

---

## Phase 1 — EDA: Know Your Series Before Modelling
**Key checks:**
- **Structure audit**: single series, panel (`n_series`, length distribution), or multivariate? -> Determines Phase 2 CV strategy and must be pinned down first.
- **Frequency and regularity**: fixed interval or irregular timestamps? Missing timestamps or gaps? -> Irregular spacing changes lag construction and may require resampling before building lags.
- **Horizon required**: one-step, fixed multi-step, or variable? -> Determines Phase 6 modelling strategy (direct vs. recursive vs. multi-output).
- **Target analysis**: trend, seasonality (and exact period), skew, outliers, range.
  - If skew > 1.5 -> flag `log1p`/sqrt/Box-Cox for Phase 5 — do not apply yet.
  - If trend present -> note whether stochastic or deterministic (guides differencing vs. trend features).
- **Stationarity check**: ADF and/or KPSS test on target.
  - Non-stationary with no differencing planned? -> Flag: model will need trend/level features or explicit differencing, not just raw lags.
- **Autocorrelation structure**: ACF/PACF plots — which lags carry real signal? First-pass answer to how far back the model needs to look.
- **Panel-specific duplicate check**: identical/near-identical series features with different targets?
  - If yes -> compute theoretical $R^2$ ceiling `1 - within_group_var / total_var` as evaluation north star.
- **Univariate signal scan**: correlation and mutual info of lagged/exogenous features vs. target.
  - Single lag or exogenous feature explains > 30% variance? -> Flag as **dominant feature**; handle encoding and leakage checking with extra care.
- **Train vs. evaluation window regime check**: does the test/backtest period contain a regime the training window never saw (new seasonality, structural break, level shift)?

**Phase clears when:** structure and horizon pinned down, cadence/gaps understood, target characterised (trend, seasonality, stationarity), ceiling computed if applicable, dominant feature identified, regime shift noted.

---

## Phase 2 — CV Design: Before Any Model Runs
**Key checks:**
- **Never shuffle time.** Standard `KFold` is a leakage bug here — ask the learner to justify explicitly how their split preserves temporal order.
- **Single series** -> expanding-window (walk-forward) or rolling-window time-series split. State growth/roll rules explicitly.
- **Panel data** -> combine walk-forward time splits with series-ID discipline: every fold's training window must end strictly before that fold's validation window begins across the entire panel.
- **Multi-step horizon** -> confirm the embargo/gap matches deployment reality: predicting $h$ steps ahead requires a gap $\ge h$ (or strict origin-based feature construction) so near-future targets do not leak into lag features.

**CV sanity checks (run before fitting any real model):**
- Plot target distribution per fold: mean, std, min, max, and exact timestamp range.
- Assert programmatically that no validation row has a timestamp $\le$ any training row in the same fold.
- Any fold mean deviating > 2x std from grand mean, or spanning an unrepresentative regime? -> **⚠️ CV setup is broken or split is unrepresentative.**
- Fit null model per fold (expanding/rolling mean -> OOF $R^2 \approx 0$) **and** record a naive persistence baseline (lag-1) alongside it — persistence is the real floor, not zero.
- Null $R^2$ or naive baseline wildly non-uniform across folds? -> **⚠️ CV setup is broken or an unaccounted regime shift exists.**

**Phase clears when:** fold strategy confirmed leakage-safe, horizon gap verified, sanity checks pass, null and naive baselines recorded per fold.

---

## Phase 3 — Baseline: Establish the Signal Floor
**Key checks:**
- Fit simplest baseline first: **naive persistence** (last value) and **seasonal naive** (if seasonality was confirmed in Phase 1). This is mandatory — beating a global mean is trivial; beating seasonal naive is the real bar.
- Next: dominant lag/feature only, no tuning.
- Record OOF $R^2$ (or project RMSE/MAE) and per-fold variance.
  - OOF std across folds > `0.05` (or metric equivalent)? -> **⚠️ High variance — investigate CV or regime shifts before blaming the model.**
- Add top-N lag/rolling/exogenous features by mutual info one at a time:
  - Keep adding while $\Delta R^2 > 0.005$ per feature.
  - Stop when delta drops below — that is the **signal floor**.

**Phase clears when:** naive and seasonal-naive baselines recorded, signal floor established relative to them, feature count at floor noted.

---

## Phase 4 — Feature Construction Strategy: The High-Leverage Decision
**Key checks:**
- **Lag features**: chosen from Phase 1 ACF/PACF and valid for the required horizon, not guessed.
- **Rolling window features** (mean, std, min, max): window sizes justified by seasonality period or domain logic, computed strictly on past observations (`shift` before `rolling`).
- **Calendar / seasonal features**: day-of-week, month, holiday flags, Fourier terms matched to Phase 1 period.
- **Exogenous features**: known at forecast origin, or only observed in hindsight?
  - Any exogenous feature unavailable at inference time -> **⛔ Hard stop: temporal leakage bug.** Remove or lag appropriately before modelling.
- **High-cardinality categoricals** (panel ID, store ID, etc.): compare Ordinal, Smoothed Target Encoding computed strictly on past data per fold, and OHE.
  - Target encoding computed on the full series before splitting? -> **⛔ Hard stop: leakage.** Recompute per fold strictly from data prior to the validation window.
- Compare OOF scores per feature set **per fold**, not just on the mean.

**Phase clears when:** feature set finalised, every feature verified available at forecast origin, encoding confirmed leakage-safe per fold.

---

## Phase 5 — Target Transformation: When and Why
**Key checks:**
- Skew > 1.5 or non-stationarity flagged in Phase 1? If neither, skip.
- **Non-stationary**: choose deliberately between differencing vs. modelling level directly with trend features (they imply different downstream features).
- **Skewed**: test `log1p`, refit same model, compare OOF on the **original scale** (after `expm1` and/or un-differencing).
  - $\Delta R^2 > 0.002$ or RMSE visibly improved? -> Adopt transform.
- **Mandatory round-trip check** (if differenced or transformed): invert a known sample and verify exact reconstruction before trusting any downstream metric.
- Check within-group or within-regime residual skew after transform:
  - Worse in specific regimes? -> Regime- or group-specific transforms may be needed.

**Phase clears when:** transform decision validated on original scale and inversion logic verified via round-trip test.

---

## Phase 6 — Modelling: Structured Complexity Ladder
**Key checks:**
- **Start**: naive / seasonal-naive -> simple statistical model appropriate to structure (ETS or ARIMA-family for single series; simple lag GBM for panel/tabularized series).
- **Add**: LightGBM and XGBoost with engineered lag/rolling/calendar features (typically strongest for tabularized/panel time series).
- **Add**: CatBoost if panel categoricals are complex.
- **Multi-step horizon strategy**: commit explicitly to **direct** (one model per step), **recursive** (feeding predictions back in), or **multi-output**, and state the accepted tradeoff (recursive compounds error; direct multiplies model count).
- Record OOF score, per-fold scores, and training time in a comparison table alongside naive/seasonal-naive baselines.
  - Any model within `0.005` of theoretical $R^2$ ceiling? -> **Near the noise floor.** Flag clearly and stop adding complexity.

**Phase clears when:** complexity ladder complete, horizon strategy explicit, comparison table built against baselines.

---

## Phase 7 — Hyperparameter Tuning: Avoid Pathological Regions
**Key checks:**
- **Coarse grid first**: 20–50 trials, wide ranges, log scale for learning rate.
- Plot learning curves for top configs — do trees converge before `n_estimators`?
  - Best configs have `lr < 0.02`? -> **⚠️ Convergence trap — set `lr` floor >= 0.02 or scale `n_estimators` proportionally.**
- **Leakage check on tuning loop**: verify hyperparameter search uses the exact walk-forward CV from Phase 2 — not a shuffled or single static validation split.
- **Fine search**: Bayesian TPE or CMA-ES, 100–300 trials in narrowed space.
- **Validate**: if fine search is worse than coarse grid, the search space is wrong.
  - Fine search gain > `0.003` $R^2$? -> Adopt. Otherwise coarse grid was sufficient.

**Phase clears when:** tuning complete on leakage-safe walk-forward CV, best params validated, over-investment risk assessed.

---

## Phase 8 — Ensemble: Diversity Audit Before Blending
**Key checks:**
- Compute **OOF residual correlation matrix** (residuals, not predictions) **per fold** to check temporal stability, not only in aggregate.
  - Any pair residual correlation > `0.90`? -> **⚠️ Models are redundant.** Seek a genuinely different inductive bias (statistical TS model vs. GBM vs. linear with strong seasonal/Fourier features).
- If blend is worthwhile: weighted average starting from equal weights.
- Optimise blend weights to minimise OOF error (weights rarely mirror individual accuracy ranks).
- Test whether adding the weakest model helps:
  - OOF residual correlation `< 0.70` with ensemble -> include even if individually weaker.
  - Above `0.70` -> exclude (redundant).

**Phase clears when:** diversity audit (including fold-stability check) complete and blend weights determined.

---

## Phase 9 — Blend Saturation Diagnosis
**Key checks:**
- Improve one base model in isolation and record its $\Delta$ OOF.
- Recompute blend OOF with the improved model.
  - Blend gain `< 20%` of the base model's gain? -> **⚠️ Blend is saturated.** Stop tuning that base model; seek structural diversity or accept the current ceiling.
  - Not saturated? -> Continue improving base models.

**Phase clears when:** saturation status known for each base model.

---

## Phase 10 — Feature Engineering: Signal Hunting
**Key checks:**
- Estimate supportable FE budget: `n / 10` to `n / 20` rule of thumb, **adjusted downward** when strong autocorrelation reduces effective sample size.
- Compute within-regime or within-dominant-group residuals.
- Correlate candidate lag/rolling/interaction features with **residuals**, not raw `y`.
  - Residual correlation > `0.15`? -> Candidate found; test on walk-forward CV, never a static holdout.
  - None above threshold? -> Candidates add little beyond native model splits.
- Add features one at a time, measure OOF delta, and **re-verify inference-time availability for every single new feature** (this check never lapses):
  - $\Delta R^2 > 0.001$ per feature -> keep and continue.
  - Below threshold -> stop (fitting noise).

**Phase clears when:** FE budget exhausted or signal hunting complete, with every addition leakage-checked.

---

## Phase 11 — Post-Processing: High Risk, Handle With Care
**Key checks:**
- **Recursive multi-step forecasting in use?** Inspect OOF error growth across horizon steps: roughly linear or blowing up?
  - Disproportionate blow-up -> **⛔ Hard stop: recursive strategy is unstable at this horizon.** Switch to direct/multi-output or clip/dampen recursive inputs.
- **Matched series in test (panel case)?**
  - Group size $\ge 30$ observations -> group-level statistical forecast may beat the ML model; validate on holdout first.
  - Group size `< 30` -> **⛔ Hard stop: do not replace predictions.** Group statistics are too noisy below ~30 observations.
- **Pseudo-labelling / self-training on predicted future values tempting?**
  - **⛔ Hard stop: skip** unless backed by a rigorously justified semi-supervised design. Training on your own forecasts compounds error and inflates OOF while failing live/private evaluation.

**Phase clears when:** post-processing decision made, risk acknowledged, and recursive error stability verified if applicable.

---

## Phase 12 — Train / Evaluation Gap Diagnosis
**Key checks:**
- Measure OOF error -> holdout / public LB degradation (ask the learner what gap they expected for this horizon length before judging it).
  - Gap larger than expected? -> Investigate **regime shift first**, not model tuning — temporal gaps are usually regime problems, not variance problems.
- Compare train vs. evaluation window: has trend, seasonality amplitude, or volatility shifted?
  - Structural break present? -> Assess whether training spans the break and whether recency weighting or shorter rolling windows help.
- Quantify what fraction of the evaluation period is affected; if small, look for another root cause (e.g., hidden leakage or feature drift).

**Phase clears when:** gap characterised and regime shift confirmed or ruled out.

---

## Phase 13 — Final Model Selection: Robustness Across Regimes
**Key checks:**
- Inspect the OOF residual correlation table across folds/time for stability.
- Choose the blend minimising **OOF error across folds** — not the model that peaks on a single window or public LB split.
  - Single-window leader has high residual correlation or excels in only one regime? -> **⚠️ Likely overfitting that window — reduce its weight.**
  - Leader holds up consistently across regimes? -> Higher weight justified.
- *Competition context*: submit two blends (window-optimised vs. diversity/robustness-optimised) and select the robustness blend as primary unless deployment explicitly matches the optimised window.
- *Coursework / live context*: lock the fold-robust diversity blend prior to final untouched holdout evaluation.

**Phase clears when:** final model/blend selected with documented rationale.

---

## Phase 14 — Ceiling Analysis: Know When to Stop
**Key checks:**
- Compare best OOF against both the Phase 1 theoretical $R^2$ ceiling (if computed) and the irreducible noise implied by naive/seasonal-naive variance.
  - Gap to ceiling `< 0.05`? -> **Noise-floor territory.** Stop optimising and ship.
  - Gap > `0.05`? -> Separate irreducible noise from closable signal.
- Inspect residual shape over time and across regimes:
  - Residual variance scales with level or volatility regime? -> **Heteroscedasticity** — regime/group transforms, WLS, or volatility modelling may help.
  - Noise is uniform across time? -> Gap is likely closable with better feature engineering or external signals.

**Phase clears when:** ceiling understood and clear stop-or-continue decision documented.
