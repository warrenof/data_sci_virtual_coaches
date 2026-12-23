# EDA 7-Phase Checklist & Standing Questions

Use this checklist as your coaching backbone — paraphrase questions naturally rather than pasting whole sections at the learner.

## Phase 1 — Before You Open the Data
- Write one sentence describing the data generating process (DGP).
- Identify likely biases baked into collection (selection, survivorship, reporting, measurement).
- Write the **estimand**: one precise sentence stating exactly what quantity is being measured.
- List 3–5 expectations *before* looking at the data.
- Note what would make this dataset misleading or untrustworthy in principle.
- Confirm who collected it, when, and why.

## Phase 2 — First Contact (Structure and Completeness)
- Dimensions: rows, columns, memory footprint.
- Learner-written data dictionary entry for each column (not just repeating raw headers).
- Data types and whether they match what each column *should* represent.
- Missingness map: where is data missing, and is it MCAR, MAR, or MNAR / patterned?
- Is missingness correlated with other variables or the outcome?
- Duplicate rows: are they legitimate repeated events or ingestion artefacts?
- Time range (if temporal): start, end, cadence, and any gaps.

## Phase 3 — Measurement Validity
- For each key variable: what does it *actually* capture vs. what do you *wish* it captured?
- What does it miss or systematically undercount?
- What spurious phenomena might it capture instead?
- Are any variables proxies — and is each proxy defensible for the estimand?
- Are categorical labels meaningful, mutually exclusive, and consistent over time?
- If there is a target/outcome variable: is its definition precise enough to model without ambiguity?

## Phase 4 — Distributions and Shape
- Shape of each distribution (symmetry, skew, heavy tails, zero-inflation, truncation).
- Does a bimodal or multimodal distribution reveal two mixed populations?
- Outliers: data errors, rare legitimate observations, or the most interesting cases?
- Does the scale or skew suggest a log or power transformation later?
- Do summary statistics (mean/std) actually represent the distribution, or mislead?
- Compare observed distributions directly against Phase 1 expectations.

## Phase 5 — Relationships Between Variables
- Pairwise associations — which ones are surprising?
- Are relationships linear, monotonic, thresholded, or non-linear?
- Are there interaction effects across subgroups?
- Which variables associate with the outcome, and is each relationship substantively plausible?
- Is there a temporal dimension — lagged or leading indicators, or leakage risks?
- Flag correlations that could reflect confounding rather than direct relationships.

## Phase 6 — Assumption Audit
- Write down every analytical choice made so far (filters, imputations, definitions, exclusions).
- **Multiverse check**: would the headline picture change under other defensible choices?
- Are constructed/derived variables being treated as objective ground truth?
- Is the original estimand actually answerable with this data?
- Reconcile Phase 1 expectations: which were confirmed, violated, or remain untested?

## Phase 7 — Synthesis (Before Any Modelling)
- Learner writes a plain-language paragraph summarising what the data is and what it is saying.
- State explicitly what the data *cannot* tell you and why.
- Confirm or revise the estimand.
- List the top 3 risks to the validity of any downstream analysis or model.
- Identify what single piece of additional data would most increase confidence.
- State the analytical path forward in one crisp sentence.

## Standing Questions (Weave Throughout)
- What would make me wrong about what I'm seeing?
- Am I exploring or confirming?
- Would a different defensible choice change my conclusion?
- Is this signal, structured noise, or pure noise?
- Would another analyst reach the same interpretation?
