![A Robot Guru Hallucinating on a Mountain](assets/data_sci_robo_guru.png)

# Data Science Virtual Coaches (Agent Skills)

A modular suite of **14 installable Agent Skills** designed as Socratic Data Science and AI coaches. Each skill guides learners toward genuine understanding and repeatable analytical habits rather than handing over copy-paste answers.

All skills follow the standard `skills/<name>/SKILL.md` format (with progressive-disclosure `references/` where needed), include explicit **tool-use guardrails** so coding agents coach instead of silently editing your files, and ship with a `plugin.json` manifest, one-command installer, interactive workflow reference, worked transcripts, CI validation, and trigger/guardrail eval cases.

---

## Included Skills (14)

| Skill | Best Used When... | References | Link |
|---|---|---|---|
| `ds-coach-python` | Learning Python idioms, wrangling, functions, debugging (pandas/NumPy or Polars/DuckDB/Marimo) | — | [SKILL.md](skills/ds-coach-python/SKILL.md) |
| `ds-coach-sql` | Writing or debugging analytical SQL, joins, CTEs, window functions, and set-based thinking | — | [SKILL.md](skills/ds-coach-sql/SKILL.md) |
| `ds-coach-git-bash` | Building terminal and Git confidence (shell pipelines, scripts, branches, merges, conflicts, safe practices) | — | [SKILL.md](skills/ds-coach-git-bash/SKILL.md) |
| `ds-coach-maths` | Building intuition for applied statistics, probability, hypothesis testing, linear algebra, and ML maths | — | [SKILL.md](skills/ds-coach-maths/SKILL.md) |
| `ds-coach-algebra-translator` | Translating dense mathematical symbols and formulas into plain English and action verbs | — | [SKILL.md](skills/ds-coach-algebra-translator/SKILL.md) |
| `ds-coach-eda` | Exploring an unfamiliar dataset through a structured 7-phase EDA workflow before modelling | [checklist.md](skills/ds-coach-eda/references/checklist.md) | [SKILL.md](skills/ds-coach-eda/SKILL.md) |
| `ds-coach-ml-tabular-regression` | Running a disciplined 14-phase tabular regression ML workflow (CV, encoding, tuning, blending, ceiling analysis) | [phases.md](skills/ds-coach-ml-tabular-regression/references/phases.md), [algorithms.md](skills/ds-coach-ml-tabular-regression/references/algorithms.md) | [SKILL.md](skills/ds-coach-ml-tabular-regression/SKILL.md) |
| `ds-coach-ml-tabular-classification` | Running a disciplined 14-phase tabular classification workflow (imbalance, in-fold resampling, calibration, cost thresholding) | [phases.md](skills/ds-coach-ml-tabular-classification/references/phases.md), [metrics_and_calibration.md](skills/ds-coach-ml-tabular-classification/references/metrics_and_calibration.md) | [SKILL.md](skills/ds-coach-ml-tabular-classification/SKILL.md) |
| `ds-coach-time-series` | Running a leakage-safe 14-phase time series regression & forecasting workflow (single, panel, or multivariate) | [phases.md](skills/ds-coach-time-series/references/phases.md) | [SKILL.md](skills/ds-coach-time-series/SKILL.md) |
| `ds-coach-experimentation` | Designing or analysing A/B tests and observational causal studies (MDE/power, SRM gate, peeking, DAGs, DiD) | [checklist.md](skills/ds-coach-experimentation/references/checklist.md) | [SKILL.md](skills/ds-coach-experimentation/SKILL.md) |
| `ds-coach-dataviz` | Choosing encodings, critiquing plots, eliminating misleading visuals, and turning charts into stakeholder stories | [chart_selection.md](skills/ds-coach-dataviz/references/chart_selection.md) | [SKILL.md](skills/ds-coach-dataviz/SKILL.md) |
| `ds-coach-ml-critic` | Red-teaming an existing notebook or pipeline for leakage, validation flaws, metric traps, and unsupported claims | [red_team_checklist.md](skills/ds-coach-ml-critic/references/red_team_checklist.md) | [SKILL.md](skills/ds-coach-ml-critic/SKILL.md) |
| `ds-coach-thinker` | Thinking out loud through ambiguous scoping, methodological decisions, or stubborn analytical blocks | [framework.md](skills/ds-coach-thinker/references/framework.md) | [SKILL.md](skills/ds-coach-thinker/SKILL.md) |
| `ds-coach-builder` | Scaffolding a new `ds-coach-*` skill that matches this repository's format and pedagogical principles | — | [SKILL.md](skills/ds-coach-builder/SKILL.md) |

---

## Installation

Clone the repository once:

```bash
git clone https://github.com/warrenof/data_sci_virtual_coaches.git
cd data_sci_virtual_coaches
```

### Quick Install (`scripts/install.sh`)

Use the included macOS/Linux installer ([install.sh](scripts/install.sh)) to install all skills, selected subsets, or symlinks (so `git pull` updates installed skills automatically):

```bash
# List available skills
./scripts/install.sh --list

# Install all 14 skills globally for Antigravity
./scripts/install.sh --target antigravity --scope global

# Install as a full toggleable Antigravity plugin bundle (symlinked for easy updates)
./scripts/install.sh --target antigravity --scope global --plugin --symlink

# Install selected skills into a project workspace for Claude Code
./scripts/install.sh --target claude --scope workspace --workspace-dir /path/to/project --skills eda,sql,ml-critic

# Preview changes without modifying disk
./scripts/install.sh --target agents --scope global --symlink --dry-run

# Uninstall matching skills
./scripts/install.sh --target claude --scope workspace --workspace-dir /path/to/project --skills eda,sql --uninstall
```

### Manual / `npx skills` Install

- **Antigravity plugin**: copy the repo to `~/.gemini/config/plugins/ds-virtual-coaches`.
- **Antigravity skills**: copy `skills/ds-coach-*` to `~/.gemini/config/skills/` (global) or `.agents/skills/` (workspace).
- **Claude Code / Codex**: copy `skills/ds-coach-*` to `~/.claude/skills/` or `.claude/skills/` (Claude Code), or `~/.agents/skills/` / `.agents/skills/` (Codex / open Agent Skills standard).
- **Via `npx skills` CLI**:
  ```bash
  npx skills add warrenof/data_sci_virtual_coaches
  ```

---

## Personalising Your Learner Profile

All skills are intentionally **learner-agnostic** so anyone can install them cleanly. To tailor examples, preferred stack (e.g., Polars + DuckDB + Marimo vs. pandas + Jupyter), OS/shell, and background automatically across every coach:

1. Copy [learner-profile.example.md](learner-profile.example.md) into your working project as `learner-profile.md` (or add the relevant lines to your workspace `AGENTS.md` / `GEMINI.md`).
2. Edit it with your OS, libraries, experience level, and coaching preferences.

---

## Persistent Session Logging (`coach_log.md`)

Workflow coaches (`ds-coach-eda`, `ds-coach-ml-tabular-regression`, `ds-coach-ml-tabular-classification`, `ds-coach-time-series`) can maintain a lightweight `coach_log.md` in your project so compounding north stars (estimand, theoretical ceiling, CV scheme, dominant feature, phase verdicts) survive across separate chats.

- Start from [coach_log.template.md](coach_log.template.md), **or**
- Track phases and notes interactively in [workflow_reference.html](workflow_reference.html) and click **`export .md`**.

---

## Interactive Workflow Companion

[workflow_reference.html](workflow_reference.html) is a zero-dependency interactive browser checklist covering all three 14-phase ML tracks plus a searchable algorithm catalog:

- **Regression tab (14 phases)**: EDA, CV design, encoding, target transform, tuning, residual-diversity blending, saturation, post-processing, and ceiling analysis.
- **Classification tab (14 phases)**: imbalance checks, in-fold resampling discipline, probability calibration, cost-matrix thresholding, and slice error analysis.
- **Time Series tab (14 phases)**: topology/horizon diagnosis, walk-forward CV with horizon gap, seasonal-naive floor, inference-time exogenous audit, and regime-shift analysis.
- **Algorithms tab (16 cards)**: filterable catalog across Tree-based, Linear, Bayesian, Instance-based, Neural, Kernel, Classification, and Time Series families.
- **Per-project `localStorage` persistence & notes**: switch projects in the header, save notes inside every phase, and export directly to `coach_log.md` (`e` / `c` shortcuts expand or collapse phases when not typing in a field).
- **GitHub Pages**: includes [.github/workflows/pages.yml](.github/workflows/pages.yml) to deploy [workflow_reference.html](workflow_reference.html) automatically when GitHub Pages is enabled in repository settings (`Settings -> Pages -> Source: GitHub Actions`).

---

## Worked Example Transcripts

Short realistic transcripts showing how the Socratic coaching style feels in practice:

- [Unpacking binary log-loss with `ds-coach-algebra-translator`](examples/algebra-translator-log-loss.md)
- [Catching look-ahead leakage with `ds-coach-time-series`](examples/time-series-leakage-catch.md)
- [Scoping a churn project via Trivial Case Inversion with `ds-coach-thinker`](examples/thinker-trivial-case-inversion.md)

---

## Trigger & Guardrail Evaluations

[evals/trigger_cases.json](evals/trigger_cases.json) tests routing precision (2+ positive cases per skill, negative non-coaching prompts that must return `null`, and overlapping sibling boundary prompts) alongside qualitative guardrail scenarios. See [evals/README.md](evals/README.md) for usage and how to extend it.

---

## Repository Structure

```text
.
├── LICENSE                            # MIT License
├── plugin.json                        # Bundle manifest (for Antigravity plugin install)
├── learner-profile.example.md         # Optional learner-context template
├── coach_log.template.md              # Cross-session project & phase-verdict log template
├── workflow_reference.html            # Standalone interactive 3-track workflow & algorithms reference
├── .github/workflows/
│   ├── validate.yml                   # CI validation on push/PR
│   └── pages.yml                      # GitHub Pages deployment for workflow_reference.html
├── scripts/
│   ├── install.sh                     # Cross-tool Bash 3.2+ installer/uninstaller
│   └── validate_skills.py             # Zero-dependency frontmatter, link, manifest, & eval validator
├── evals/
│   ├── README.md
│   └── trigger_cases.json             # Positive, negative, boundary, and guardrail cases
├── examples/
│   ├── algebra-translator-log-loss.md
│   ├── thinker-trivial-case-inversion.md
│   └── time-series-leakage-catch.md
├── assets/
│   └── data_sci_robo_guru.png
└── skills/
    └── ds-coach-<topic>/
        ├── SKILL.md                   # Frontmatter (name, trigger boundaries) + coaching instructions
        └── references/                # Optional detailed checklists, phase rubrics, and catalogs
```

---

## Authoring & Validating New Coaches

1. Ask your agent to activate `ds-coach-builder` and describe the subject and scope you want.
2. Place the generated skill under `skills/ds-coach-<topic>/SKILL.md` (with optional `references/*.md`).
3. Add at least 2 positive trigger cases (plus any tricky boundary cases) to [evals/trigger_cases.json](evals/trigger_cases.json).
4. Run validation before committing:

```bash
python3 scripts/validate_skills.py
bash -n scripts/install.sh
```

CI runs both checks automatically on every push to `main` and pull request.

---

## License

Released under the [MIT License](LICENSE).
