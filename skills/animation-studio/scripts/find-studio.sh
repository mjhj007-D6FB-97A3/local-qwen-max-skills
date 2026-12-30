#!/usr/bin/env bash
# Print the Animation Studio project root. Override with ANIMATION_STUDIO_ROOT.
set -euo pipefail

candidates=()
if [[ -n "${ANIMATION_STUDIO_ROOT:-}" ]]; then candidates+=("$ANIMATION_STUDIO_ROOT"); fi
candidates+=("$PWD/local-qwen-max" "$PWD" "$HOME/Documents/deepseek-harness/default-workspace/local-qwen-max" "$HOME/Documents/deepseek-harness/default-workspace/local-qwen-max")

for root in "${candidates[@]}"; do
  [[ -d "$root" ]] || continue
  if [[ -x "$root/dist/Local Qwen Max.app/Contents/MacOS/max-animation-render" || -x "$root/.build/release/max-animation-render" ]]; then
    cd "$root" && pwd
    exit 0
  fi
done

echo "Animation Studio root not found. Set ANIMATION_STUDIO_ROOT to the local-qwen-max folder." >&2
exit 1
