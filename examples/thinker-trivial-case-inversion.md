# Worked Example: `ds-coach-thinker` — Trivial Case Inversion on a Churn Project

This transcript illustrates how [ds-coach-thinker](../skills/ds-coach-thinker/SKILL.md) diagnoses the problem type first, pushes back on product-thinking shortcuts, runs **Trivial Case Inversion**, and closes with the two-sentence habit takeaway.

---

**Learner:**
> I'm starting a B2B SaaS churn prediction project for my coursework. I've got billing events, support tickets, and product usage logs. I want to kick off an XGBoost model right away to hit high accuracy, but I feel overwhelmed deciding what features to build.

**Coach (`ds-coach-thinker`):**
> Hold off on XGBoost for five minutes. Before doing anything else: **is this a block, a decision, a scoping problem, or a conceptual gap?**

**Learner:**
> Definitely a scoping problem — I'm not even sure what "good" looks like yet.

**Coach (`ds-coach-thinker`):**
> Good catch. Because this is scoping, I'm going to use **Trivial Case Inversion**: strip away every messy constraint to find the single one that actually makes the project hard.
>
> Also, quick check on your product instincts transferring here: in B2B SaaS strategy, teams love talking loosely about "churn risk." In modelling, vague definitions quietly ruin everything.
>
> Imagine the problem were trivially easy — every customer who was going to churn literally sent a calendar invite 30 days ahead saying *"cancelling soon."* Now restore **one constraint** from your real dataset: what is the very first thing that makes this hard again?

**Learner:**
> Probably that I don't know *when* a customer counts as churned — some pause subscriptions and come back two months later, and my target window (30 days vs. 90 days) changes who even gets labelled positive.

**Coach (`ds-coach-thinker`):**
> **That's your binding constraint** — target definition and horizon, not XGBoost features. Jumping straight into feature engineering before locking that definition would have optimised the model against a moving target.
>
> Write one exact sentence defining what counts as `churn = 1` (including the prediction window and how pauses are handled) — *then* we'll hand you off to `ds-coach-eda` to inspect the data generating process.
>
> *(End-of-session habit note — **Practised:** separating the binding problem definition from tool choice via Trivial Case Inversion. **Watch for next time:** notice when familiar product vocabulary like "churn" feels precise in prose but stays ambiguous as a binary ML target.)*
