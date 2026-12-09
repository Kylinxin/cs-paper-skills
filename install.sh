#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "$0")" && pwd)"
TARGET=""
CUSTOM_DIR=""
WITH_AGENTS=false
UNINSTALL=false
DRY_RUN=false

SKILLS=(
  "cs-research-survey"
  "cs-paper-architect"
  "cs-latex-gate"
  "cs-figure-viz"
  "cs-adversarial-review"
  "cs-rebuttal-craft"
)

AGENTS=(
  "redteam-critic.md"
  "formal-scholastic.md"
)

usage() {
  cat <<'EOF'
Usage: ./install.sh --target <agy|claude|codex|cursor|agents|dir> [options]

Options:
  --target <name>   Harness target:
                      agy     -> ~/.gemini/config/skills
                      claude  -> ~/.claude/skills
                      codex   -> ~/.codex/skills
                      cursor  -> ./.cursor/skills (project-local)
                      agents  -> ~/.agents/skills (shared multi-agent root)
                      dir     -> custom directory (requires --dir <path>)
  --dir <path>      Custom skills destination directory (used with --target dir)
  --with-agents     Also install adversarial subagent specs (for AGY/Claude harnesses)
  --uninstall       Remove installed cs-paper-skills from the selected target
  --dry-run         Print planned operations without modifying files
  -h, --help        Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target) TARGET="${2:-}"; shift 2 ;;
    --dir) CUSTOM_DIR="${2:-}"; shift 2 ;;
    --with-agents) WITH_AGENTS=true; shift ;;
    --uninstall) UNINSTALL=true; shift ;;
    --dry-run) DRY_RUN=true; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage; exit 1 ;;
  esac
done

if [[ -z "$TARGET" ]]; then
  echo "Error: --target is required." >&2
  usage
  exit 1
fi

AGENTS_DEST=""
case "$TARGET" in
  agy)
    DEST="$HOME/.gemini/config/skills"
    AGENTS_DEST="$HOME/.gemini/config/agents"
    ;;
  claude)
    DEST="$HOME/.claude/skills"
    AGENTS_DEST="$HOME/.claude/agents"
    ;;
  codex)
    DEST="$HOME/.codex/skills"
    ;;
  cursor)
    DEST="./.cursor/skills"
    ;;
  agents)
    DEST="$HOME/.agents/skills"
    ;;
  dir)
    if [[ -z "$CUSTOM_DIR" ]]; then
      echo "Error: --dir <path> is required when --target dir is set." >&2
      exit 1
    fi
    DEST="$CUSTOM_DIR"
    ;;
  *)
    echo "Error: unsupported target '$TARGET'." >&2
    usage
    exit 1
    ;;
esac

run_cmd() {
  if $DRY_RUN; then
    echo "[dry-run] $*"
  else
    "$@"
  fi
}

if $UNINSTALL; then
  echo "Uninstalling cs-paper-skills from: $DEST"
  for s in "${SKILLS[@]}"; do
    if [[ -e "$DEST/$s" ]]; then
      run_cmd rm -rf "$DEST/$s"
      echo "  removed skill: $DEST/$s"
    fi
  done
  if $WITH_AGENTS && [[ -n "$AGENTS_DEST" ]]; then
    for a in "${AGENTS[@]}"; do
      if [[ -e "$AGENTS_DEST/$a" ]]; then
        run_cmd rm -f "$AGENTS_DEST/$a"
        echo "  removed agent: $AGENTS_DEST/$a"
      fi
    done
  fi
  echo "Done."
  exit 0
fi

echo "Installing cs-paper-skills into: $DEST"
run_cmd mkdir -p "$DEST"

for s in "${SKILLS[@]}"; do
  src="$REPO_DIR/skills/$s"
  dst="$DEST/$s"
  if [[ ! -d "$src" ]]; then
    echo "Error: missing source skill $src" >&2
    exit 1
  fi
  run_cmd rm -rf "$dst"
  run_cmd cp -R "$src" "$dst"
  echo "  installed skill: $s -> $dst"
done

if $WITH_AGENTS; then
  if [[ -n "$AGENTS_DEST" ]]; then
    run_cmd mkdir -p "$AGENTS_DEST"
    for a in "${AGENTS[@]}"; do
      run_cmd cp "$REPO_DIR/agents/$a" "$AGENTS_DEST/$a"
      echo "  installed agent: $a -> $AGENTS_DEST/$a"
    done
  else
    echo "  note: --with-agents skipped (target '$TARGET' has no standard agents directory; copy from ./agents/ manually)."
  fi
fi

echo ""
echo "Installation complete."
echo "Optional: append rules/PAPER_ROUTER.md into your harness AGENTS.md / CLAUDE.md for automatic stage routing."
