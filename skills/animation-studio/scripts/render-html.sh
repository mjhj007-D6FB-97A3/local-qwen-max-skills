#!/usr/bin/env bash
# Render a deterministic window.__seek(t) HTML animation to a 1920x1080 H.264 MP4.
# usage: render-html.sh <input.html> <output.mp4> [seconds=10] [fps=30]
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
if [[ $# -lt 2 ]]; then echo "usage: render-html.sh <input.html> <output.mp4> [seconds=10] [fps=30]" >&2; exit 2; fi
IN="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
OUT="$2"
DUR="${3:-10}"
FPS="${4:-30}"
STUDIO="$("$HERE/find-studio.sh")"
RENDERER="$STUDIO/dist/Local Qwen Max.app/Contents/MacOS/max-animation-render"
[[ -x "$RENDERER" ]] || RENDERER="$STUDIO/.build/release/max-animation-render"
[[ -x "$RENDERER" ]] || { echo "max-animation-render not found; build the app with Scripts/build-app.sh" >&2; exit 1; }
exec "$RENDERER" --html "$IN" --out "$OUT" --duration "$DUR" --fps "$FPS" --width 1920 --height 1080 --mode html
