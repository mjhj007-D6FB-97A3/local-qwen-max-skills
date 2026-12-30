---
name: animation-studio
description: Create and render finished animations, 3D pieces and pixel films with Max's Animation Studio — HTML/Canvas to MP4 via Claude (with readcheck-style QA), Antigravity animated SVG + MP4, Bloodshot/AFTERLIGHT 3D title films with sound, Bob 3D photoreal stills/orbits + GLB, and pixelcore pixel-art films MP4 + GIF. Use when asked to make an animation, motion graphic, animated SVG, 3D title, 3D render, pixel film, or to drive Max's animation arms.
---

# Animation Studio — five arms

This skill preserves how Max's Animation Studio builds real, finished animations and 3D pieces. There are five arms; pick the one that matches the request, or use Max's tools and let Max choose.

| Arm | Best for | Output |
|---|---|---|
| **HTML/Canvas → MP4** | narrative 2D motion graphics, title sequences, illustrative shorts | 10 s default, 1920×1080, 30 fps, silent H.264 MP4 |
| **Antigravity vector** | web-ready animated SVGs: heroes, logos, icons, illustrations | pure SVG + CSS animation **and** a 10 s 1080p30 MP4 render |
| **Bloodshot 3D title** | cinematic 3D title / ident with sound | 4 s, 1920×1080, H.264 MP4 with stereo AAC audio (AFTERLIGHT engine) |
| **Bob 3D** | photoreal product/object stills, still lifes, 3D orbits | 1280×800 PNG still **or** 3 s 800×500 24 fps MP4 orbit, plus a GLB model (Bob 1.4 path tracer; Claude writes the scene, local templates as fallback) |
| **pixelcore** | lit layered pixel-art films and loops | 4–8 s 960×540 25 fps silent MP4 **plus a looping GIF** (pixelcore WebGL2 engine; Claude writes the scene, Canal Night palette templates as fallback) |

In Max the arms are tools `create_animation`, `create_vector_animation`, `create_bloodshot_title`, `create_3d_render` and `create_pixel_animation`. For a DSH agent working directly, this skill includes scripts to render HTML/SVG, generate an animated SVG with Antigravity, render an AFTERLIGHT title with Bloodshot, and drive the bundled Bob 3D and pixelcore runtimes. Details of the two newer arms (templates, env overrides, gotchas, QA) are in [references/studio-v2.md](references/studio-v2.md).

## Find the studio

Resolve this skill's directory (`HERE`), then run:

```sh
STUDIO="$("$HERE/scripts/find-studio.sh")"
echo "$STUDIO"
```

It checks `$ANIMATION_STUDIO_ROOT`, `$PWD/local-qwen-max`, `$PWD`, and the known workspace path. The studio contains:

- `dist/Local Qwen Max.app` — the app, including `Contents/MacOS/max-animation-render` (WebKit + AVFoundation renderer) and `Contents/MacOS/LocalQwenMax`.
- `.build/release/max-animation-render` — same helper from SwiftPM (fallback).
- `vendor/bloodshot/` — Kimi's verified Bloodshot 0.1.0 checkout (BLOOD 0.0.23 toolchain, AFTERLIGHT + other examples, and the full `skills/bloodshot/` skill).
- `skills/animation-studio/` — this skill's source.
- `docs/` and `dist/` — samples and Max-built films.

## Arm 1 — HTML/Canvas → MP4

**Direct command** (for an existing deterministic HTML file):

```sh
"$HERE/scripts/render-html.sh" input.html output.mp4 10 30
```

**HTML contract** (enforced by prompt + validation in the app; the renderer fails if `window.__seek` is missing):

- The page must define `window.__seek = function(t) { ... }` for seconds `t` from 0 to the duration. It synchronously resets and draws the complete frame for that time. Call `window.__seek(0)` once at the end of the script.
- All motion is a pure function of `t`. No `requestAnimationFrame`, timers for motion, CSS animations/transitions, `Date.now()` or `performance.now()`; no external assets, fonts, scripts, images or URLs. System fonts only.
- Canvas is recommended: `<canvas width="1920" height="1080">`, `html,body{margin:0;overflow:hidden;background:#000}` and `canvas{display:block}`. Keep each frame under ~25 ms.
- Keep text within 96 px safe margins, measure with `ctx.measureText`, avoid clipping. Only the intended on-screen text.
- Author a designed piece: 0–1.4 s opening, 1.4–8.3 s development, 8.3–10 s resolution ending on a composed frame; depth, atmosphere, eased motion, a recognisable subject. See [references/three-arms.md](references/three-arms.md) for the full prompt used by Max.

Through Max, the app sends the brief to Claude Opus (stateless Claude Code specialist, low effort) to write the HTML, validates it, retries once, then renders and attaches a card. In a direct DSH session you can author the HTML yourself or use an LLM, save it, and call `render-html.sh`.

Example input: [examples/seek-orbit.html](examples/seek-orbit.html). Renderer modes: `--mode html` (this arm, uses `window.__seek`) and `--mode css` (Arm 2).

## Arm 2 — Antigravity vector (animated SVG + MP4)

Antigravity's Pro tier (signed-in app; code-based animation) is very good at pure SVG + CSS animated illustrations. **Antigravity's agent has tools; the brief must explicitly forbid them**, otherwise it may try `read_file` and stop for approval. The exact prompt that works is in `VectorStudio.swift` and [references/three-arms.md](references/three-arms.md); the hard rules are:

- Return only one complete `<svg ...>...</svg>` document; no markdown fences or commentary.
- Pure SVG + **CSS `@keyframes` / `animation`** only. No JavaScript (`<script>`, event attributes), no `<foreignObject>`, no external images/fonts/URLs, no `<iframe>`. The local CSS-seek renderer pauses every Web Animation and seeks `currentTime`, so CSS keyframes are required (SMIL-only SVGs are not seekable by this renderer).
- `viewBox="0 0 1200 675"`; explicit background rect; system fonts; title and caption inside 70 px safe margins; rich looping motion, central subject, under ~1.5 MB.

**Generate an animated SVG with Antigravity (direct):**

```sh
"$HERE/scripts/antigravity-svg.py" --prompt-file brief.txt --out animation.svg
```

The script auto-launches Antigravity in the background if needed, uses a unique "Max vector …" title, starts `agentapi new-conversation --model=pro`, finds the conversation via the local summary DB (or the CLI JSON if it returns first), stops the possibly-blocking CLI, polls the conversation DB for the completed reply, extracts/validates the SVG and writes it. Allow 1–5 minutes. It prints a JSON summary on stdout. If it reports "needs approval", Antigravity tried to use a tool — rewrite the prompt with the explicit no-tools wording.

**Render the SVG to MP4:**

```sh
"$HERE/scripts/render-svg.sh" animation.svg output.mp4 10 30
```

This wraps the SVG in HTML (`svg{display:block;width:1920px;height:1080px}`) and runs `max-animation-render --mode css`. CSS-seek rendering costs ~0.6–0.8 s/frame, so a 10 s render is ~2.5–3.5 min; 5 s is ~100 s. The SVG itself is the web-ready deliverable; the MP4 is a convenience.

Through Max: tool `create_vector_animation` (args: `subject`, `title`, optional `caption`, `palette`, `style`, `duration_seconds` 5–20, default 10). Contributor: Antigravity. The reply card has **SVG**, **Open**, **Reveal**. Antigravity keeps the conversation in its local history under "Max vector …"; nothing passes between calls. Example: [examples/night-bloom.svg](examples/night-bloom.svg) (49 KB, 29 `@keyframes`, no script).

## Arm 3 — Bloodshot 3D title (AFTERLIGHT)

Kimi's verified AFTERLIGHT engine is vendored at `$STUDIO/vendor/bloodshot/` (BLOOD 0.0.23 + toolchain). It compiles and renders a 4 s 1080p title film with MetalRT path tracing and procedural stereo sound.

**Direct command (parameterised AFTERLIGHT title):**

```sh
"$HERE/scripts/bloodshot-afterlight.py" \
  --title "Orca's Tide" --caption "A small light, a wide sea." \
  --overline "A MAX ANIMATION" --fast --out "Orca's Tide.mp4"
```

`--fast` = 30 fps, 16 spp, 4 bounces, 2 denoise passes (~3 min on this Mac). Default full = 60 fps, 48 spp, 6 bounces, 3 denoise passes (Kimi measured ~10 min; not re-run end-to-end by us). The script derives a new film from `src/examples/flagship/afterlight.blood` in a temporary copy of the checkout's example folder, renames namespace/functions, substitutes title/caption/overline, shrinks the title for long titles, renders, copies the MP4 to `--out`, and cleans up. Output is 4.0 s, 1920×1080, stereo AAC.

**To author a brand-new Bloodshot film** (beyond AFTERLIGHT), use the full skill bundled in the checkout: `$STUDIO/vendor/bloodshot/skills/bloodshot/SKILL.md` (also at `~/Documents/kimi/tasks/2026-12-30/13-53-58-a8afa092/skill-work/bloodshot/`). Its 18 references cover Bloodshot's 3D, materials, simulation, 2D/kinetic type, compositing, audio and QA. Kimi's 32-second audio-reactive four-scene sample *Lagos After Dark: New Year 2027* is in the 29 Dec task checkout (`.../2026-12-29/17-33-10-5f0b7d78/bloodshot/src/examples/flagship/new_year.blood`) and is a good reference for multi-scene work.

Through Max: tool `create_bloodshot_title` (args: `title` required; optional `caption`, `overline`, `subject`, `quality` `full`|`fast`). No AI specialist is called; it renders locally. The card reads "MP4 with sound". `MAX_BLOODSHOT_FPS`, `MAX_BLOODSHOT_QUALITY`, `MAX_BLOODSHOT_CACHE` and `BLOODSHOT_ROOT` are test/path overrides.

**Bloodshot gotchas:** run from the checkout root; the cache (`XDG_CACHE_HOME`, `BLOOD_CACHE_DIR`) must be outside the checkout; deliver the final MP4, not a partial temp file; verify duration, fps, dimensions and the stereo audio track; don't leave a film source or partial files in the checkout. The full 60 fps profile is Kimi's verified setting; our live verification was `fast` (181 s).

## Verify before claiming success

Never describe a film or path that does not exist. After any render:

```sh
"$HERE/scripts/probe-video.sh" output.mp4
ls -lh output.mp4
```

`probe-video.sh` reports duration, dimensions, fps and audio-track count using AVFoundation. Expected: Arm 1/2 = MP4 with video track and no audio; Arm 3 = 4.0 s, 1920×1080, stereo audio (`audio_tracks=1`). For an SVG, check `<svg`, `</svg>`, `@keyframes`, `<script` absent, and byte size.

## Through Max (the app)

Max (Local Qwen Max, Max mode) exposes the five arms as Ollama tools; the app runs the local model's tool loop, saves outputs to `~/Library/Application Support/Local Qwen Max/Animations/` (override `MAX_ANIM_OUT_DIR` for tests) and shows an artifact card:

- `create_animation` → `sources/MaxCore/AnimationStudio.swift`; Claude Opus low effort, 360 s timeout; contributor Claude.
- `create_vector_animation` → `Sources/MaxCore/VectorStudio.swift`; Antigravity Pro; contributor Antigravity; SVGs and MP4s.
- `create_bloodshot_title` → `Sources/MaxCore/BloodshotStudio.swift`; local Bloodshot; contributor none; MP4 with sound.
- `create_3d_render` → `Sources/MaxCore/BobStudio.swift`; Claude writes a Bob-Pipe scene (low effort, 300 s timeout), Bob 1.4 renders locally; verified local studio templates (mug, vase, sculptural still) are the fallback when Claude is unavailable; contributor Claude or `Bob 1.4 local template`; PNG still or MP4 orbit + GLB companion.
- `create_pixel_animation` → `Sources/MaxCore/PixelStudio.swift`; Claude writes a pixelcore `main.js`, validated by `node-run.mjs` + `preview.mjs` then captured by headless Chrome + ffmpeg; verified Canal Night template with night/dusk/dawn/ice palette is the fallback; contributor Claude or `pixelcore local template`; MP4 + GIF companion.

`runMaxChat` has an explicit-arm nudge: if the user's message names one of these tools (or says Bloodshot/AFTERLIGHT, Antigravity + SVG/vector, Bob/Bob 3D, or pixelcore/pixel film/pixel art), and the local model's first response does not call it, Max is nudged once so it cannot skip the arm or invent a path. `MAX_DEBUG_TOOLS=1` prints the tool calls/results. Smoke flags: `MAX_SMOKE=1` with `MAX_SMOKE_ANIMATION=1` (HTML arm; prompt names `create_animation`), `MAX_SMOKE_VECTOR_ARM=1`, `MAX_SMOKE_BLOODSHOT_ARM=1`.

**To ask Max for an animation** (Max mode):
- HTML: *"Make a 10-second animation. Use best tools available. Subject is yours to choose."* or *"Use create_animation to…"*
- Vector: *"Use Antigravity to make an animated SVG hero about … titled '…'."*
- Bloodshot: *"Use Bloodshot to make a 3D title film: title '…', caption '…', overline '…', quality fast."*
- Bob: *"Use create_3d_render (Bob 3D) to make a 3D orbit film titled 'Jade Orbit': a jade ceramic sphere with a brass ring on a white marble plinth … Mode: orbit."* (or `mode: still` for a 1280×800 PNG)
- pixelcore: *"Use create_pixel_animation (pixelcore) to make a 4-second pixel film titled 'Ember Canal': a lantern-lit narrowboat drifting under a stone bridge at sunset … Palette: dusk orange and violet."*

## Preserved work and references

- Max-built samples: `dist/Thread Through the Grid - Max Animation.mp4` (HTML, Claude), `dist/Night Bloom - Max Vector.svg` + `.mp4` (Antigravity), `dist/Orca's Tide - Max Bloodshot Title.mp4` (Bloodshot), `dist/Morning Mug - Max 3D Still.png` (Bob, Claude-authored still), `dist/Jade Orbit - Max 3D Orbit.mp4` + `Jade Orbit - Max 3D Model.glb` (Bob, local template orbit), `dist/Ember Canal - Max Pixel Film.mp4` + `.gif` (pixelcore, dusk template).
- Arm validation samples: `docs/antigravity/`, `docs/bloodshot/`; contact sheets in `docs/screenshots/`.
- Source: `Sources/MaxCore/{AnimationStudio,VectorStudio,BloodshotStudio,BobStudio,PixelStudio}.swift`, `Sources/MaxAnimRenderer/main.swift`, `Sources/LocalQwenMax/{AppState,SmokeRunner}.swift`.
- Deeper notes: [references/three-arms.md](references/three-arms.md) (HTML, vector, Bloodshot) and [references/studio-v2.md](references/studio-v2.md) (Bob 3D, pixelcore, renderer QA, Claude auth sync); tests: `Tests/MaxCoreTests/{AnimationStudioTests,StudioArmsTests,BobStudioTests,PixelStudioTests,MagazineTests}.swift` (128 tests in the whole suite; 10 opt-in live checks skipped by default).
- This skill is packaged as `dist/animation-studio.skill` by `Scripts/package-skill.sh` and installed into the workspace `.dsh/skills/` (and `~/.dsh/skills/` when writable).

## Studio Magazine and periodic review

Max reaches these arms and the rest of the studio through the **Magazine** sheet (header → Magazine, or File → Magazine…). It is backed by `skills/magazine.json` — one entry per arm, skill and plugin with `id`, `kind`, `name`, `status`, `summary`, `location`, `details`, `path` and optional `statusNote` — and drawn by `Sources/LocalQwenMax/Views/MagazineSheet.swift` / `Sources/MaxCore/Magazine.swift`. The sheet shows Ready / Needs-attention badges, Open and Reveal for paths that exist, and a Run review button.

Review the shelf with:

```sh
python3 Scripts/review-magazine.py --sync     # validate, repackage skill, update statuses + lastReviewed
python3 Scripts/review-magazine.py --no-write # report only
```

The review checks all five arms' source files and runtimes (Bob binary 1.4, pixelcore runtime/template/node/Chrome wrapper/ffmpeg), validates this skill (frontmatter, required files, executable scripts, workspace install matching source, `.skill` zip current, renderer helper, vendored AFTERLIGHT template), checks Kimi's Bloodshot skill and VoiceStudio, and checks the plugins (Kimi Cooperation, DSH Blender MCP, Antigravity Blender/CAD). It appends a dated section to `docs/MAGAZINE-REVIEW.md` and exits non-zero if anything needs attention.

A scheduled monthly review runs on the 1st at 09:00 Europe/London in a new conversation (created 30 Dec 2026, first run 1 Jan 2027). It runs the review, reports what is ready, and adds newly verified skills or plugins to the magazine (e.g. Kimi's shapeshifting/morphing transitions when finished).

## Extending the studio

To add another arm: create a `XxxStudio` in `Sources/MaxCore` exposing `toolDefinitions()` and `executeTool(arguments:)` returning `(content, artifact: AnimationArtifact?, contributor: String?)`; add the tool definitions to `runMaxChat`, handle the tool name there (artifacts, contributors, status text, nudge detection), add a `SmokeRunner` section, unit/live tests, and update this skill. Every arm must save deliverable files, validate inputs, bound runtime, kill stray processes with SIGKILL escalation, and verify its own output before reporting success.
