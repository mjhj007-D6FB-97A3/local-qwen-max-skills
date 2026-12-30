# Local Qwen Max — Studio Skills

Four portable agent skills extracted from the **Local Qwen Max** studio (a local-first macOS assistant):

| Skill | What it does | Needs |
|---|---|---|
| **`animation-studio`** | Max's five animation arms documented end to end: deterministic HTML/Canvas to 1080p30 MP4 via Claude (with readcheck-style QA), animated SVG + MP4 via Antigravity's Pro tier, 4 s Bloodshot/AFTERLIGHT 3D title films with stereo sound, **Bob 3D** photoreal stills/orbits + GLB, and **pixelcore** pixel-art films (MP4 + GIF) — prompts, gotchas, scripts and `references/studio-v2.md` | macOS arm64 WebKit/A\+VFoundation; Antigravity app or Claude Code for authoring; Bob/pixelcore runtimes bundled in the Max app (see notes) |
| **`bob-3d`** | Photoreal 3D stills, short 3D motion clips, GLB and printable parts with Bob 1.4 — a single 1.28 MB MIT binary, agent-native 3D language + path tracer | macOS arm64 (binary bundled); ffmpeg for MP4 |
| **`explainer-video`** | Deterministic 1080p and 9:16 motion-graphics films from 133 pure-code Three.js / WebGL / Canvas templates or custom ExplainerStage scenes, with procedural audio and **readcheck** (automated text clip/overlap + blank-frame QA) | Node 18+, Google Chrome, ffmpeg, Python with Pillow/numpy/scipy; run `npm install` in `skills/explainer-video/repo` |
| **`pixelcore`** | Lit, layered pixel-art films, loops, games, UI and stills on a bundled zero-dependency WebGL2 engine (xikhar/pixelcore v0.4.0): 24 KB `SKILL.md`, 18 references, engine assets and Node scripts for preview, capture and recording (960×540 MP4 + looping GIF) | Node 22+, Google Chrome and ffmpeg on PATH (not bundled here); no npm dependencies |

Tested on an Apple M5 Pro: Bob rendered a 1280×800 128-spp photoreal still in 3.8 s and a 3 s orbit in 16.9 s (and 59.6 s end-to-end for a Claude-authored still in Max's arm); pixelcore captured a 6 s 960×540 25 fps film + GIF in 19.9 s (and a 4 s dusk-palette film in 16.7 s through Max's arm); explainer-video rendered a custom 10 s 1080p30 film in 11.5 s with readcheck passing on both aspects; the animation-studio scripts were run live (HTML 2 s render 2.3 s, SVG 2 s render 25.3 s, Antigravity SVG 78.2 s, Bloodshot fast 4 s film 139.1 s).

## Install

Copy a skill folder into your agent's skills directory, for example:

```sh
mkdir -p ~/.dsh/skills ~/.claude/skills ~/.agents/skills
cp -R skills/animation-studio skills/bob-3d skills/explainer-video skills/pixelcore ~/.dsh/skills/
cp -R skills/animation-studio skills/bob-3d skills/explainer-video skills/pixelcore ~/.claude/skills/   # or ~/.agents/skills
```

For explainer-video, install its two runtime dependencies once:

```sh
cd skills/explainer-video/repo && npm install
```

Each skill's `SKILL.md` is the entry point; `references/` holds the detailed notes. For pixelcore inside a restricted sandbox, wrap Chrome with `--no-sandbox` and expose it as `CHROME`; pick a free `PX_PORT` (the scripts default to localhost:8080, which may already be in use) and set `PX_FFMPEG` if ffmpeg is not on PATH. The `animation-studio` skill's `max-animation-render` binary, the vendored Bloodshot checkout, and the Bob/pixelcore runtimes used by Max's arms (Bob 1.4, Node 22, ffmpeg, a Chrome wrapper, Canal Night template) are part of the Local Qwen Max app and are not included here — build or supply them separately for those arms.

## Studio Magazine

`magazine/magazine.json` is the shelf manifest used by the Local Qwen Max **Magazine** sheet — one entry per arm, skill and plugin with status, summary, location, details and sample path.

## Licence and provenance

**Our original work** in this repository — `skills/animation-studio/` (including `references/studio-v2.md`, Bob and pixelcore arm documentation), the top-level `SKILL.md`/scripts we wrote for `bob-3d` and `explainer-video`, their bundled example scenes, `magazine/magazine.json` and this README — is released under the **MIT + No Capture License (MITNC-1.1)**, a source-available licence (not OSI open source) that grants MIT-style rights to everyone except Excluded Parties (entities that train on public knowledge and then restrict or gate public research). See [LICENSE](LICENSE). It is the current successor to MITNC-1.0, which explicitly excluded Anthropic; the full text is at [the-shop/mitnc](https://github.com/the-shop/mitnc).

**Third-party components keep their own licences and are not relicensed here:**

- `skills/bob-3d/bin/bob-macos-arm64`, `references/upstream-*` — **Bob v1.4** © Bndrwe, MIT (`skills/bob-3d/LICENSE`), checksum-verified release asset.
- `skills/explainer-video/repo/` — **explainer-video v4.0.0** © doorlessai, MIT (`skills/explainer-video/repo/LICENSE`), with its `docs/` gallery and `node_modules` excluded.
- `skills/pixelcore/` — **xikhar/pixelcore v0.4.0** © Shikhar, MIT (`skills/pixelcore/LICENSE`): `SKILL.md`, `references/`, `assets/` (engine, starter, examples, gallery) and `scripts/` are upstream work, unmodified apart from executable bits on the scripts; `node_modules` and `.trials` are not included.
- `skills/animation-studio/` scripts call external tools not included here: Antigravity (Google), Claude Code (Anthropic, optional for the HTML arm's authoring), and Bloodshot/AFTERLIGHT (Kimi's verified checkout). Their terms apply when you use them.
- NeuTTS (voice runtime) is not part of this repository.

If any of our own code is used as an AI tool's input for your own purposes, MITNC-1.1 permits that for non-Excluded users; the licence reserves Anthropic's rights and excludes parties meeting its Section 2 criteria.

## Notes

- No API keys, tokens or personal credentials are in this repository; `node_modules` is not committed.
- The skills are packaged from a private studio; the full app (Local Qwen Max) is not included here. **Studio v2 (30 Dec 2026):** Bob 3D and pixelcore are now real arms in Max (`create_3d_render`, `create_pixel_animation`) with Claude-authored scenes and verified local-template fallbacks; the HTML/Canvas arm gained readcheck-style QA (DOM/SVG text fit + blank/frozen frame checks). The manifest carries 15 entries (5 arms, 6 skills, 4 plugins).
