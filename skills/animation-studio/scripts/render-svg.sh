#!/usr/bin/env bash
# Render a CSS-animated SVG to a 1920x1080 H.264 MP4 by seeking every Web Animation.
# usage: render-svg.sh <input.svg> <output.mp4> [seconds=10] [fps=30]
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
if [[ $# -lt 2 ]]; then echo "usage: render-svg.sh <input.svg> <output.mp4> [seconds=10] [fps=30]" >&2; exit 2; fi
IN="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
OUT="$2"
DUR="${3:-10}"
FPS="${4:-30}"
STUDIO="$("$HERE/find-studio.sh")"
RENDERER="$STUDIO/dist/Local Qwen Max.app/Contents/MacOS/max-animation-render"
[[ -x "$RENDERER" ]] || RENDERER="$STUDIO/.build/release/max-animation-render"
[[ -x "$RENDERER" ]] || { echo "max-animation-render not found; build the app with Scripts/build-app.sh" >&2; exit 1; }
TMP="$(mktemp -d "${TMPDIR:-/tmp}/studio-svg.XXXXXX")"
trap 'rm -rf "$TMP"' EXIT
python3 - "$IN" "$TMP/page.html" <<'PY'
import re, sys
svg = open(sys.argv[1], encoding="utf-8", errors="replace").read()
svg = re.sub(r"^\s*<\?xml[^>]*\?>\s*", "", svg)
svg = re.sub(r"^\s*<!DOCTYPE[^>]*>\s*", "", svg, flags=re.I)
html = ('<!doctype html><html><head><meta charset="utf-8"><style>'
        'html,body{margin:0;background:#000;overflow:hidden}'
        'svg{display:block;width:1920px;height:1080px}'
        '</style></head><body>' + svg + '</body></html>')
open(sys.argv[2], "w", encoding="utf-8").write(html)
PY
"$RENDERER" --html "$TMP/page.html" --out "$OUT" --duration "$DUR" --fps "$FPS" --width 1920 --height 1080 --mode css
