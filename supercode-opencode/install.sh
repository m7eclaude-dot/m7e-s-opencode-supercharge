#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SOURCE="$SCRIPT_DIR/supercode"
DEST="$HOME/.config/opencode/skills/supercode"
FORCE=0

while (($#)); do
  case "$1" in
    --project)
      [[ $# -ge 2 ]] || { echo "--project requires a path" >&2; exit 2; }
      DEST="$2/.opencode/skills/supercode"
      shift 2
      ;;
    --force)
      FORCE=1; shift
      ;;
    -h|--help)
      echo "Usage: bash install.sh [--project PATH] [--force]"; exit 0
      ;;
    *) echo "Unknown option: $1" >&2; exit 2 ;;
  esac
done

if [[ -e "$DEST" && $FORCE -ne 1 ]]; then
  echo "Already exists: $DEST" >&2
  echo "Use --force to replace it." >&2
  exit 1
fi
mkdir -p "$(dirname "$DEST")"
if [[ -e "$DEST" ]]; then rm -rf "$DEST"; fi
cp -R "$SOURCE" "$DEST"
echo "Installed Supercode skill to: $DEST"
echo "Start a new OpenCode session and invoke it with: @supercode"
