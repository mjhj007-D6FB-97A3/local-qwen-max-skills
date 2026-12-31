# Studio v2 — Bob 3D, pixelcore and renderer QA

Added 30 Dec 2026. The studio grew from three arms to five; this note records how the two
new arms work, what is bundled, the gotchas, and what the QA checks do and do not cover.

## Bob 3D (`create_3d_render`, `Sources/MaxCore/BobStudio.swift`)

- **Bundled:** `vendor/bob/bob-macos-arm64` (Bob 1.4, MIT, 1.2 MB, checksum-verified release),
  `vendor/bob/examples/*.pipe`, `vendor/bin/ffmpeg` (47 MB). `skills/bob-3d/` holds the same
  binary with its own scripts and references.
- **Tool inputs:** `subject`, `title`, optional `mode` (`orbit` default, `still`), `lighting`, `style`.
- **Still:** 1280×800 PNG (`photo(size=(1280, 800), spp=96)`) + `out.glb`; about 4 s to render.
- **Orbit:** `bob eval --render out.y4m --scene --out out.glb scene.pipe` (72 frames, 800×500,
  32 spp, 24 fps, `aperture=0`), then ffmpeg → H.264 yuv420p CRF 20 + faststart; 3.000 s MP4 + GLB.
- **Authoring:** Claude (low effort, `MAX_BOB_CLAUDE_EFFORT`, timeout `MAX_BOB_CLAUDE_TIMEOUT`
  default 300 s) writes a Bob-Pipe scene from the prompt (Bob `spec` sections + the mug example
  are embedded). The arm validates the script (required camera/photo, forbidden external
  references), runs `bob eval --json` (milliseconds) and allows **one repair round** with
  Bob's exact error.
- **Local fallback (always available):** if Claude is unavailable, signed out, or its scene
  does not compile after two attempts, a verified hand-designed template renders instead:
  `mug`, `vase` or `sculpture` (chosen by keywords in the brief; palette hex matched from
  colour words; table material oak/walnut/marble; metal brass/steel/copper). The artifact's
  `method` and `contributor` say `Bob 1.4 local template` and the tool result tells Max to
  say honestly that the piece is a template, not bespoke. `MAX_BOB_TEMPLATE=1` forces it.
- **Output files:** `<slug>-3d-still.png` or `<slug>-3d-orbit-3s.mp4`, GLB `<slug>-3d.glb`
  (opened by the **GLB** button on the card); override the folder with `MAX_ANIM_OUT_DIR`.
- **Verified:** Claude-authored still 59.6 s end to end (1.1 MB PNG, 133 KB GLB, frames
  inspected: photoreal teal mug on oak); local-template still + orbit 24.8 s combined;
  smoke through Max PASS — `create_3d_render` called in the tool loop, 3.000 s, 800×500,
  24 fps, GLB magic `glTF`.
- **Gotchas:** scene must not contain `frames=` for a still (validator rejects); orbit must
  contain `frames=72` and `fps=24`; `max()`/`min()` are available in Bob-Pipe; no `load()`,
  external textures/HDRIs or paths; run Bob with the work directory as `TMPDIR`.

## pixelcore (`create_pixel_animation`, `Sources/MaxCore/PixelStudio.swift`)

- **Bundled:** `skills/pixelcore/` (xikhar/pixelcore v0.4.0, MIT, 20 MB: SKILL.md, 18 references,
  engine assets, scripts; also `vendor/pixelcore/runtime/` for the arm), `vendor/node/bin/node`
  (Node 22.24), `vendor/bin/chrome-nosandbox` (execs Google Chrome with `--no-sandbox
  --disable-breakpad --disable-crash-reporter`), `vendor/bin/ffmpeg`, and the verified
  `vendor/pixelcore/templates/canal-night/` (index.html + main.js + engine).
- **Tool inputs:** `subject`, `title`, optional `seconds` (clamped 4–8, default 6), `palette`, `style`.
- **Output:** `<slug>-pixel-<N>s.mp4` (960×540 = 480×270 ×2 nearest, 25 fps, H.264 yuv420p,
  `--upscale 2`) + `<slug>-pixel-<N>s.gif` (`--gif-upscale 2`, looping, shown on the **GIF** button).
  Capture command: `node scripts/record.mjs index.html --out out/clip.mp4 --seconds N --fps 25
  --upscale 2 --gif --gif-upscale 2 --motion --quiet`.
- **Authoring:** Claude writes `main.js` for the pixelcore engine; the arm gates the script
  (must import `./engine/pixelcore.js`, call `createApp(...)` and define `time(t)`; no network,
  storage, eval or DOM exfiltration), then validates with `node-run.mjs main.js` (load + bake)
  and `preview.mjs main.js --t mid` (draw a frame). One repair round with the harness output.
- **Local fallback (always available):** the verified *Canal Night* film with the sky, moon,
  stone, water, reed and boat-paint ramps swapped for one of **night / dusk / dawn / ice**
  palettes picked from the brief's words (`dusk/sunset/golden…`, `dawn/pink/rose…`,
  `ice/winter/snow…`). `method`/`contributor` say `local Canal Night template`; Max is told
  to say it is a template, not bespoke. `MAX_PIXEL_TEMPLATE=1` forces it.
- **Environment the arm sets:** `PATH` starts with the bundled node + ffmpeg dirs,
  `CHROME` and `CHROME_PATH` point at the wrapper, `PX_FFMPEG` at the bundled ffmpeg,
  `PX_PORT` at a kernel-assigned free loopback port (the harness default 8080 may be taken
  by another app — the first standalone test silently loaded the wrong site because of it),
  `TMPDIR` at the work dir.
- **Verified:** vendored runtime standalone 6 s film in 19.9 s (MP4 1.4 MB + GIF 2.3 MB);
  smoke through Max PASS — `create_pixel_animation` called in the tool loop, 4.000 s,
  960×540, 25 fps, MP4 836 KB + GIF 1.5 MB (dusk palette, frame inspected); direct live
  template test 16.7 s.
- **Gotchas:** scripts must keep their executable bit for the Magazine review; GNU-style
  `sed` `.*?` is not available on macOS; Chrome fails inside the workspace sandbox without
  the `--no-sandbox` wrapper; `--upscale 2` avoids the auto ×4 to 1920×1080; 25 fps keeps GIF
  delays even; no `ffprobe` — probe with AVFoundation or `ffmpeg -i`.

## Renderer QA (HTML/Canvas arm, readcheck-style)

`Sources/MaxAnimRenderer/main.swift` now runs QA on every render and reports it in its JSON
(`qa: { passed, issues, text_elements, text_checked, times_sampled, frames_sampled,
blank_frames, frozen }`):

1. **Text fit (DOM/SVG text only):** at t = 0, 25 %, 50 %, 75 %, 100 % of the film it measures
   visible leaf text elements with `getBoundingClientRect()`; flags any rect outside the
   1920×1080 viewport (±2 px) and any pair overlapping by > 25 % of the smaller rect (on both
   axes > 6 px). Findings are de-duplicated per text/pair with the times they occur.
2. **Frames:** it samples up to ~11 frames (every `frameCount/10` + the last), computes a
   32×18 luminance signature, and flags near-blank/flat frames (luminance sd < 3) and a frozen
   film (all sampled frames effectively identical, mean difference < 0.75/255).

`AnimationStudio` turns the report into `artifact.qaNote` (shown on the card and in Max's tool
result). If QA reports warnings, the studio gives Claude **one repair round** with the exact
findings and renders the fix; if the repair fails or Claude is unavailable, the first render is
delivered with the warning on the card. **Limits:** canvas-drawn glyphs are pixels and are
not measured as text (only HTML/SVG text is); overlap is an area heuristic, not a typographic
proof; QA is a safety net, not an aesthetic judgement. Verified by the opt-in live test
`testLiveRendererQAFlagsTextAndBlankFrames` (clean → passed; clipped/overlapping DOM text →
warnings with times; black static page → near-blank + no visible motion).

## Claude authentication — what happened on 30 Dec

At ~21:48 UTC the stored Claude Code OAuth access token expired. The 22:16 Claude-authored
Bob still refreshed it **inside a temp config copy**, and the rotated refresh token was lost
when the temp dir was deleted; the next call failed with `OAuth session expired and could not
be refreshed`. Root cause: `SpecialistService.callClaude` copied `.credentials.json` into a
private config dir but never wrote the refreshed file back. Fixed: after a call, if the source
file still has the same modification date as when it was copied, the refreshed credentials are
written back atomically with mode 0600 (`syncRefreshedCredentials`, unit-tested; a corrupt copy
or a fresh manual login is never overwritten). The fix cannot revive the already-rotated
token — Claude must be signed in again once. Until then, both new arms automatically use their
local templates and say so on the card; the HTML/Canvas arm (Claude-only) will report the
auth error. To re-authenticate, run Claude Code's `/login` with
`CLAUDE_CONFIG_DIR=$HOME/Documents/deepseek-harness/default-workspace/.claude-config` using the
bundled CLI at `~/Library/Application Support/Claude/claude-code/<version>/<hash>/claude.app/Contents/MacOS/claude`.

### Morning follow-up (31 Dec 2026)

Claude was signed back in at 09:13 UTC. On macOS the interactive CLI writes fresh tokens to the
Keychain item `Claude Code-credentials-<first 8 hex of sha256(CLAUDE_CONFIG_DIR)>` (for the
workspace `.claude-config` that is `Claude Code-credentials-0ba8d9f4`), not to the credential file.
`SpecialistService.ensureClaudeCredentialsFile()` now recovers that login into
`.claude-config/.credentials.json` (mode 0600) only when the file is missing or expired; a valid
file is never overwritten and `MAX_CLAUDE_CREDENTIALS` is left alone (unit-tested). With Claude
signed in, the bespoke paths were verified live: Bob still 42.3 s and orbit 74.2 s; a 438-line
Claude pixelcore scene through Max (4 s MP4 + GIF); HTML/Canvas arm 169.7 s with `QA passed`;
combined smoke 10/10 PASS with `scene by Claude Opus; contributors=Claude`. The QA repair round
was not triggered because the live film passed QA first time; warning detection is covered by
the live fixtures. Suite: 131 tests (121 run + 10 opt-in skipped).
