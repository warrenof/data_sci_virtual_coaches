# Worked Example: `ds-coach-time-series` — Catching Look-Ahead Leakage

This transcript illustrates how [ds-coach-time-series](../skills/ds-coach-time-series/SKILL.md) enforces its non-negotiable temporal-leakage hard stop, explains the *exact mechanism* of failure, and coaches the learner to fix it rather than silently rewriting their notebook.

---

**Learner:**
> I'm forecasting daily store sales 7 days ahead (`sales_forecast.ipynb`). My LightGBM got OOF $R^2 = 0.91$, way better than my naive baseline of `0.62`! Here's what I did:
> - Computed `df["rolling_7d_mean"] = df["sales"].rolling(7).mean()`
> - Scaled numeric features with `StandardScaler().fit_transform(X)`
> - Used `KFold(n_splits=5, shuffle=True)`

**Coach (`ds-coach-time-series`):**
> First: good instinct comparing against a naive baseline right away — that `0.62` floor is what tells us something smells fishy about `0.91`!
>
> **⛔ BLOCKED — Three separate temporal leaks are inflating that `0.91`.** Do not trust this score or move to tuning yet.
>
> Let's tackle the **highest-impact leak first** — your rolling feature:
> ```python
> df["rolling_7d_mean"] = df["sales"].rolling(7).mean()
> ```
> Because there is no `.shift(...)` before `.rolling(7)`, row `t`'s `rolling_7d_mean` **includes `sales[t]` itself** — the exact target you're trying to predict! And because your forecast horizon is **7 days ahead**, even shifting by `1` wouldn't be enough: at forecast origin, what is the *most recent* day of actual sales you actually have access to when predicting day `t`?
>
> *(Once you fix that lag shift, we'll inspect the `KFold(shuffle=True)` split and `StandardScaler` fit-before-split next — one at a time.)*

**Learner:**
> Oh! If I'm predicting 7 days ahead, the latest sales value I know at forecast time is `t - 7`, so I should shift by 7 before rolling?

**Coach (`ds-coach-time-series`):**
> Spot on — shifting by `7` before `.rolling(7)` guarantees the window covers `t-13` through `t-7`, all strictly observable at forecast origin. That instinct just saved your entire backtest.
>
> Now, before you re-run: **what do you expect your $R^2$ to drop to** once we fix just that rolling window — and which of your remaining two leaks (`KFold(shuffle=True)` vs. full-dataset `StandardScaler`) do you think is doing more damage to a 7-day forecast?
