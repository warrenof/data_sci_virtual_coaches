# Tabular Regression Algorithms Reference

Extracted from `workflow_reference.html` for on-demand coaching during Phase 6 (Modelling Ladder) and Phase 8 (Ensemble Diversity Audit).

---

## Tree-Based & Ensembles

### Gradient Boosting (GBM / LightGBM / XGBoost / CatBoost)
*Sequential ensemble of shallow trees, each correcting residuals of the last.*
- **Strengths**: Strong out-of-the-box on tabular data; sequential splits reconstruct group sub-structure even from ordinal-encoded categoricals; interpretable feature importance.
- **Weaknesses**: Slow on large datasets (classic sklearn GBM); sensitive to `lr` / `n_estimators` coupling (convergence trap); classic GBM lacks native categorical handling.
- **Use when**: Dominant categorical signal + ordinal encoding outperforms TE; small-to-medium tabular datasets ($n < 100\text{k}$); often defines the per-model performance ceiling.
- **Libraries**:
  - `sklearn GBM` (`GradientBoostingRegressor`): Reference implementation; predictable, best for $n < 50\text{k}$.
  - `HistGBM` (`HistGradientBoostingRegressor`): Faster histogram variant with native categorical support.
  - `LightGBM`: Leaf-wise growth, histogram binning, native categoricals; fastest on large data.
  - `XGBoost`: Level-wise growth, strong L1/L2 regularisation, robust defaults.
  - `CatBoost`: Ordered target encoding built in; strongest for many/complex categoricals with minimal leakage risk.

### Random Forest
*Bagging ensemble of deep, independent decision trees with random feature subsets.*
- **Strengths**: Robust to overfitting via variance averaging; parallelisable; stable feature importance; uncertainty estimates via tree variance.
- **Weaknesses**: Usually weaker than boosting on tabular benchmarks; memory-heavy; poor extrapolation beyond training range; does not learn iteratively from residuals.
- **Use when**: Fast robust baseline, noisy features, quick prediction intervals, or diversity-adding ensemble member.
- **Libraries**: `sklearn` (`RandomForestRegressor`, `ExtraTreesRegressor` as a faster, higher-randomness blend candidate); `ranger` (R) for cross-language benchmarking.

### Decision Tree
*Single tree recursively partitioning feature space to minimise a split criterion (e.g., MSE).*
- **Strengths**: Fully interpretable; handles mixed types natively; fast; great diagnostic tool for discovering natural splits and interactions.
- **Weaknesses**: High variance; poor generalisation without heavy pruning; consistently outperformed by ensembles.
- **Use when**: Interpretability is primary, or as an EDA diagnostic to inspect natural interactions before modelling.
- **Libraries**: `sklearn` (`DecisionTreeRegressor` — control variance with `max_depth`, `min_samples_leaf`).

### Stacking / Meta-Learning
*A meta-learner (often Ridge) trained on OOF predictions of diverse base models.*
- **Strengths**: Learns optimal or non-linear combinations of base models; can weight models differently across regions; resists blend saturation when base models are truly diverse.
- **Weaknesses**: Meta-learner can overfit OOF predictions with few models or small $n$; requires strict CV discipline; adds complexity.
- **Use when**: 4+ genuinely diverse base models exist and fixed blend weights plateau. Keep the meta-learner simple (Ridge or shallow GBM).
- **Libraries**: `sklearn` (`StackingRegressor`), `mlxtend` (`StackingCVRegressor`), `vecstack`.

---

## Linear Models

### Ridge / Lasso / ElasticNet
*Linear regression with L2 (Ridge), L1 (Lasso), or combined (ElasticNet) regularisation.*
- **Strengths**: Extremely fast; interpretable coefficients; Ridge handles multicollinearity smoothly; Lasso performs feature selection; **structurally different residuals from trees** — high ensemble diversity value.
- **Weaknesses**: Cannot capture non-linear interactions without explicit feature engineering; requires OHE for categoricals; struggles with heterogeneous group signals.
- **Use when**: Signal is roughly linear, high-dimensional ($p \gg n$), as a diversity-adding blend component, or as a stacking meta-learner.
- **Libraries**: `sklearn` (`Ridge`, `Lasso`, `ElasticNet`, `RidgeCV`, `LassoCV`); `glmnet` (R).

---

## Bayesian & Causal Models

### Bayesian Ridge / ARD
*Bayesian linear regression with priors on weights; ARD learns per-feature shrinkage automatically.*
- **Strengths**: Full predictive posterior (native uncertainty quantification); automatic regularisation without tuning $\alpha$; ARD performs automatic feature selection.
- **Weaknesses**: Still linear without explicit FE; slower than Ridge; Gaussian priors struggle with heavy-tailed targets unless transformed.
- **Use when**: Uncertainty quantification is needed alongside point predictions, or high-dimensional data benefits from per-feature shrinkage.
- **Libraries**: `sklearn` (`BayesianRidge`, `ARDRegression`), `PyMC` (custom priors).

### Gaussian Process Regression (GPR)
*Non-parametric Bayesian prior over functions updated with observed data.*
- **Strengths**: Best-in-class predictive uncertainty; encodes domain structure via kernel choice; smooth interpolation.
- **Weaknesses**: $O(n^3)$ training and $O(n^2)$ memory — impractical past $n \approx 5{,}000$; kernel choice is non-trivial; degrades in high dimensions.
- **Use when**: $n < 2{,}000$ and uncertainty is critical, scientific modelling with known kernels, or Bayesian optimisation surrogates.
- **Libraries**: `sklearn` (`GaussianProcessRegressor`), `GPyTorch` (GPU + sparse inducing points up to $n \approx 100\text{k}$), `GPflow`.

### Hierarchical Bayesian Model
*Probabilistic model with group-level and individual-level parameters sharing strength across groups.*
- **Strengths**: Purpose-built for dominant grouping categoricals; partial pooling shrinks noisy small groups toward the global mean; full posterior over group effects; **genuinely different inductive bias from GBMs**.
- **Weaknesses**: Requires probabilistic programming (PyMC/Stan); slower MCMC sampling; slower iteration cycle than sklearn.
- **Use when**: A dominant categorical acts as a grouping variable with uneven/small group sizes, you want group vs. within-group variance decomposition, or you need strong structural diversity in an ensemble.
- **Libraries**: `PyMC` (NUTS + ArviZ), `bambi` (high-level mixed-effects syntax on PyMC — easiest entry point), `Stan` / `cmdstanpy`.

### Causal / Structural Model
*Causal DAG-based estimation of intervention effects rather than predictive associations.*
- **Strengths**: Estimates what *changing* a feature actually moves; forces explicit causal assumptions; handles confounders systematically.
- **Weaknesses**: Requires a credible causal DAG; not a plug-and-play predictor; returns causal effect estimates rather than predictive $R^2$.
- **Use when**: Stakeholders ask *"why"* or *"what should we change?"* rather than *"what will happen?"*, or predictive accuracy has plateaued and actionable levers matter more.
- **Libraries**: `DoWhy` (+ `EconML`), `CausalML`, `pgmpy`.

---

## Instance-Based & Kernel Models

### K-Nearest Neighbours (KNN)
*Predicts by averaging target values of the $k$ closest training observations.*
- **Strengths**: Non-parametric; adapts to local/multimodal structure; intuitive sanity check.
- **Weaknesses**: Slow prediction at scale; curse of dimensionality; very sensitive to scaling and irrelevant features.
- **Use when**: Low-dimensional feature space (or post-dimensionality-reduction) where local neighbourhood geometry is genuinely meaningful. Avoid without strong feature selection and scaling.
- **Libraries**: `sklearn` (`KNeighborsRegressor` with BallTree/KDTree), `faiss`, `annoy`.

### Support Vector Regression (SVR)
*Fits a hyperplane or kernel-mapped surface within an $\varepsilon$-insensitive tube.*
- **Strengths**: Works well in high-dimensional/sparse spaces; kernel trick captures non-linearity; sparse support-vector representation.
- **Weaknesses**: $O(n^2)$ to $O(n^3)$ scaling; requires feature scaling; sensitive to $(C, \varepsilon, \gamma)$; rarely beats GBMs on tabular data.
- **Use when**: $n < 10\text{k}$ after exhausting tree options, or sparse/text-like features (`LinearSVR`).
- **Libraries**: `sklearn` (`SVR`, `LinearSVR`), `libsvm`.

---

## Neural Models

### Neural Network (MLP)
*Stacked fully connected layers with non-linear activations and optional entity embeddings.*
- **Strengths**: Learns complex non-linear interactions automatically; entity embeddings handle high-cardinality categoricals cleanly; scales to very large $n$.
- **Weaknesses**: Rarely beats well-tuned GBMs on tabular data with $n < 50\text{k}\text{–}100\text{k}$; requires normalisation and careful tuning; slower iteration.
- **Use when**: $n > 100\text{k}$ with high-cardinality categoricals, auxiliary pre-training data exists, or as a structurally diverse blend member after GBMs plateau.
- **Libraries**: `PyTorch`, `FastAI tabular` (easiest entry point with entity embeddings), `Keras/TensorFlow`.

### TabNet
*Sequential attention-based neural architecture selecting feature subsets at each decision step.*
- **Strengths**: Built-in feature-level attention masks for interpretability; sparse feature selection; different inductive bias from trees.
- **Weaknesses**: Usually trails tuned GBMs on small tabular datasets; sensitive to batch size and learning rate schedule.
- **Use when**: Large tabular datasets where GBMs have plateaued and neural interpretability or ensemble diversity is valuable.
- **Libraries**: `pytorch-tabnet`; consider `FastAI tabular` as a more practical baseline first.
