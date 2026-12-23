#!/usr/bin/env python3
"""Zero-dependency validator for Agent Skills and plugin manifest in this repo."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
PLUGIN_JSON = ROOT / "plugin.json"
README_MD = ROOT / "README.md"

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


def validate_skills(errors: list[str]) -> int:
    if not SKILLS_DIR.is_dir():
        errors.append("Missing 'skills/' directory")
        return 0

    skill_dirs = sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir())
    if not skill_dirs:
        errors.append("No skill directories found under 'skills/'")
        return 0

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

    return len(skill_dirs)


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


def validate_readme(errors: list[str]) -> None:
    if not README_MD.is_file():
        errors.append("Missing README.md")
        return
    check_links(README_MD, README_MD.read_text(encoding="utf-8"), errors)


def main() -> int:
    errors: list[str] = []
    skill_count = validate_skills(errors)
    validate_plugin(errors)
    validate_readme(errors)

    if errors:
        print("Validation FAILED:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(f"Validation PASSED: {skill_count} skills, plugin.json, and README.md verified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
