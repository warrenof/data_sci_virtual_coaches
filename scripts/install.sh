#!/usr/bin/env bash
# Installer for Data Science Virtual Coaches (Agent Skills)
# Compatible with macOS default Bash 3.2+ and Linux Bash.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
SKILLS_SRC="${REPO_ROOT}/skills"
PLUGIN_NAME="ds-virtual-coaches"

TARGET="antigravity"
SCOPE="global"
WORKSPACE_DIR=""
PLUGIN_MODE=0
SYMLINK_MODE=0
DRY_RUN=0
UNINSTALL_MODE=0
LIST_MODE=0
SKILLS_CSV=""

usage() {
  cat <<'EOF'
Usage: ./scripts/install.sh [options]

Options:
  --target <name>       antigravity | claude | codex | agents  (default: antigravity)
  --scope <scope>       global | workspace                     (default: global)
  --workspace-dir <dir> Target project root for --scope workspace (default: pwd)
  --plugin              Install full Antigravity plugin bundle (requires --target antigravity --scope global)
  --skills <csv>        Comma-separated list of skills (full or short names, e.g. eda,sql,ml-critic)
  --symlink             Symlink instead of copying (so `git pull` updates installed skills automatically)
  --dry-run             Print actions without modifying the filesystem
  --uninstall           Remove matching installed skills (or plugin bundle with --plugin)
  --list                List all available skills in this repository
  -h, --help            Show this help message
EOF
}

list_available_skills() {
  for d in "${SKILLS_SRC}"/ds-coach-*; do
    if [ -d "$d" ]; then
      basename "$d"
    fi
  done
}

normalize_skill_name() {
  raw="$1"
  case "$raw" in
    ds-coach-*) printf '%s\n' "$raw" ;;
    *)          printf 'ds-coach-%s\n' "$raw" ;;
  esac
}

skill_exists() {
  [ -d "${SKILLS_SRC}/$1" ] && [ -f "${SKILLS_SRC}/$1/SKILL.md" ]
}

run_cmd() {
  if [ "$DRY_RUN" -eq 1 ]; then
    printf '[dry-run]'
    for arg in "$@"; do
      printf ' %s' "$arg"
    done
    printf '\n'
  else
    "$@"
  fi
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --target)
      [ "$#" -ge 2 ] || { echo "Error: --target requires a value" >&2; exit 1; }
      TARGET="$2"
      shift 2
      ;;
    --scope)
      [ "$#" -ge 2 ] || { echo "Error: --scope requires a value" >&2; exit 1; }
      SCOPE="$2"
      shift 2
      ;;
    --workspace-dir)
      [ "$#" -ge 2 ] || { echo "Error: --workspace-dir requires a value" >&2; exit 1; }
      WORKSPACE_DIR="$2"
      shift 2
      ;;
    --plugin)
      PLUGIN_MODE=1
      shift
      ;;
    --skills)
      [ "$#" -ge 2 ] || { echo "Error: --skills requires a comma-separated list" >&2; exit 1; }
      SKILLS_CSV="$2"
      shift 2
      ;;
    --symlink)
      SYMLINK_MODE=1
      shift
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    --uninstall)
      UNINSTALL_MODE=1
      shift
      ;;
    --list)
      LIST_MODE=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Error: unknown option '$1'" >&2
      usage >&2
      exit 1
      ;;
  esac
done

if [ "$LIST_MODE" -eq 1 ]; then
  list_available_skills
  exit 0
fi

case "$TARGET" in
  antigravity|claude|codex|agents) ;;
  *)
    echo "Error: invalid --target '$TARGET' (expected antigravity, claude, codex, or agents)" >&2
    exit 1
    ;;
esac

case "$SCOPE" in
  global|workspace) ;;
  *)
    echo "Error: invalid --scope '$SCOPE' (expected global or workspace)" >&2
    exit 1
    ;;
esac

if [ "$PLUGIN_MODE" -eq 1 ]; then
  if [ "$TARGET" != "antigravity" ] || [ "$SCOPE" != "global" ]; then
    echo "Error: --plugin is only supported with --target antigravity --scope global" >&2
    exit 1
  fi
  if [ -n "$SKILLS_CSV" ]; then
    echo "Error: --plugin cannot be combined with --skills" >&2
    exit 1
  fi

  DEST="${HOME}/.gemini/config/plugins/${PLUGIN_NAME}"
  if [ "$UNINSTALL_MODE" -eq 1 ]; then
    if [ -e "$DEST" ] || [ -L "$DEST" ]; then
      run_cmd rm -rf "$DEST"
      echo "Removed plugin bundle: ${DEST}"
    else
      echo "Plugin bundle not found: ${DEST}"
    fi
    exit 0
  fi

  run_cmd mkdir -p "${HOME}/.gemini/config/plugins"
  if [ -e "$DEST" ] || [ -L "$DEST" ]; then
    run_cmd rm -rf "$DEST"
  fi
  if [ "$SYMLINK_MODE" -eq 1 ]; then
    run_cmd ln -s "$REPO_ROOT" "$DEST"
    echo "Symlinked plugin bundle -> ${DEST}"
  else
    run_cmd cp -R "$REPO_ROOT" "$DEST"
    echo "Copied plugin bundle -> ${DEST}"
  fi
  exit 0
fi

# Resolve destination directory for skill folders
if [ "$SCOPE" = "global" ]; then
  case "$TARGET" in
    antigravity) DEST_DIR="${HOME}/.gemini/config/skills" ;;
    claude)      DEST_DIR="${HOME}/.claude/skills" ;;
    codex|agents) DEST_DIR="${HOME}/.agents/skills" ;;
  esac
else
  if [ -z "$WORKSPACE_DIR" ]; then
    WORKSPACE_DIR="$(pwd)"
  fi
  case "$TARGET" in
    claude) DEST_DIR="${WORKSPACE_DIR}/.claude/skills" ;;
    antigravity|codex|agents) DEST_DIR="${WORKSPACE_DIR}/.agents/skills" ;;
  esac
fi

# Build selected skill list (Bash 3.2 compatible)
SELECTED_SKILLS=""
if [ -z "$SKILLS_CSV" ]; then
  for d in "${SKILLS_SRC}"/ds-coach-*; do
    if [ -d "$d" ] && [ -f "${d}/SKILL.md" ]; then
      name="$(basename "$d")"
      if [ -z "$SELECTED_SKILLS" ]; then
        SELECTED_SKILLS="$name"
      else
        SELECTED_SKILLS="${SELECTED_SKILLS} ${name}"
      fi
    fi
  done
else
  OLD_IFS="$IFS"
  IFS=','
  set -- $SKILLS_CSV
  IFS="$OLD_IFS"
  for item in "$@"; do
    # Trim leading/trailing spaces
    trimmed="$(printf '%s' "$item" | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')"
    [ -n "$trimmed" ] || continue
    norm="$(normalize_skill_name "$trimmed")"
    if ! skill_exists "$norm"; then
      echo "Error: unknown skill '${trimmed}' (resolved to '${norm}'). Run --list to see available skills." >&2
      exit 1
    fi
    if [ -z "$SELECTED_SKILLS" ]; then
      SELECTED_SKILLS="$norm"
    else
      SELECTED_SKILLS="${SELECTED_SKILLS} ${norm}"
    fi
  done
fi

if [ -z "$SELECTED_SKILLS" ]; then
  echo "Error: no skills selected." >&2
  exit 1
fi

COUNT=0
if [ "$UNINSTALL_MODE" -eq 1 ]; then
  for skill in $SELECTED_SKILLS; do
    dest="${DEST_DIR}/${skill}"
    if [ -e "$dest" ] || [ -L "$dest" ]; then
      run_cmd rm -rf "$dest"
      echo "Removed: ${dest}"
      COUNT=$((COUNT + 1))
    else
      echo "Not installed (skipped): ${dest}"
    fi
  done
  echo "Done. Removed ${COUNT} skill(s) from ${DEST_DIR}."
  exit 0
fi

run_cmd mkdir -p "$DEST_DIR"
for skill in $SELECTED_SKILLS; do
  src="${SKILLS_SRC}/${skill}"
  dest="${DEST_DIR}/${skill}"
  if [ -e "$dest" ] || [ -L "$dest" ]; then
    run_cmd rm -rf "$dest"
  fi
  if [ "$SYMLINK_MODE" -eq 1 ]; then
    run_cmd ln -s "$src" "$dest"
    echo "Symlinked: ${skill} -> ${dest}"
  else
    run_cmd cp -R "$src" "$dest"
    echo "Copied:    ${skill} -> ${dest}"
  fi
  COUNT=$((COUNT + 1))
done

echo "Done. Installed ${COUNT} skill(s) to ${DEST_DIR}."
