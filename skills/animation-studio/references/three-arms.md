# Animation Studio — reference notes

Preserved from the 30 December 2026 build. Everything here was exercised on this Mac; unverified items are marked.

## Layout

```
local-qwen-max/
  dist/Local Qwen Max.app/Contents/MacOS/max-animation-render   # WebKit + AVFoundation helper
  dist/Local Qwen Max.app/Contents/MacOS/LocalQwenMax           # the app
  Sources/MaxCore/AnimationStudio.swift                        # HTML/Canvas arm (Claude)
  Sources/MaxCore/VectorStudio.swift                           # Antigravity vector arm
  Sources/MaxCore/BloodshotStudio.swift                        # Bloodshot AFTERLIGHT arm
  Sources/MaxAnimRenderer/main.swift                           # renderer source (html + css modes)
  vendor/bloodshot/                                            # Kimi's verified Bloodshot 0.1.0 checkout
  skills/animation-studio/                                     # this skill
  docs/antigravity/, docs/bloodshot/, docs/screenshots/        # samples + contact sheets
  dist/                                                        # Max-built films + app zip
```

`max-animation-render` flags: `--html <file> --out <mp4> --width 1920 --height 1080 --fps 30 --duration <s> [--mode html|css]`.
HTML mode calls `window.__seek(t)`; CSS mode pauses every Web Animation (`document.getAnimations()`), then per frame sets `currentTime = t*1000`. Frame budget measured: HTML seek ≈ 0.03 s/frame (10 s render ≈ 9–10 s); CSS seek ≈ 0.6–0.8 s/frame (10 s render ≈ 3 min). Output: H.264 MP4 at 16 Mbps, 30 fps, no audio (the renderer does not mux audio).

## Max's tools

All three are Ollama tool definitions in `Sources/LocalQwenMax/AppState.swift` (`runMaxChat`). Inputs are JSON arguments; results update an `AnimationArtifact` on the assistant `ChatMessage`, shown as a card with Open/Reveal (+ SVG for vector) and the output path.

| Tool | Args | Engine | Contributor | Artifact |
|---|---|---|---|---|
| `create_animation` | subject, title, caption?, palette?, style?, duration_seconds? (5–20, default 10) | Claude Opus via Claude Code, low effort, 360 s timeout, fresh temp config, `--tools ""` | Claude | MP4, 1920×1080, 30 fps, `seconds` = requested |
| `create_vector_animation` | same args | Antigravity Pro (agentapi), prompt + non-blocking bridge, then CSS-seek renderer | Antigravity | MP4 path + `vectorPath` SVG, engine `antigravity-vector` |
| `create_bloodshot_title` | title (required), caption?, overline?, subject?, quality? (`full`/`fast`) | local Bloodshot 0.1.0 / BLOOD 0.0.23, AFTERLIGHT template | none | MP4, 4.0 s, 1920×1080, fps 60 (full) or 30 (fast), engine `bloodshot-afterlight`, stereo audio |

`ChatMessage.artifacts: [AnimationArtifact]?`; `AnimationArtifact` fields: `id, title, subject, path, seconds, width, height, fps, method, vectorPath?, engine?`.

**Explicit-arm nudge.** In `runMaxChat`, the last user message is scanned for `create_bloodshot_title`/`bloodshot`/`afterlight`, `create_vector_animation`/Antigravity+svg/vector, or `create_animation`. If the first model response does not call that tool, Max appends the model's text and a user nudge: *"You have not called `<tool>` yet. You must call ... Do not describe an animation or film you have not generated, and never invent a file path. If the tool returns ERROR, report what went wrong."* This was added after the local model skipped Bloodshot and invented `/…/orcas-tide-full.mp4`. It works on rerun. `MAX_DEBUG_TOOLS=1` prints `[max-tool]` lines.

**Limits:** up to two animation tool calls per turn. `artifacts` persist in the chat JSON (optional fields decode as nil for old chats). Output directory: `MAX_ANIM_OUT_DIR` if set, else `~/Library/Application Support/Local Qwen Max/Animations/`.

## Arm 1 — HTML/Canvas prompt contract

The prompt used in `AnimationStudio.animationPrompt` asks Claude for:

- ONE complete HTML document in a single ```html fence; no commentary.
- `window.__seek = function(t) { ... }` synchronously resets and draws the whole frame for t ∈ [0, duration]; call `window.__seek(0)` at the end.
- Pure function of t: no rAF, timers for motion, CSS animations/transitions, Date.now/performance.now for motion, no external resources. System fonts only.
- Canvas 1920×1080, `<canvas width="1920" height="1080">`, body margin 0, dark background; seeded randomness precomputed; under ~25 ms/frame.
- Text inside 96 px safe margins; title ≥ 84 px, caption ≥ 30 px; only title/caption as text; no debug/AI mentions.
- 10-second film arc: 0–1.4 s opening + title; 1.4–8.3 s development; 8.3–10 s resolution on a composed final frame, caption around 7.6–9.6 s.
- Signature-short quality bar: depth, atmosphere, motivated eased motion, recognisable subject, not stock gradients/clip-art.

Validation (`AnimationStudio.validate`): ≥ 500 chars, `window.__seek`, canvas/svg, no external scripts/stylesheets/@import/fetch/XHR/iframe/video/audio, no `http(s)://` except SVG namespaces. One repair attempt with feedback. Then render + save.

Known failure: at Claude `--effort high`, the HTML did not complete within 210 s. `--effort low` completes in ~140 s; default is low / 360 s. `MAX_ANIM_CLAUDE_EFFORT`, `MAX_ANIM_CLAUDE_TIMEOUT`, `MAX_ANIM_DEBUG_DIR` are diagnostics.

## Arm 2 — Antigravity bridge

`agentapi` is `~/.gemini/antigravity/bin/agentapi` (a shell wrapper around the app's `language_server agentapi`). It needs `ANTIGRAVITY_LS_ADDRESS=127.0.0.1:<httpPort>` and `ANTIGRAVITY_CSRF_TOKEN=<csrfToken>` read from the newest live `~/.gemini/antigravity/daemon/hub_<port>.json` (check `pid` alive). Launch the app with `open -g -a Antigravity` when no hub exists.

`agentapi new-conversation --model=pro --title="Max vector <token>" -- <prompt>` normally returns JSON `{"response":{"newConversation":{"conversationId":…}}}` in ~1 s, but on a long animated-SVG generation it can block for minutes and ignore SIGTERM/SIGINT. Robust recipe (implemented in `VectorStudio.swift` and `antigravity-svg.py`):

1. Use a unique title. Start agentapi with stdout/stderr in a temp dir, do NOT wait for exit.
2. Find the conversation id: parse the CLI JSON when available, or query a copied snapshot of `~/.gemini/antigravity/conversation_summaries.db` (`SELECT conversation_id FROM conversation_summaries WHERE title = ? ORDER BY last_modified_time DESC LIMIT 1`). Allow up to 90 s.
3. Stop agentapi if still running (terminate, brief grace, SIGKILL). The hub keeps executing the conversation.
4. Poll a copied snapshot of `~/.gemini/antigravity/conversations/<id>.db` (+ `-wal`, `-shm`): rows in `steps` (`idx, step_type, status, step_payload`). Completed assistant answer: last row `step_type=15`, `status=3`; response is protobuf top-level field `20`; inside it field `1` (also `8`) is the full answer text (UTF-8). Pending tool approval shows as `status=9` (often on step_type 132); stop with a clear error. Timeout default 360 s.
5. Extract `<svg ...>` … `</svg>`; validate (see below); save.

**Why the prompt matters:** Antigravity has tools. A brief mentioning SVG/fonts without an explicit prohibition made it call `read_file` and stop at approval. Start the prompt with: *"IMPORTANT: You are being consulted as a text-only vector animator. Answer directly in your reply. Do NOT call any tools, do NOT read, write or edit files, do NOT run commands, and do NOT ask for approval. Everything must be returned as SVG text in your reply."* The script prepends this by default; `VectorStudio.prompt` includes it and ends with a reminder.

**SVG contract:** only one `<svg>…</svg>`; no markdown; `<script>` and `on*=` attributes forbidden; no `<foreignObject>`, `<iframe>`, `<image>`, `<img>`; no external URLs (only XML namespaces); **CSS `@keyframes` / `animation` required** (the CSS-seek renderer seeks Web Animations; SMIL-only is not supported by the renderer); at least `<text>` or `<title>`; `viewBox="0 0 1200 675"`, explicit background, system fonts, title/caption inside 70 px margins, < ~1.5 MB. Typical Antigravity output: 49–63 KB, 19–29 keyframes, 30–87 animations, 0 scripts. Generation took 1–3 min.

Rendering: wrap the SVG in HTML with `svg{display:block;width:1920px;height:1080px}` and run `--mode css`. The renderer requires `document.getAnimations().length > 0`. Artifact: `vectorPath` = `.svg`, `path` = `.mp4`. If MP4 rendering fails, the SVG has already been saved; the tool reports the failure rather than claiming success.

Artifacts: `docs/antigravity/antigravity-lantern-drift.svg` (63 KB, 87 animations, Antigravity probe), `night-bloom-vector.svg` + `-5s.mp4` (direct arm test), `dist/Night Bloom - Max Vector.{svg,mp4}` (Max run).

## Arm 3 — Bloodshot AFTERLIGHT

Kimi's verified recipe: AFTERLIGHT is a 4 s, 1920×1080, 60 fps, 240-frame title film with procedural stereo sound; 203 lines of BLOOD; 48 spp, 6 bounces, 3 denoise passes; Kimi measured 621 s render (0.3 fps) at full quality. Source: `vendor/bloodshot/src/examples/flagship/afterlight.blood`; docs: `vendor/bloodshot/docs/films.md`, `skills/bloodshot/references/afterlight.md`. His 32 s audio-reactive multi-scene sample `new_year.blood` lives in the 29 Dec task checkout, not in vendor.

**Cache:** Bloodshot refuses `BLOOD_CACHE_DIR` inside the checkout; set `XDG_CACHE_HOME` and `BLOOD_CACHE_DIR` to a folder outside (e.g. `local-qwen-max/.build/bloodshot-cache`). Run from the checkout root.

**Template substitution** (`BloodshotStudio.makeFilmSource`, `bloodshot-afterlight.py`):

- visible strings: `"AN ORIGINAL BLOODSHOT STUDY"` → overline; `"A STUDY IN LIGHT & MOTION"` → caption; `"AFTERLIGHT"` → title; `"Afterlight"` (scene title) → title; `"Afterlight:"` error prefix → title;
- `TypeBox.measure(64.0` → `TypeBox.measure(<titleSize>` where `titleSize = 64 * min(1, 17/titleLength)` (shrinks long titles);
- `namespace bloodshot.afterlight` → `bloodshot.<slug>`, `afterlight_scene` → `<slug>_scene`, remaining lowercase `afterlight` → `<slug>`;
- fast: `spp: 48u32, bounces: 6u32` → `16u32, 4u32`, `denoise_passes: 3u32` → `2u32`;
- film file `src/examples/flagship/<slug>.blood`; render `./scripts/bloodshot render <slug> target/<slug>.mp4 --fps <fps>`; copy MP4 to out; delete film and `target/<slug>*`.

Titles are sanitized to ASCII uppercase letters/digits/space/`& ' - . , ! ? +` (max 22; caption 34; overline 30) and escaped by exclusion of quotes/backslashes. `quality=fast` measured 181 s for a 30 fps/16 spp/4 bounces/2 denoise render (4.000 s, 1920×1080, stereo AAC, 4.8 MB). Full 60 fps/48 spp was NOT re-run end-to-end by us; it is Kimi's verified profile. `bloodshot-afterlight.py` defaults to full; pass `--fast` for the quick profile. Env overrides in Max: `MAX_BLOODSHOT_FPS`, `MAX_BLOODSHOT_QUALITY`, `MAX_BLOODSHOT_CACHE`, `BLOODSHOT_ROOT`.

Audio was measured by Kimi (noted as not reviewed by ear). Our frames were inspected visually at 0.5/1.2/1.9/2.7/3.6 s and look right.

## Tests and smoke

- `Tests/MaxCoreTests/AnimationStudioTests.swift`: 7 (5 unit + live 5 s renderer check + live Claude-to-MP4 check).
- `Tests/MaxCoreTests/StudioArmsTests.swift`: 9 (5 vector incl. live Antigravity; 4 Bloodshot incl. live fast render).
- Suite total: 97 tests, 5 opt-in live skipped by default, 0 failures (92 run by default).
- Smoke flags (Max): `MAX_SMOKE=1`; `MAX_SMOKE_ANIMATION=1` (HTML arm; the prompt names `create_animation`); `MAX_SMOKE_VECTOR_ARM=1` (5 s Night Bloom via Antigravity); `MAX_SMOKE_BLOODSHOT_ARM=1` (fast Orca's Tide). Use temp `LOCAL_QWEN_MAX_DATA`, `LOCAL_QWEN_MAX_NOTES`, `MAX_ANIM_OUT_DIR` and `MAX_BLOODSHOT_QUALITY=fast`, `MAX_BLOODSHOT_FPS=30` for speed.
- Verified results: HTML Max run 9/9 (Thread Through the Grid, 10.000 s, 1080p30, 19 MB); vector Max run all 3 vector checks (Night Bloom, 58 KB SVG + 3.9 MB 5.000 s 1080p30 MP4, contributors=Antigravity); Bloodshot Max run 8/8 (ORCA'S TIDE, 4.000 s, 1080p30, audio_tracks=1, 4.8 MB). Direct live arm tests: vector 188.1 s, Bloodshot fast 181.4 s. Earlier full combined run 26/26 (pre-animation-arms).

## Known limits / next improvements

- Antigravity vector arm needs the desktop app signed in and its local history grows with "Max vector …" conversations; SVG generation can take minutes; CSS-seek render is slow (~0.6–0.8 s/frame).
- Bloodshot arm is the AFTERLIGHT title engine parameterised by Max. Arbitrary Bloodshot scenes need Kimi's full skill; Kimi is exploring shape-morph transitions between the four New Year 2027 looks, which could become a morph arm.
- Full-quality 60 fps Bloodshot through Max is unverified by us; smoke uses fast.
- Antigravity Blender/CAD plugin tool actions require approval in the Antigravity window, so they remain interactive-only, not headless.
- Renderer gracefully degrades: if the helper is missing, vector arm returns SVG-only; HTML arm errors.
