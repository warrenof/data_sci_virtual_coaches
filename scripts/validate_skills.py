#!/usr/bin/env python3
"""Zero-dependency validator for Agent Skills, plugin manifest, evals, examples, and scripts."""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
PLUGIN_JSON = ROOT / "plugin.json"
README_MD = ROOT / "README.md"
EVALS_JSON = ROOT / "evals" / "trigger_cases.json"
EXAMPLES_DIR = ROOT / "examples"
INSTALL_SH = ROOT / "scripts" / "install.sh"
LICENSE_FILE = ROOT / "LICENSE"
COACH_LOG_TEMPLATE = ROOT / "coach_log.template.md"

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
ALLOWED_PLUGIN_KEYS = {
    "name",
    "displayName",
    "description",
    "version",
    "logo",
    "author",
    "homepage",
    "repository",
    "suggestedPrompts",
    "disabled",
}
VALID_EVAL_CATEGORIES = {"positive", "negative", "boundary"}


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Parse simple YAML frontmatter (supports scalar and folded/literal blocks)."""
    if not text.startswith("---\n"):
        raise ValueError("Missing opening '---' YAML frontmatter delimiter")
    end_idx = text.find("\n---\n", 4)
    if end_idx == -1:
        raise ValueError("Missing closing '---' YAML frontmatter delimiter")

    raw_fm = text[4:end_idx].splitlines()
    body = text[end_idx + 5 :]
    data: dict[str, str] = {}
    current_key: str | None = None
    block_lines: list[str] = []

    def flush_block() -> None:
        nonlocal current_key, block_lines
        if current_key is not None:
            data[current_key] = " ".join(line.strip() for line in block_lines).strip()
            current_key = None
            block_lines = []

    for line in raw_fm:
        if current_key is not None and (line.startswith("  ") or line.strip() == ""):
            block_lines.append(line)
            continue
        flush_block()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line:
            raise ValueError(f"Invalid frontmatter line: {line!r}")
        key, val = line.split(":", 1)
        key = key.strip()
        val = val.strip()
        if val in (">", ">-", "|", "|-"):
            current_key = key
            block_lines = []
        else:
            data[key] = val.strip("\"'")
    flush_block()
    return data, body


def check_links(md_path: Path, text: str, errors: list[str]) -> None:
    """Verify relative markdown links resolve to existing files."""
    for match in LINK_RE.finditer(text):
        target = match.group(1).strip()
        if (
            not target
            or target.startswith(("http://", "https://", "mailto:", "#", "customization://"))
        ):
            continue
        clean_target = target.split("#", 1)[0]
        if not clean_target:
            continue
        if clean_target.startswith("/"):
            resolved = ROOT / clean_target.lstrip("/")
        else:
            resolved = (md_path.parent / clean_target).resolve()
        if not resolved.exists():
            errors.append(
                f"{md_path.relative_to(ROOT)}: broken relative link -> {target!r}"
            )


def validate_skills(errors: list[str]) -> set[str]:
    if not SKILLS_DIR.is_dir():
        errors.append("Missing 'skills/' directory")
        return set()

    skill_dirs = sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir())
    if not skill_dirs:
        errors.append("No skill directories found under 'skills/'")
        return set()

    seen_names: set[str] = set()
    for skill_dir in skill_dirs:
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"{skill_dir.relative_to(ROOT)}: missing SKILL.md")
            continue

        content = skill_md.read_text(encoding="utf-8")
        try:
            fm, body = parse_frontmatter(content)
        except ValueError as exc:
            errors.append(f"{skill_md.relative_to(ROOT)}: {exc}")
            continue

        name = fm.get("name", "")
        desc = fm.get("description", "")

        if not name:
            errors.append(f"{skill_md.relative_to(ROOT)}: missing 'name' in frontmatter")
        else:
            if not NAME_RE.match(name):
                errors.append(
                    f"{skill_md.relative_to(ROOT)}: name {name!r} must be lowercase kebab-case"
                )
            if name != skill_dir.name:
                errors.append(
                    f"{skill_md.relative_to(ROOT)}: frontmatter name {name!r} != directory {skill_dir.name!r}"
                )
            if name in seen_names:
                errors.append(f"Duplicate skill name: {name!r}")
            seen_names.add(name)

        if not desc:
            errors.append(f"{skill_md.relative_to(ROOT)}: missing 'description' in frontmatter")
        else:
            if len(desc) > 1024:
                errors.append(
                    f"{skill_md.relative_to(ROOT)}: description exceeds 1024 chars ({len(desc)})"
                )
            if "do not activate" not in desc.lower():
                errors.append(
                    f"{skill_md.relative_to(ROOT)}: description should include a 'Do not activate ...' boundary"
                )

        if not body.strip():
            errors.append(f"{skill_md.relative_to(ROOT)}: empty skill body")

        check_links(skill_md, content, errors)

        refs_dir = skill_dir / "references"
        if refs_dir.is_dir():
            for ref_file in sorted(refs_dir.glob("*.md")):
                ref_text = ref_file.read_text(encoding="utf-8")
                check_links(ref_file, ref_text, errors)

    return seen_names


def validate_plugin(errors: list[str]) -> None:
    if not PLUGIN_JSON.is_file():
        errors.append("Missing plugin.json")
        return
    try:
        manifest = json.loads(PLUGIN_JSON.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        errors.append(f"plugin.json: invalid JSON ({exc})")
        return

    unknown = set(manifest.keys()) - ALLOWED_PLUGIN_KEYS
    if unknown:
        errors.append(f"plugin.json: unsupported top-level keys: {sorted(unknown)}")

    name = manifest.get("name", "")
    if not name or not NAME_RE.match(name):
        errors.append(f"plugin.json: invalid or missing 'name' ({name!r})")

    if not manifest.get("description"):
        errors.append("plugin.json: missing 'description'")

    logo = manifest.get("logo")
    if logo:
        logo_path = ROOT / logo
        if not logo_path.is_file():
            errors.append(f"plugin.json: logo path does not exist: {logo!r}")

    prompts = manifest.get("suggestedPrompts")
    if prompts is not None:
        if not isinstance(prompts, list) or len(prompts) > 3:
            errors.append("plugin.json: 'suggestedPrompts' must be a list of at most 3 strings")


def validate_evals(skill_names: set[str], errors: list[str]) -> None:
    if not EVALS_JSON.is_file():
        errors.append("Missing evals/trigger_cases.json")
        return
    try:
        payload = json.loads(EVALS_JSON.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        errors.append(f"evals/trigger_cases.json: invalid JSON ({exc})")
        return

    cases = payload.get("cases")
    if not isinstance(cases, list) or not cases:
        errors.append("evals/trigger_cases.json: 'cases' must be a non-empty list")
        return

    seen_ids: set[str] = set()
    positive_counts: dict[str, int] = {name: 0 for name in skill_names}
    negative_count = 0

    for idx, case in enumerate(cases):
        if not isinstance(case, dict):
            errors.append(f"evals/trigger_cases.json: case[{idx}] must be an object")
            continue
        cid = case.get("id")
        if not cid or not isinstance(cid, str):
            errors.append(f"evals/trigger_cases.json: case[{idx}] missing string 'id'")
        elif cid in seen_ids:
            errors.append(f"evals/trigger_cases.json: duplicate case id {cid!r}")
        else:
            seen_ids.add(cid)

        if not case.get("prompt") or not isinstance(case.get("prompt"), str):
            errors.append(f"evals/trigger_cases.json: case {cid!r} missing 'prompt'")

        cat = case.get("category")
        if cat not in VALID_EVAL_CATEGORIES:
            errors.append(
                f"evals/trigger_cases.json: case {cid!r} has invalid category {cat!r}"
            )

        expected = case.get("expected_skill")
        if expected is not None:
            if expected not in skill_names:
                errors.append(
                    f"evals/trigger_cases.json: case {cid!r} references unknown skill {expected!r}"
                )
            elif cat == "positive":
                positive_counts[expected] = positive_counts.get(expected, 0) + 1
        elif cat == "negative":
            negative_count += 1

    for name in sorted(skill_names):
        if positive_counts.get(name, 0) < 2:
            errors.append(
                f"evals/trigger_cases.json: skill {name!r} needs >= 2 positive cases (found {positive_counts.get(name, 0)})"
            )

    if negative_count < 5:
        errors.append(
            f"evals/trigger_cases.json: needs >= 5 negative (expected_skill: null) cases (found {negative_count})"
        )

    evals_readme = ROOT / "evals" / "README.md"
    if evals_readme.is_file():
        check_links(evals_readme, evals_readme.read_text(encoding="utf-8"), errors)


def validate_examples(errors: list[str]) -> None:
    if not EXAMPLES_DIR.is_dir():
        errors.append("Missing examples/ directory")
        return
    example_files = sorted(EXAMPLES_DIR.glob("*.md"))
    if not example_files:
        errors.append("No markdown transcripts found in examples/")
        return
    for ex_file in example_files:
        check_links(ex_file, ex_file.read_text(encoding="utf-8"), errors)


def validate_install_script(errors: list[str]) -> None:
    if not INSTALL_SH.is_file():
        errors.append("Missing scripts/install.sh")
        return
    if not os.access(INSTALL_SH, os.X_OK):
        errors.append("scripts/install.sh is not executable (run chmod +x scripts/install.sh)")


def validate_support_files(errors: list[str]) -> None:
    if not LICENSE_FILE.is_file():
        errors.append("Missing LICENSE file")
    if not COACH_LOG_TEMPLATE.is_file():
        errors.append("Missing coach_log.template.md")


def validate_readme(errors: list[str]) -> None:
    if not README_MD.is_file():
        errors.append("Missing README.md")
        return
    check_links(README_MD, README_MD.read_text(encoding="utf-8"), errors)


def main() -> int:
    errors: list[str] = []
    skill_names = validate_skills(errors)
    validate_plugin(errors)
    validate_evals(skill_names, errors)
    validate_examples(errors)
    validate_install_script(errors)
    validate_support_files(errors)
    validate_readme(errors)

    if errors:
        print("Validation FAILED:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(
        f"Validation PASSED: {len(skill_names)} skills, plugin.json, "
        "evals/trigger_cases.json, examples/, scripts/install.sh, and README.md verified."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
