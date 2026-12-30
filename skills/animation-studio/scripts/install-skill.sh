#!/usr/bin/env bash
# Copy this skill into the user-level DSH skills folder (~/.dsh/skills).
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
DEST="${1:-$HOME/.dsh/skills}"
mkdir -p "$DEST"
rm -rf "$DEST/animation-studio"
cp -R "$HERE" "$DEST/animation-studio"
find "$DEST/animation-studio" -name .DS_Store -delete 2>/dev/null || true
echo "Installed skill: $DEST/animation-studio"
