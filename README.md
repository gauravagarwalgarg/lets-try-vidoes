# lets-try-vidoes Portable 3D, Explainer & Stickman AI Video Harness

A first-principles, cross-platform AI harness for **Google Antigravity**, **Claude Code**, and **Claude Desktop** (on **macOS**, **Linux**, and **WSL2 Ubuntu**) that turns a simple idea, `script.md`, or `raw/` footage into a **rendered 3D / explainer / stickman MP4**, passes **multi-beat visual QA**, and outputs a **complete, copy-paste-ready YouTube upload package** (3 title variants, `<5000` char SEO description, `0:00` chapters, tags, and A/B thumbnail concepts).

Built on five integrated skill layers plus a pure-Python MCP server:
- **YouTube Growth & Scripting (`.claude/skills/youtube`)** 14 sub-skills for channel audits, retention scripting, hooks, Shorts, thumbnails, SEO, and upload metadata packages.
- **3D Motion Studio (`.claude/skills/motion-3d-studio`)** code-driven 2D/3D video production across `HyperFrames`, `FFmpeg`, `Blender MCP`, `Three.js`, `Rapier`, `Theatre.js`, `Postprocessing`, `Tone.js`, `Remotion`, and `Manim`.
- **Explainer Studio (`.claude/skills/explainer-studio`)** one-stage continuity for 2.5D isometric builds, progressive diagrams, whiteboard draw-on, factual repo launch videos, wrapped batch recaps, and dual-aspect overlap QA.
- **Stickman Studio (`.claude/skills/stickman-studio`)** character-driven stickman & paper-grid explainers with word-onset visual pacing and `-14 LUFS` broadcast audio guidelines.
- **Free Local Video Editor (`.agents/skills/free-ai-video-editor`)** local `raw/` footage inspection, FFmpeg silence trimming, B-roll overlay, multimodal PNG QA, and `v1 -> director notes -> v2` iterative re-editing.

---

## End-to-End Pipeline

```mermaid
flowchart LR
    A["1. Simple Idea\nor Repo / Data"] --> B["2. YouTube Script &\nMinimal Toolset"]
    B --> C["3. Deterministic\nscene-spec.json"]
    C --> D["4. 10s Test Render\n(or 1 Blender Still)"]
    D --> E["5. Visual Self-QA\n(ffprobe + 6-Beat Sheet)"]
    E -->|Fix Once| D
    E -->|Approved| F["6. Full MP4 +\nYouTube Upload Package"]
```

Read the full Mermaid documentation in [`docs/`](./docs/README.md):
- [Architecture](./docs/ARCHITECTURE.md)
- [6-Stage Pipeline & State Machine](./docs/PIPELINE.md)
- [20-Repo Minimal Toolset Matrix](./docs/TOOLSET_MATRIX.md)
- [Mac & WSL2 Ubuntu Setup (Pure Bash)](./docs/CROSS_PLATFORM_SETUP.md)
- [Starter Video Experiments](./docs/SIMPLE_EXPERIMENTS.md)
- [Sample Antigravity & Claude Prompts](./docs/SAMPLE_PROMPTS.md)
- [10-Minute Comedy Sketch Script (`The ₹47 Splitwise Court-Martial`)](./docs/SAMPLE_COMEDY_SCRIPT_10MIN.md)

---

## Quick Start (macOS & WSL2 Ubuntu)

### Option A: Google Antigravity (App / IDE / CLI)

1. Open this repository folder in **Antigravity** (automatically discovers [`GEMINI.md`](./GEMINI.md), [`AGENTS.md`](./AGENTS.md), [`.agents/skills.json`](./.agents/skills.json), [`.agents/skills/`](./.agents/skills/free-ai-video-editor/SKILL.md), and [`.agents/plugins/motion-video-studio/`](./.agents/plugins/motion-video-studio/plugin.json)).
2. Register the MCP server globally in `~/.gemini/config/mcp_config.json` (on macOS, Linux, or WSL2 Ubuntu):
   ```bash
   bash scripts/bootstrap.sh --write-antigravity
   python3 harness/validate_claude_setup.py
   ```
3. Drop optional raw clips in `raw/` (or attach `script.md`) and prompt Antigravity to run `harness_doctor`, `render_10s_test`, and `inspect_render_qa` (opening `qa_frames/contact_sheet.png` to inspect pixels before final `v2`).

### Option B: Claude Code CLI

1. **Install prerequisites** (`python3`, `ffmpeg`, `node >= 22.19`):
   - **macOS**: `brew install ffmpeg node python uv`
   - **WSL2 Ubuntu / Linux**: `sudo apt update && sudo apt install -y ffmpeg python3 git curl` (plus Node 22+ via `nvm`)
2. **Bootstrap skills & config**:
   ```bash
   bash scripts/bootstrap.sh --link-global
   ```
3. **Verify setup & launch**:
   ```bash
   python3 harness/validate_claude_setup.py
   claude --model opus
   ```

### Option C: Claude Desktop Harness (Mac & WSL2 Ubuntu)

1. **Run one bash command** on macOS, Linux, or directly inside WSL2 Ubuntu:
   ```bash
   bash scripts/bootstrap.sh --write-desktop
   ```
   - On **macOS**, it resolves your `python3` path and updates `~/Library/Application Support/Claude/claude_desktop_config.json`.
   - On **WSL2 Ubuntu**, it automatically locates your host `%APPDATA%/Claude/claude_desktop_config.json` and wires Claude Desktop to launch `harness/mcp_motion_harness.py` via `wsl.exe`.
2. **Load Skills in Claude Desktop**:
   Upload the 5 generated `.zip` bundles from `dist/desktop-skills/` (`motion-youtube-harness.zip`, `motion-3d-studio.zip`, `explainer-studio.zip`, `stickman-studio.zip`, `youtube.zip`) in **Claude Desktop → Settings → Capabilities → Skills**.
3. **Restart Claude Desktop** and paste any prompt from [`docs/SIMPLE_EXPERIMENTS.md`](./docs/SIMPLE_EXPERIMENTS.md), or attach a `script.md` (see [`script.example.md`](./script.example.md)) and ask:
   > Compile my attached `script.md` using `compile_script_to_scene`, run `render_10s_test`, check QA frames, and generate `YOUTUBE_UPLOAD_PACKAGE.md`.

---

## Starter Experiments

| Experiment | Style / Stack | Format | What It Builds |
|-----------|---------------|--------|----------------|
| [`01-threejs-3d-cube-short`](./experiments/01-threejs-3d-cube-short) | `three.js` + `FFmpeg` | `9:16` (`10s`) | Kinetic glass/wireframe 3D cube Short with mobile safe-zone HUD |
| [`02-rapier-physics-explainer`](./experiments/02-rapier-physics-explainer) | `three.js` + `Rapier` + `FFmpeg` | `9:16` (`10s`) | Real gravity rigid-body blocks explainer (*Hook / Retention / SEO*) |
| [`03-blender-glass-planet`](./experiments/03-blender-glass-planet) | `Blender MCP` + `FFmpeg` | `16:9` (`5s`) | Frosted glass sphere + glowing torus orbit with still-frame gate |
| [`04-reference-style-clone`](./experiments/04-reference-style-clone) | `HyperFrames` + `FFmpeg` | Custom | Distills `STYLE.md` from any reference clip with zero copied assets |
| [`05-isometric-stack-explainer`](./experiments/05-isometric-stack-explainer) | `CSS 3D Iso` + `SVG` | `16:9` / `9:16` (`10s`) | One-stage 2.5D bottom-up Z-stack & exploded architecture explainer |
| [`06-stickman-whiteboard-short`](./experiments/06-stickman-whiteboard-short) | `Canvas` + `Paper Grid` | `9:16` (`10s`) | Slender expressive stickman with stroke draw-on and safe-zone captions |

---

## License

See [`LICENSE`](./LICENSE) for this repository's license. Third-party rendering tools and libraries carry their own upstream licenses (summarized in [`docs/TOOLSET_MATRIX.md`](./docs/TOOLSET_MATRIX.md)).
