#!/usr/bin/env bash
# Run the bundled Bob binary (v1.4, macOS arm64). Usage: bob.sh <args...>
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SKILL="$(dirname "$HERE")"
exec "$SKILL/bin/bob-macos-arm64" "$@"
