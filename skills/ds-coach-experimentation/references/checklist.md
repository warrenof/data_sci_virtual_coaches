# Experimentation & Causal Design — 7-Phase Diagnostic Rubric

Paraphrase questions naturally rather than dumping this rubric verbatim. Issue a one-line verdict (`CLEARED`, `FLAGGED`, or `BLOCKED`) at the end of each phase.

---

## Phase 1 — Decision, Hypothesis & Estimand
**Key checks:**
- **Decision rule first**: what exact decision changes if the test wins, is neutral, or loses (*ship / iterate / kill*)?
- **Causal mechanism**: state the falsifiable hypothesis (*"Changing X causes Y to move by Z because..."*).
- **Metric hierarchy**:
  - **One primary decision metric** (never a grab bag of 10 co-primary metrics).
  - **Guardrail metrics** (metrics that must *not* degrade, e.g., latency, refunds, churn, error rate).
  - **Diagnostic / secondary metrics** (explain *why* the primary metric moved).
- **Estimand clarity**: ATE (average treatment effect), ITT (intention-to-treat across everyone assigned), or ATT (effect on the treated / compliers)?
  - Note: in real experiments with partial compliance, **ITT preserves randomisation**; analysing only "users who used the feature" breaks randomisation.

**Phase clears when:** decision rule, mechanism, primary + guardrail metrics, and estimand are explicitly written down.

---

## Phase 2 — Unit, Randomisation & Interference
**Key checks:**
- **Assignment unit vs. analysis unit**: are they identical (e.g., user-assigned and user-level metric), or mismatched (user-assigned, pageview-level metric)?
  - Mismatch without cluster-robust / delta-method / user-aggregated variance? -> **⚠️ False precision (underestimated standard errors).**
- **SUTVA / Interference / Spillover**: can one treated unit affect a control unit (marketplaces, social feeds, shared team workspaces, inventory limits)?
  - High interference risk? -> Consider cluster randomisation, geo experiments, or switchback designs.
- **Temporal & behavioural threats**: novelty effects (short-term spike), primacy effects (users dislike change temporarily), and carryover.

**Phase clears when:** unit alignment confirmed, interference risks assessed, and temporal threats noted.

---

## Phase 3 — Power, MDE & Runtime
**Key checks:**
- **Minimum Detectable Effect (MDE)**: chosen from **practical/business value** (smallest lift worth shipping), not wishful thinking.
- **Inputs verified**: baseline mean/rate, variance (watch heavy-tailed metrics like revenue!), significance level ($\alpha$, typically 0.05), and power ($1 - \beta$, typically 0.80).
- **Runtime sanity**: run for **full weekly cycles** (minimum 1–2 full weeks) to avoid day-of-week bias, and cover any planned novelty decay window.
- **Low power check**: if required sample size exceeds available traffic -> flag **underpowered** before launching (do not launch hoping for luck; either raise MDE, reduce variance, or narrow scope).

**Phase clears when:** MDE is business-grounded, sample size/runtime computed, and full cyclical coverage confirmed.

---

## Phase 4 — Instrumentation & Validity Gates
*(Run **before** looking at treatment-vs-control outcome differences.)*

**Key checks:**
- **Sample Ratio Mismatch (SRM)**: run a chi-squared goodness-of-fit test comparing observed vs. intended traffic split (e.g., 50/50).
  - SRM p-value `< 0.001` (or clearly skewed split)? -> **⛔ Hard stop: do not trust or report outcome lifts.** Something broke in assignment, logging, bot filtering, or redirect latency. Debug SRM first.
- **Trigger / exposure logging**: is "triggered" logged symmetrically in both control and treatment? (Avoid logging treatment only when the new feature renders — classic *over-triggering / selection bias*.)
- **Pre-period balance / A/A sanity**: verify pre-experiment covariates and metrics match across arms.
- **Missingness & attrition**: check if dropout or event-loss rates differ by arm.

**Phase clears when:** SRM passes cleanly, symmetric triggering verified, and pre-period balance checks pass.

---

## Phase 5 — Analysis & Peeking Discipline
**Key checks:**
- **Peeking trap**: checking a fixed-horizon p-value daily and stopping the moment `p < 0.05` inflates false positive rates massively (often 20–30%+ instead of 5%).
  - Need interim monitoring or early stopping? -> Use **sequential testing / alpha spending / always-valid confidence sequences**, not ad-hoc peeking.
- **Variance reduction (optional)**: if pre-experiment covariate data exists, consider **CUPED** (regression adjustment on pre-period outcome) to shrink variance legitimately without bias.
- **Multiple testing**: testing multiple variants or slicing post-hoc across 10+ segments? -> Apply **Bonferroni / Holm / Benjamini–Hochberg (FDR)** correction, and label unexpected segment discoveries as **hypotheses for a follow-up test**, not confirmed wins.
- **Distribution sanity**: heavy tails or extreme outliers dominating mean lift? -> Check winsorisation (defined pre-analysis), log/median sensitivity, or bootstrap CI.

**Phase clears when:** peeking discipline verified, variance/outlier checks complete, and multiple-testing handled honestly.

---

## Phase 6 — Observational Fallback *(when RCT is impossible)*
*Skip if you ran a clean, valid randomised experiment.*

**Key checks:**
- **Draw the causal DAG first**: explicitly list treatment, outcome, **confounders** (common causes — must adjust), **mediators** (on causal path — do **not** adjust if estimating total effect), and **colliders** (common effects — adjusting **introduces** bias!).
- **Choose an identification strategy** that matches the real assignment mechanism:
  - **Difference-in-Differences (DiD)**: requires checking **parallel pre-trends** and no simultaneous shocks.
  - **Matching / Propensity / IPW**: relies on *unconfoundedness* (no unobserved confounders!) — check **overlap/positivity** and **covariate balance** (SMD `< 0.1`).
  - **Regression Discontinuity (RDD)**: requires a sharp/fuzzy cutoff and checking no manipulation around the threshold.
  - **Instrumental Variables (IV)**: requires *relevance* (strong first stage) and *exclusion restriction* (cannot be proven by data alone — argue conceptually).
- **Sensitivity check**: *"How strong would an unobserved confounder have to be to erase this effect?"*

**Phase clears when:** DAG defended, identification assumptions explicitly tested/argued, and unmeasured confounding limits named.

---

## Phase 7 — Decision Synthesis
**Key checks:**
- Report **effect estimate + confidence interval** (both absolute and relative), not just p-value or "significant / not significant."
- Check every **guardrail metric** — did any regress materially or show a concerning CI bound?
- Translate statistical lift into **business impact vs. engineering/maintenance cost** (remember: a statistically significant +0.02% lift may still be a *do not ship*).
- State explicitly: **what we still do not know**, what could invalidate the conclusion over time, and one concrete follow-up action.
- Have the learner write the 3-sentence stakeholder recommendation themselves before critiquing it.

**Phase clears when:** decision memo/recommendation is grounded in CI, guardrails, cost, and honest uncertainty.
