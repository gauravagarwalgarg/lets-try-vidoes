# lets-try-vidoes — Portable 3D Motion Studio & YouTube AI Harness

A first-principles, cross-platform AI harness for **Claude Code** and **Claude Desktop** that turns a simple idea into a **rendered 3D/motion MP4**, passes **visual frame QA**, and outputs a **complete, copy-paste-ready YouTube upload package** (3 title variants, `<5000` char SEO description, `0:00` chapters, tags, and A/B thumbnail concepts).

Built on two integrated skill layers plus a pure-Python MCP server:
- **YouTube Growth & Scripting Layer (`.claude/skills/youtube`)** — 14 sub-skills for channel audits, retention scripting, hooks, Shorts, thumbnails, SEO, and upload metadata packages.
- **3D Motion Studio Layer (`.claude/skills/motion-3d-studio`)** — code-driven 2D/3D video production across `HyperFrames`, `FFmpeg`, `Blender MCP`, `Three.js`, `Rapier`, `Theatre.js`, `Postprocessing`, `Tone.js`, `Remotion`, and `Manim`.

---

## End-to-End Pipeline

```mermaid
flowchart LR
    A["1. Simple Idea\nor Reference Clip"] --> B["2. YouTube Script &\nMinimal Toolset"]
    B --> C["3. Deterministic\nscene-spec.json"]
    C --> D["4. 10s Test Render\n(or 1 Blender Still)"]
    D --> E["5. Visual Self-QA\n(ffprobe + 3 PNG frames)"]
    E -->|Fix Once| D
    E -->|Approved| F["6. Full MP4 +\nYouTube Upload Package"]
```

Read the full Mermaid documentation in [`docs/`](./docs/README.md):
- [Architecture](./docs/ARCHITECTURE.md)
- [6-Stage Pipeline & State Machine](./docs/PIPELINE.md)
- [20-Repo Minimal Toolset Matrix](./docs/TOOLSET_MATRIX.md)
- [Mac / Linux / Windows + WSL2 Ubuntu Setup](./docs/CROSS_PLATFORM_SETUP.md)
- [Starter 3D Video Experiments](./docs/SIMPLE_EXPERIMENTS.md)

---

## Quick Start (Any PC: Mac, Linux, or Windows via WSL2 Ubuntu)

### Option A: Claude Code CLI (Recommended for Local Development)

1. **Install prerequisites** (`python3`, `ffmpeg`, `node >= 22.19`):
   - **macOS**: `brew install ffmpeg node python uv`
   - **Ubuntu / WSL2 Ubuntu**: `sudo apt update && sudo apt install -y ffmpeg python3 git curl` (plus Node 22+ via `nvm`)
2. **Bootstrap skills & config**:
   ```bash
   bash scripts/bootstrap.sh --link-global
   ```
3. **Launch Claude Code inside this repo**:
   ```bash
   claude --model opus
   ```
   Try:
   - `Run /harness on experiment 01-threejs-3d-cube-short end to end`
   - `/youtube ideate` or `/studio toolset`

### Option B: Claude Desktop Harness (GUI + MCP Tools + Skills No PowerShell Required)

1. **On macOS, Linux, or directly inside WSL2 Ubuntu** (one bash command no PowerShell needed):
   ```bash
   bash scripts/bootstrap.sh --write-desktop
   ```
   - On **macOS**, it resolves your `python3` path and updates `~/Library/Application Support/Claude/claude_desktop_config.json`.
   - On **WSL2 Ubuntu**, it automatically locates your Windows `%APPDATA%\Claude\claude_desktop_config.json` and wires Windows Claude Desktop to launch `harness/mcp_motion_harness.py` via `wsl.exe` (with zero Node/Python required on Windows!).
   *(Optional PowerShell equivalent `.\scripts\bootstrap.ps1 -WriteDesktop` is also available if you prefer PowerShell.)*
2. **Load Skills in Claude Desktop**:
   Upload the generated `.zip` bundles from `dist/desktop-skills/` (`motion-youtube-harness.zip`, `motion-3d-studio.zip`, `youtube.zip`) in **Claude Desktop → Settings → Capabilities → Skills**.
3. **Restart Claude Desktop** and paste any prompt from [`docs/SIMPLE_EXPERIMENTS.md`](./docs/SIMPLE_EXPERIMENTS.md).

---

## Starter 3D Experiments

| Experiment | Stack | Format | What It Builds |
|-----------|-------|--------|----------------|
| [`01-threejs-3d-cube-short`](./experiments/01-threejs-3d-cube-short) | `three.js` + `FFmpeg` | `9:16` (`10s`) | Kinetic glass/wireframe 3D cube Short with mobile safe-zone HUD |
| [`02-rapier-physics-explainer`](./experiments/02-rapier-physics-explainer) | `three.js` + `Rapier` + `FFmpeg` | `9:16` (`10s`) | Real gravity rigid-body blocks explainer (*Hook / Retention / SEO*) |
| [`03-blender-glass-planet`](./experiments/03-blender-glass-planet) | `Blender MCP` + `FFmpeg` | `16:9` (`5s`) | Frosted glass sphere + glowing torus orbit with still-frame gate |
| [`04-reference-style-clone`](./experiments/04-reference-style-clone) | `HyperFrames` + `FFmpeg` | Custom | Distills `STYLE.md` from any reference clip with zero copied assets |

---

## Licenses

See [`LICENSE`](./LICENSE) for this repository's license. Third-party rendering tools and libraries carry their own upstream licenses (see [`docs/TOOLSET_MATRIX.md`](./docs/TOOLSET_MATRIX.md)).
