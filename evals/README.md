# Skill Trigger & Guardrail Evaluations

This directory defines test cases for verifying two failure modes unique to Agent Skills:

1. **Trigger routing precision**: ensuring coaching requests activate the *right* `ds-coach-*` skill, while routine direct coding/execution requests activate **no** coaching skill (`expected_skill: null`).
2. **Guardrail adherence**: verifying that once activated, skills respect read-only tool boundaries, catch leakage/SRM hard stops, and maintain one-question Socratic pacing.

---

## Files

- [trigger_cases.json](./trigger_cases.json) — structured suite containing:
  - `cases[]`: `{ id, prompt, expected_skill, category, notes }`
    - `positive`: clearly targets one skill (minimum 2 per skill).
    - `negative`: routine non-coaching work where `expected_skill` must be `null` (minimum 5 total).
    - `boundary`: tricky prompts sitting near the seam between two sibling skills.
  - `guardrail_checks[]`: `{ id, skill, scenario, expected_behavior }` behavioural checks for manual or LLM-judge evaluation.

---

## Running Checks

### Structural validation (CI / automated)

```bash
python3 scripts/validate_skills.py
```

This verifies JSON syntax, unique IDs, valid categories, existing skill names, >= 2 positive cases per skill, and >= 5 negative cases.

### LLM-in-the-loop routing eval (manual / harness)

Feed only the `name` + `description` frontmatter from every `skills/*/SKILL.md` into your target model alongside each `prompt` in `trigger_cases.json`, asking it to select either one matching skill name or `null`. Track:

- **Positive accuracy** (should route to the expected coach)
- **Negative specificity** (must return `null` — false positives are annoying during normal dev work!)
- **Boundary accuracy** (verifies disambiguation wording in overlapping skill descriptions)

Whenever you edit a skill's `description` or add a new coach via `ds-coach-builder`, add at least 2 positive cases (plus any tricky boundary case) here before merging.
