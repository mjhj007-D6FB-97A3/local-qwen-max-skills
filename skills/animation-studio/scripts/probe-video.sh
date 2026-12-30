#!/usr/bin/env bash
# Print duration, dimensions, fps and audio-track count for a rendered video.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
if [[ $# -lt 1 ]]; then echo "usage: probe-video.sh <video.mp4>" >&2; exit 2; fi
exec swift "$HERE/probe-video.swift" "$1"
