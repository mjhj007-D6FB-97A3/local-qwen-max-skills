# Local Qwen Max — Studio Skills

Three portable agent skills extracted from the **Local Qwen Max** studio (a local-first macOS assistant):

| Skill | What it does | Needs |
|---|---|---|
| **`animation-studio`** | Render deterministic HTML/Canvas animations to 1080p30 MP4, animated SVG + MP4 via Antigravity's Pro tier, and 4 s Bloodshot/AFTERLIGHT 3D title films with stereo sound | macOS arm64 WebKit/AVFoundation helper (`max-animation-render`, not bundled here), Chrome, ffmpeg, Python; Bloodshot checkout for the 3D arm |
| **`bob-3d`** | Photoreal 3D stills, short 3D motion clips, GLB and printable parts with Bob 1.4 — a single 1.28 MB MIT binary, agent-native 3D language + path tracer | macOS arm64 (binary bundled); ffmpeg for MP4 |
| **`explainer-video`** | Deterministic 1080p and 9:16 motion-graphics films from 133 pure-code Three.js / WebGL / Canvas templates or custom ExplainerStage scenes, with procedural audio and **readcheck** (automated text clip/overlap + blank-frame QA) | Node 18+, Google Chrome, ffmpeg, Python with Pillow/numpy/scipy; run `npm install` in `skills/explainer-video/repo` |

Tested on an Apple M5 Pro: Bob rendered a 1280×800 128-spp photoreal still in 3.8 s and a 3 s orbit in 16.9 s; explainer-video rendered a custom 10 s 1080p30 film in 11.5 s with readcheck passing on both aspects; the animation-studio scripts were run live (HTML 2 s render 2.3 s, SVG 2 s render 25.3 s, Antigravity SVG 78.2 s, Bloodshot fast 4 s film 139.1 s).

## Install

Copy a skill folder into your agent's skills directory, for example:

```sh
mkdir -p ~/.dsh/skills ~/.claude/skills ~/.agents/skills
cp -R skills/animation-studio skills/bob-3d skills/explainer-video ~/.dsh/skills/
cp -R skills/animation-studio skills/bob-3d skills/explainer-video ~/.claude/skills/   # or ~/.agents/skills
```

For explainer-video, install its two runtime dependencies once:

```sh
cd skills/explainer-video/repo && npm install
```

Each skill's `SKILL.md` is the entry point; `references/` holds the detailed notes. The `animation-studio` skill's `max-animation-render` binary and the vendored Bloodshot checkout are part of the Local Qwen Max app and are not included here — build or supply them separately for those arms.

## Studio Magazine

`magazine/magazine.json` is the shelf manifest used by the Local Qwen Max **Magazine** sheet — one entry per arm, skill and plugin with status, summary, location, details and sample path.

## Licence and provenance

**Our original work** in this repository — `skills/animation-studio/`, the top-level `SKILL.md`/scripts we wrote for `bob-3d` and `explainer-video`, their bundled example scenes, `magazine/magazine.json` and this README — is released under the **MIT + No Capture License (MITNC-1.1)**, a source-available licence (not OSI open source) that grants MIT-style rights to everyone except Excluded Parties (entities that train on public knowledge and then restrict or gate public research). See [LICENSE](LICENSE). It is the current successor to MITNC-1.0, which explicitly excluded Anthropic; the full text is at [the-shop/mitnc](https://github.com/the-shop/mitnc).

**Third-party components keep their own licences and are not relicensed here:**

- `skills/bob-3d/bin/bob-macos-arm64`, `references/upstream-*` — **Bob v1.4** © Bndrwe, MIT (`skills/bob-3d/LICENSE`), checksum-verified release asset.
- `skills/explainer-video/repo/` — **explainer-video v4.0.0** © doorlessai, MIT (`skills/explainer-video/repo/LICENSE`), with its `docs/` gallery and `node_modules` excluded.
- `skills/animation-studio/` scripts call external tools not included here: Antigravity (Google), Claude Code (Anthropic, optional for the HTML arm's authoring), and Bloodshot/AFTERLIGHT (Kimi's verified checkout). Their terms apply when you use them.
- NeuTTS (voice runtime) is not part of this repository.

If any of our own code is used as an AI tool's input for your own purposes, MITNC-1.1 permits that for non-Excluded users; the licence reserves Anthropic's rights and excludes parties meeting its Section 2 criteria.

## Notes

- No API keys, tokens or personal credentials are in this repository; `node_modules` is not committed.
- The skills are packaged from a private studio; the full app (Local Qwen Max) is not included here.
