---
name: bob-3d
description: Create photoreal 3D stills, short 3D motion clips, GLB models and 3D scenes with Bob — a bundled single-binary, MIT-licensed, agent-native 3D modeller and CPU/Metal path tracer. Use for product shots, object renders, turntables, 3D titles, printable parts or 3D scenes without Blender.
---

# Bob 3D — photoreal stills and 3D motion

Bob is a tiny agent-native 3D engine (language + modeller + lighting + path tracer + exporter) in one static binary. It is **Sculta-Pipe compatible** and adds photoreal lighting, `photo()` room presets, animation frames, rigs, physics, fur/weather and `text3d()`. This skill bundles the verified **v1.4** macOS arm64 binary, Bob's own skill/reference notes, and the tested examples.

| Item | Value |
|---|---|
| Binary | `bin/bob-macos-arm64` (1,284,896 B, v1.4, MIT, SHA-256 `5b0856df…f240d`) |
| Runs | Local only; offline after download; Apple M5 Pro Metal ~3.8 s for a 1280×800 128-spp still |
| Writes | `.pipe` scene scripts → PNG stills, GLB / STL / 3MF / STEP / OBJ / USDZ, Y4M/GIF frames → MP4 via ffmpeg |
| No | Audio (pair with an audio arm/ffmpeg), built-in editor, bundled MCP server (CLI is primary) |

## Quick start

```sh
HERE="<this skill folder>"
BOB="$HERE/bin/bob-macos-arm64"
"$BOB" version          # 1.4
"$BOB" spec             # the whole language & commands (~3.4 KB)
"$BOB" spec photo       # topic: materials | scene | anim | rig | sculta | cli | all
```

Rendering the bundled examples (writes into `$OUT`, default `$HERE/../../.trials/bob-example-out`; set `FFMPEG` or have `ffmpeg` on `PATH`):

```sh
"$HERE/scripts/render-mug-example.sh" [out-dir]
```

What it runs, and what the trial measured on this Mac:

```sh
"$BOB" eval --json "$HERE/examples/mug_scene.pipe"                       # ~4 ms, ok:true, 7/7 watertight
"$BOB" eval --preview "$HERE/examples/mug_scene.pipe"                    # 1.9 s quick look
"$BOB" eval --render out/mug_scene.png --out out/mug_scene.glb \
       --scene "$HERE/examples/mug_scene.pipe"                          # 3.8 s, 1280×800, 128 spp
"$BOB" eval --render out/mug_orbit.y4m --scene --out out/mug_orbit.glb \
       "$HERE/examples/mug_orbit.pipe"                                  # 16.9 s, 72 frames (3 s @ 24 fps)
ffmpeg -y -i out/mug_orbit.y4m -c:v libx264 -pix_fmt yuv420p -crf 20 \
       -movflags +faststart out/mug_orbit.mp4                          # 0.12 s
```

`mug_scene.pipe` (53 lines, 7 watertight parts: oak table, walnut coaster, revolved teal stoneware mug with tube handle, coffee, linen napkin, brass spoon, coffee beans; `photo()` window light) produced a genuinely photoreal 1280×800 still. Its GLB (145 KB) is readable by Sculta (`sculta inspect`) and Blender. `mug_orbit.pipe` adds a camera orbit with `camera(…sin/cos(t)…, aperture=0)` and `photo(size=(800,500), spp=32, frames=72, fps=24)`. Sample outputs are preserved in the studio at `docs/trials/3d/bob-mug-scene.png`, `bob-mug-orbit-3s.mp4`, `bob-mug-scene.glb`, `bob-mug-orbit-contact-sheet.png`.

## Writing a scene

Follow Bob's own notes: [references/upstream-SKILL.md](references/upstream-SKILL.md) and [references/upstream-scenes.md](references/upstream-scenes.md); the full command reference is `"$BOB" spec all` and the README is [references/upstream-README.md](references/upstream-README.md). Essentials:

1. **Run `bob spec` first.** The language fits on one screen; ask for a topic only when needed.
2. **Model & check before rendering:** `"$BOB" eval --json scene.pipe` takes milliseconds. Fix until every part is `WT=ok` (`watertight: true`), the expected `g` (genus) and piece count, and zero warnings. Errors give line and column.
3. **Look once cheaply:** `--preview` (400 px, 8 spp) or `--fast` (0.24 s, 1280×800, flat draft), then make the final render.
4. **Photoreal:** one `photo()` line sets a room, window light and lens; `mat(color="#hex")` is sRGB; lights are watts (≈10 W area light 0.5 m from a small part, ≈300 W at 2–3 m for a table); `photo(size=(W,H), spp=…, frames=…, fps=…)` controls quality/animation. The 1280×800 128-spp still took 3.78 s (Metal, 6,924 tris, 2 lights, bounces 6).
5. **Export:** add `--out model.glb` (also STL/3MF/STEP/OBJ/USDZ; `.blend`/`.fbx` need Blender). Batch with `--out-dir` or `--variant` when making sizes/colours.

## Gotchas

- **One material per part** — split differently coloured pieces into separate parts. `coffee beans` in the demo read like glossy pebbles; use rougher material/scale for beans.
- **Orbit + depth of field:** set `aperture=0` for low-spp orbit frames; otherwise foreground objects passing the lens ghost with defocus.
- **Render cost** scales with frames × resolution × spp. Preview/fast first.
- **No audio** and **no built-in editor** (`bob-live` is separate). macOS arm64 binary is author-labelled experimental (it worked flawlessly here; it is the release's own asset, checksum-verified).
- **MCP server not bundled:** the repo has a separate stdlib Python file (`tools/mcp/bob-mcp.py`); use the CLI unless you fetch that script. `"$BOB" mcp` is not a command.
- `--fast` is visibly flatter; use it only for drafts. 32-spp orbit frames are softer than a 128-spp still.
- ffmpeg is not bundled: `ffmpeg` on `PATH`, or the studio trial toolchain at `.trials/toolchain/bin/ffmpeg` (imageio-ffmpeg). Without ffmpeg, keep the Y4M or render frames.

## Verify before claiming success

- `bob eval --json scene.pipe` → `"ok": true`, every part `watertight: true`, expected `g`, 0 warnings.
- Output files exist and are non-trivial: `ffmpeg -hide_banner -i clip.mp4` (duration ≥ 1 s, e.g. 3.00 s @ 24 fps), `sips -g pixelWidth -g pixelHeight still.png` (1280×800), `bob eval --out model.glb` + independent `sculta inspect model.glb` (if Sculta is available).
- Look at a frame or contact sheet yourself before presenting.

## Where this came from

Trial evidence, exact timings and remaining next steps: `docs/TRIALS-2026-12-30.md` and `docs/trials/3d/`. Upstream: [Bndrwe/bob](https://github.com/Bndrwe/bob) v1.4 (MIT) — see `LICENSE`; the bundled binary is the unmodified `bob-macos-arm64` release asset. Bob's scripts are Sculta-Pipe compatible; Sculta (MIT, exact CAD + MCP) is the companion tool for STEP/parametric CAD, not included in this skill.

Not yet wired as a Max app tool (no `create_bob_scene` in Max's loop); it is a ready local skill/CLI on the Studio Magazine shelf and can be called by a DSH agent directly.
