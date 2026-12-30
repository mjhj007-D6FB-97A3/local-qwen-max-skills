#!/usr/bin/env bash
# Render the bundled examples (photoreal mug still + 3 s orbit) with Bob.
# usage: render-mug-example.sh [out-dir]
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
SKILL="$(dirname "$HERE")"
STUDIO="$(cd "$SKILL/../.." && pwd)"
OUT="${1:-$STUDIO/.trials/bob-example-out}"
BOB="$SKILL/bin/bob-macos-arm64"
EX="$SKILL/examples"
mkdir -p "$OUT"

echo "Bob: $("$BOB" version)"
"$BOB" eval --json "$EX/mug_scene.pipe" > "$OUT/mug_scene.eval.json"
"$BOB" eval --render "$OUT/mug_scene.png" --out "$OUT/mug_scene.glb" --scene "$EX/mug_scene.pipe"
"$BOB" eval --render "$OUT/mug_orbit.y4m" --scene --out "$OUT/mug_orbit.glb" "$EX/mug_orbit.pipe"

FF="${FFMPEG:-}"
if [[ -z "$FF" ]]; then
  if command -v ffmpeg >/dev/null 2>&1; then FF="$(command -v ffmpeg)"
  elif [[ -x "$STUDIO/.trials/toolchain/bin/ffmpeg" ]]; then FF="$STUDIO/.trials/toolchain/bin/ffmpeg"
  fi
fi
if [[ -n "$FF" ]]; then
  "$FF" -y -loglevel error -i "$OUT/mug_orbit.y4m" -c:v libx264 -pix_fmt yuv420p -crf 20 -movflags +faststart "$OUT/mug_orbit.mp4"
  rm -f "$OUT/mug_orbit.y4m"
  echo "Wrote: $OUT/mug_scene.png, $OUT/mug_scene.glb, $OUT/mug_orbit.mp4, $OUT/mug_orbit.glb"
else
  echo "ffmpeg not found: kept $OUT/mug_orbit.y4m (convert with ffmpeg to MP4)" >&2
  echo "Wrote: $OUT/mug_scene.png, $OUT/mug_scene.glb, $OUT/mug_orbit.y4m, $OUT/mug_orbit.glb"
fi
