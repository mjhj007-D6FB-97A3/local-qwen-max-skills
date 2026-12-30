#!/usr/bin/env bash
# Render the bundled Max explainer example (10 s, 16:9) and run readcheck.
# usage: run-example.sh [out-dir]
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
SKILL="$(dirname "$HERE")"
STUDIO="$(cd "$SKILL/../.." && pwd)"
REPO="$SKILL/repo"
OUT="${1:-$STUDIO/.trials/explainer-example-out}"
mkdir -p "$OUT"

# Prefer the studio trial toolchain if present, else rely on PATH.
if [[ -d "$STUDIO/.trials/toolchain/node/bin" ]]; then
  export PATH="$STUDIO/.trials/toolchain/node/bin:$STUDIO/.trials/toolchain/bin:$PATH"
fi
if [[ -z "${EXPLAINER_PYTHON:-}" && -x "$STUDIO/.trials/toolchain/venv/bin/python" ]]; then
  export EXPLAINER_PYTHON="$STUDIO/.trials/toolchain/venv/bin/python"
fi
if ! command -v node >/dev/null 2>&1; then
  echo "node not found. Install Node 18+ or keep the trial toolchain at $STUDIO/.trials/toolchain." >&2
  exit 1
fi
if [[ ! -d "$REPO/node_modules/playwright-core" ]]; then
  echo "Installing explainer-video dependencies (2 packages)..."
  (cd "$REPO" && npm install --no-audit --no-fund)
fi

cd "$REPO"
echo "Rendering 10 s 1920x1080 example..."
node core/render/render-video.mjs ../examples/max-contract/index.html \
  --out "$OUT/max-contract-16x9.mp4" --aspect 16:9 --fps 30
echo "Running readcheck on 16:9 and 9:16..."
node core/render/readcheck.mjs ../examples/max-contract/index.html --aspect both > "$OUT/readcheck.json"
python3 - "$OUT/readcheck.json" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
aspects = {k: v.get("passed") for k, v in (d.get("aspects") or {}).items()}
print("readcheck passed:", d.get("passed"), "| aspects:", aspects)
if not d.get("passed"):
    sys.exit(1)
PY
echo "Wrote: $OUT/max-contract-16x9.mp4 and $OUT/readcheck.json"
