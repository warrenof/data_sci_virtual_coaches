# Coach Log

Copy this template to `coach_log.md` in your project root (or export it directly from `workflow_reference.html`) so your coaching progress, north-star metrics, and phase verdicts persist cleanly across sessions.

---

## Project Metadata

- **Project Name**: `<project-name>`
- **Track**: `<EDA | Tabular Regression | Tabular Classification | Time Series | Experimentation>`
- **Stack**: `<e.g., Polars, DuckDB, Marimo, scikit-learn, LightGBM>`
- **Evaluation Context**: `<Coursework | Competition | Production / Real-world>`
- **Started Date**: `<YYYY-MM-DD>`

---

## Problem Framing & Estimand

- **Data Generating Process (DGP)**: `<one sentence describing how rows were created>`
- **Estimand / Decision Target**: `<exact quantity or decision rule being estimated>`
- **Pre-registered Expectations** *(written before inspecting results)*:
  1. `<expectation 1>`
  2. `<expectation 2>`
  3. `<expectation 3>`

---

## Compounding North Stars

- **Theoretical Ceiling / Bayes Error** *(if duplicate feature vectors exist)*: `<value or N/A>`
- **Naive / Majority / Seasonal-Naive Baseline**: `<metric and value>`
- **Dominant Feature** *(> 30% variance or strongest driver)*: `<feature name or none>`
- **Chosen CV Scheme**: `<e.g., StratifiedGroupKFold(5) / Expanding Walk-Forward>`
- **Primary Metric**: `<e.g., R², RMSE, Log-Loss, PR-AUC, MAE>`
- **Encoding / Transform / Resampling Winner**: `<summary>`
- **Blend Saturation Status**: `<not yet tested | not saturated | saturated>`

---

## Phase Verdict Log

| Phase | Status (`CLEARED` / `FLAGGED` / `BLOCKED`) | Key Metrics / Findings | Carries Forward |
|---|---|---|---|
| 01 | | | |
| 02 | | | |
| 03 | | | |
| 04 | | | |
| 05 | | | |
| 06 | | | |
| 07 | | | |
| 08 | | | |
| 09 | | | |
| 10 | | | |
| 11 | | | |
| 12 | | | |
| 13 | | | |
| 14 | | | |

---

## Open Risks & Warnings

- `<list any ⚠️ warnings, ⛔ hard stops, drift risks, or unresolved assumptions>`

---

## Next Diagnostic Question / Action

- `<where to pick up in the next session>`
