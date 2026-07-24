#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
SOURCE="$REPO_ROOT/skills/session-handoff"
CODEX_HOME_VALUE="${CODEX_HOME:-$HOME/.codex}"
MODE="install"
DRY_RUN=0

for arg in "$@"; do
  case "$arg" in
    --dry-run) DRY_RUN=1 ;;
    --check) MODE="check" ;;
    --uninstall) MODE="uninstall" ;;
    --*) echo "Unknown option: $arg" >&2; exit 2 ;;
    *) CODEX_HOME_VALUE="$arg" ;;
  esac
done

TARGET_ROOT="$CODEX_HOME_VALUE/skills"
TARGET="$TARGET_ROOT/session-handoff"
BACKUP_ROOT="$CODEX_HOME_VALUE/skill-backups"
BACKUP="$BACKUP_ROOT/session-handoff-$(date +%Y%m%d-%H%M%S)"

if [[ ! -f "$SOURCE/SKILL.md" ]]; then
  echo "Skill source is incomplete: $SOURCE" >&2
  exit 1
fi

if [[ "$MODE" == "check" ]]; then
  if [[ ! -d "$TARGET" ]]; then
    echo "Check failed: session-handoff is not installed." >&2
    exit 1
  fi
  diff -qr "$SOURCE" "$TARGET" >/dev/null
  echo "Check passed: installed skill matches repository source."
  exit 0
fi

if [[ "$MODE" == "uninstall" ]]; then
  if [[ ! -d "$TARGET" ]]; then
    echo "Nothing to uninstall."
    exit 0
  fi
  if [[ "$DRY_RUN" == "1" ]]; then
    echo "Dry run: would back up $TARGET to $BACKUP, then remove it."
    exit 0
  fi
  mkdir -p "$BACKUP_ROOT"
  cp -a "$TARGET" "$BACKUP"
  test -f "$BACKUP/SKILL.md"
  rm -rf "$TARGET"
  echo "Uninstalled session-handoff. Backup: $BACKUP"
  exit 0
fi

if [[ "$DRY_RUN" == "1" ]]; then
  if [[ -d "$TARGET" ]]; then
    echo "Dry run: would back up $TARGET to $BACKUP, then replace it."
  else
    echo "Dry run: would install session-handoff to $TARGET."
  fi
  exit 0
fi

mkdir -p "$TARGET_ROOT"
if [[ -d "$TARGET" ]]; then
  mkdir -p "$BACKUP_ROOT"
  cp -a "$TARGET" "$BACKUP"
  test -f "$BACKUP/SKILL.md"
  rm -rf "$TARGET"
fi

cp -a "$SOURCE" "$TARGET"
diff -qr "$SOURCE" "$TARGET" >/dev/null
echo "Installed session-handoff to: $TARGET"
if [[ -d "$BACKUP" ]]; then
  echo "Previous version backed up to: $BACKUP"
fi

