---
name: explainer-video
description: Render deterministic 1080p and 9:16 explainer / motion-graphics films from 133 pure-code Three.js, WebGL and Canvas templates or custom ExplainerStage scenes, with procedural audio, an automated text-overlap/clipping QA gate (readcheck) and contact sheets. Use for explainer videos, launch/pitch films, vertical shorts, data-driven motion graphics and kinetic typography.
---

# explainer-video — deterministic motion graphics with QA

This skill bundles `doorlessai/explainer-video` **v4.0.0** (MIT — see `LICENSE`): a runtime for Canvas/Three.js motion graphics, **133 deterministic templates**, a Playwright + ffmpeg renderer, a procedural audio builder, and **readcheck** — an automated QA gate for clipped/overlapping text and blank/frozen frames on **16:9 and 9:16**. It is the source of the trial film *Max · One Contract, Every Frame* (custom 10 s 1080p30 in 11.5 s, 9:16 version, audio build, readcheck 0 issues).

Bundled layout: `repo/` is the upstream project without its 210 MB documentation gallery (core runtime + all 133 styles + upstream skill + package files + `node_modules`), `examples/max-contract/` is our authored scene, `scripts/run-example.sh` renders it.

| Needs | Notes |
|---|---|
| Node ≥ 18 (tested 22.24) | `.trials/toolchain/node/bin` has the trial toolchain; or any Node install |
| Google Chrome | Auto-detected from `/Applications/Google Chrome.app` (or `CHROME_PATH`); no Chromium download |
| `ffmpeg` | On `PATH` or `.trials/toolchain/bin/ffmpeg` (imageio-ffmpeg 7.1). `ffprobe` is not used |
| Python + Pillow, **numpy**, **scipy** | For readcheck motion metrics (`numpy`) and `build-film` audio (`numpy`+`scipy`); set `EXPLAINER_PYTHON` to a venv with them — `.trials/toolchain/venv/bin/python` has Pillow/numpy/scipy |
| Network | None for deterministic rendering; optional `edge-tts` voice needs network and is not installed |

## Quick start

```sh
HERE="<this skill folder>"; REPO="$HERE/repo"
export PATH="$HERE/../../.trials/toolchain/node/bin:$HERE/../../.trials/toolchain/bin:$PATH"   # or your own node/ffmpeg
export EXPLAINER_PYTHON="$HERE/../../.trials/toolchain/venv/bin/python"                         # Pillow+numpy+scipy
cd "$REPO"
npm install                       # only if node_modules is missing (2 packages, ~1 s, 42 MB)

# 1) Our authored example (10 s, 1920×1080, 30 fps) — ~11 s
node core/render/render-video.mjs ../examples/max-contract/index.html \
     --out out/max-contract-16x9.mp4 --aspect 16:9 --fps 30

# 2) Vertical version (1080×1920, 10 s) — ~11 s
node core/render/render-video.mjs ../examples/max-contract/index.html \
     --out out/max-contract-9x16.mp4 --aspect 9:16 --fps 30

# 3) Automated QA on both aspects — ~4 s, must report "passed": true, "issues": []
node core/render/readcheck.mjs ../examples/max-contract/index.html --aspect both

# 4) Built-in styled template (133 available; 8 s 720p verified)
node core/render/render-video.mjs algorithm-manim-canvas --out out/template.mp4 --aspect 16:9 --fps 30
node core/cli.mjs list            # list all 133 templates

# 5) Full film: QA + procedural BGM/Foley + mux (no voice) — ~21 s
node core/build-film.mjs ../examples/max-contract/index.html --out out/max-film.mp4 --aspect 16:9 --fps 30 --no-voice
```

Or run the bundled example end to end:

```sh
"$HERE/scripts/run-example.sh" [out-dir]     # 16:9 render + readcheck; default out-dir: .trials/explainer-example-out
```

Voice is opt-in (network, free `edge-tts` or macOS `say` fallback) and was **not** tested in the trial; silent renders and procedural audio need no external services. The docs claim −14 LUFS; the trial's 10 s no-voice build measured −16.1 LUFS / −1.3 dBFS peak, so treat loudness as approximate.

## Writing a scene

- Templates are bespoke demo films (styles in `repo/styles/<id>/`), **not fill-in-the-blank generators**; use them as visual design references or remix their code. Inspect `repo/skills/explainer-video/references/style-catalog.md` and `node core/cli.mjs list`.
- A custom scene imports the runtime, e.g. `import { ExplainerStage } from "/core/runtime/stage.js";` and `import { TAU, clamp, lerp, smoothstep, Easing, createRng, springStagger } from "/core/runtime/motion.js";` (see `examples/max-contract/index.html`, ~600 lines, plain JS). The runtime binds `window.seekTo(t)`, `window.render`, `window.READY`, `window.DUR`, `window.EXPLAINER_META`; rendering waits for READY and seeks frame by frame — every frame must be a pure function of `t` (no wall clock/random; two independent 2 s renders were byte-identical).
- Lay out separately for 16:9 and 9:16 (the trial's example stacks type/centres a ring in portrait; it does not squash). Keep text inside safe areas — `readcheck` catches overflow over 16:9 and 9:16, text-on-text collisions, blank/frozen frames.
- `render-video.mjs` options: `--aspect 16:9|9:16`, `--fps`, `--duration`, `--scale`, `--out`, `--webp`, `--poster`, `--audio`. `core/cli.mjs render <style-or-html> --out …` is the higher-level wrapper.
- Fonts: templates use system/installed fonts; the example was verified on this Mac with its editorial serif/sans pairings.

## Bridging to Max's HTML/Canvas arm

Same discipline as Max's `window.__seek(t)` contract. A scene can be bridged with a small shim (`window.__seek = t => stage.seekTo(t)`), **but** pages import `/core/runtime/*` over HTTP, so they are not self-contained single files; Max's WebKit renderer would need the runtime served or inlined. Today the recommended use is:
1. **Port `readcheck`'s QA concept** (text clipping/overlap, safe areas, blank/frozen frames, both aspects) into Max's HTML arm — the highest-value, lowest-dependency piece.
2. Optionally vendor `core/runtime/` + `readcheck` + 3–5 reference styles for a later optional "explainer" tool; the full pipeline needs Node + Chrome + ffmpeg + Python (numpy/scipy), none of which the Max app currently bundles.

## Verify before claiming success

- `readcheck` output ends with `"passed": true` and `"issues": []` for both aspects.
- MP4: 10.00 s, 1920×1080 (or 1080×1920), 30 fps — check with `ffmpeg -hide_banner -i out.mp4`; audio build should show an AAC 48 kHz stereo stream.
- Determinism: render a 2 s segment twice and compare MD5 (verified identical).
- Inspect a frame/contact sheet yourself; the bundled `examples/max-contract/contact-sheet.jpg` and `readcheck.json` are the trial's evidence.

## Provenance

Trial evidence and timings: `docs/TRIALS-2026-12-30.md`, samples in `docs/trials/explainer-video/` (`max-contract-16x9.mp4`, `max-contract-9x16.mp4`, `max-contract-with-audio-16x9.mp4`, `template-algorithm-manim-8s-720p.mp4`, `max-contract-contact-sheet.jpg`). Upstream: [doorlessai/explainer-video](https://github.com/doorlessai/explainer-video) v4.0.0 (MIT, `LICENSE`); upstream docs are online — only the 210 MB `docs/` gallery was excluded from the bundle. The scene `examples/max-contract/` is ours (written from scratch for the trial). Not yet wired as a Max app tool; it is a ready local skill on the Studio Magazine shelf.
