![A Robot Guru Hallucinating on a Mountain](assets/data_sci_robo_guru.png)

# Data Science Virtual Coaches (Agent Skills)

A modular suite of installable **Agent Skills** designed as Socratic Data Science and AI coaches. Each skill guides learners toward genuine understanding and repeatable analytical habits rather than handing over copy-paste answers.

All skills follow the standard `skills/<name>/SKILL.md` format (with progressive-disclosure `references/` where needed), include explicit **tool-use guardrails** so coding agents coach instead of silently editing your files, and ship with a `plugin.json` manifest for one-step bundle installation.

---

## Included Skills

| Skill | Best Used When... | References | Link |
|---|---|---|---|
| `ds-coach-python` | Learning Python idioms, wrangling, functions, debugging (pandas/NumPy or Polars/DuckDB/Marimo) | — | [SKILL.md](skills/ds-coach-python/SKILL.md) |
| `ds-coach-sql` | Writing or debugging analytical SQL, joins, CTEs, window functions, and set-based thinking | — | [SKILL.md](skills/ds-coach-sql/SKILL.md) |
| `ds-coach-git-bash` | Building terminal and Git confidence (shell pipelines, scripts, branches, merges, conflicts, safe practices) | — | [SKILL.md](skills/ds-coach-git-bash/SKILL.md) |
| `ds-coach-maths` | Building intuition for applied statistics, probability, hypothesis testing, linear algebra, and ML maths | — | [SKILL.md](skills/ds-coach-maths/SKILL.md) |
| `ds-coach-algebra-translator` | Translating dense mathematical symbols and formulas into plain English and action verbs | — | [SKILL.md](skills/ds-coach-algebra-translator/SKILL.md) |
| `ds-coach-eda` | Exploring an unfamiliar dataset through a structured 7-phase EDA workflow before modelling | [checklist.md](skills/ds-coach-eda/references/checklist.md) | [SKILL.md](skills/ds-coach-eda/SKILL.md) |
| `ds-coach-ml-tabular-regression` | Running a disciplined 14-phase tabular regression ML workflow (CV, encoding, tuning, blending, ceiling analysis) | [phases.md](skills/ds-coach-ml-tabular-regression/references/phases.md), [algorithms.md](skills/ds-coach-ml-tabular-regression/references/algorithms.md) | [SKILL.md](skills/ds-coach-ml-tabular-regression/SKILL.md) |
| `ds-coach-time-series` | Running a leakage-safe 14-phase time series regression & forecasting workflow (single, panel, or multivariate) | [phases.md](skills/ds-coach-time-series/references/phases.md) | [SKILL.md](skills/ds-coach-time-series/SKILL.md) |
| `ds-coach-thinker` | Thinking out loud through ambiguous scoping, methodological decisions, or stubborn analytical blocks | [framework.md](skills/ds-coach-thinker/references/framework.md) | [SKILL.md](skills/ds-coach-thinker/SKILL.md) |
| `ds-coach-builder` | Scaffolding a new `ds-coach-*` skill that matches this repository's format and pedagogical principles | — | [SKILL.md](skills/ds-coach-builder/SKILL.md) |

---

## Installation

Clone the repository once, then install either the **entire bundle** or **individual skills** into your agent tool of choice:

```bash
git clone https://github.com/warrenof/data_sci_virtual_coaches.git
```

### Antigravity

- **As a full plugin (all 10 skills toggled together)**:
  ```bash
  cp -R data_sci_virtual_coaches ~/.gemini/config/plugins/ds-virtual-coaches
  ```
- **Individual skills globally**:
  ```bash
  mkdir -p ~/.gemini/config/skills
  cp -R data_sci_virtual_coaches/skills/ds-coach-* ~/.gemini/config/skills/
  ```
- **Per-workspace (checked into a learning project)**:
  ```bash
  mkdir -p .agents/skills
  cp -R data_sci_virtual_coaches/skills/ds-coach-* .agents/skills/
  ```

### Claude Code / Codex / Open Agent Skills Clients

- **Project-scoped**: copy desired folders from `skills/` into `.claude/skills/` (Claude Code) or `.agents/skills/` (Codex / cross-tool standard).
- **User-global**: copy desired folders from `skills/` into `~/.claude/skills/` (or `~/.agents/skills/`).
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

## Interactive Workflow Companion

Alongside the skills, [workflow_reference.html](workflow_reference.html) provides a zero-dependency interactive browser checklist for the 14-phase tabular regression workflow plus a searchable regression algorithm catalog:

- Open [workflow_reference.html](workflow_reference.html) directly in any browser — no build step required.
- **Workflow tab**: 14 collapsible phases covering EDA, CV design, encoding, modelling, tuning, ensembling, and ceiling analysis. Click a phase to expand; click the circle to track completion (`e` / `c` expand or collapse all).
- **Algorithms tab**: searchable, filterable catalog of 13 regression algorithm families (also synced into [algorithms.md](skills/ds-coach-ml-tabular-regression/references/algorithms.md) for the ML skill).

---

## Repository Structure

```text
.
├── plugin.json                        # Bundle manifest (for Antigravity plugin install)
├── learner-profile.example.md         # Optional learner-context template
├── workflow_reference.html            # Standalone interactive 14-phase & algorithms reference
├── scripts/
│   └── validate_skills.py             # Zero-dependency frontmatter, link, and manifest validator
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
2. Place the generated skill under `skills/ds-coach-<topic>/SKILL.md` (with optional `references/*.md` for bulky checklists or lookup tables).
3. Run the validator before committing:

```bash
python3 scripts/validate_skills.py
```

The validator checks YAML frontmatter, kebab-case naming, folder-name alignment, trigger-boundary guards (`Do not activate ...`), relative markdown links across all skills and `README.md`, and `plugin.json` schema compliance.
