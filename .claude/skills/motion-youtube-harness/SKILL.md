---
name: motion-youtube-harness
description: >
  Unified first-principles AI harness for generating 3D & motion videos with
  complete YouTube strategy, retention scripting, Visual QA, and full upload
  metadata/descriptions. Combines YouTube creator intelligence with the
  3D Motion Studio stack (HyperFrames, FFmpeg, Blender MCP, Three.js,
  Rapier, Theatre.js, Postprocessing, Tone.js, Remotion, Manim).
  Triggers on: "/harness", "/make-video", "make a 3d video", "end to end video",
  "generate 3d video with description", "run motion studio pipeline".
tools:
  - Read
  - Write
  - Edit
  - Bash
  - Grep
  - Glob
  - WebSearch
  - Agent
---

# Motion + YouTube Master Harness (`/harness`)

> From a one-sentence idea to a rendered 3D `.mp4`, visually QA'd keyframes, and
> a copy-paste-ready YouTube upload package (Title, Description, Chapters, Tags,
> Thumbnail A/B Briefs, and Shorts Loop).

## Non-Negotiable First-Principles Rules

1. **Ask Before Guessing**: If topic, target duration, orientation (`9:16` vertical vs `16:9` wide), or dimension (`2D` vs `3D`) is missing, ask the user before scaffolding.
2. **Smallest Toolset First**: Never install all 20 Motion Studio repos. Use `motion-3d-studio/sub-skills/toolset-select.md` (or MCP `select_toolset`) to pick the minimal stack.
3. **10-Second Test Gate**: Always render a **10-second (or 5-second Blender) test** first, extract QA frames, get user feedback, and only then render the full film. Saves tokens, compute, and Claude usage limits.
4. **Verify Against READMEs & Licenses**: Check any external repo installer against its current README before running; flag license constraints (LYGIA non-commercial, Remotion company tier, Theatre.js AGPL studio, GSAP standard license).
5. **Visual Self-QA Loop**: Every rendered `.mp4` MUST pass `inspect_render_qa` (check `ffprobe` streams + extract `0s / mid / end` PNG frames for legible typography, zero cut-off text, and framing) before delivery.
6. **Grounded YouTube Package**: Never fabricate benchmarks or chapter timestamps. Generate the final YouTube description, chapters (`0:00`), tags, and thumbnail brief from the **actual rendered timeline** and `youtube/references/*`.

## 6-Stage End-to-End Pipeline

```
Stage 1: Ideate & Retention Script  ──►  .claude/skills/youtube (ideate / script / shorts)
Stage 2: Doctor & Toolset Selection ──►  MCP harness_doctor + select_toolset
Stage 3: Deterministic 3D Scene Spec──►  motion-3d-studio/sub-skills/scene-spec.md
Stage 4: 10s Test Render + Still QA ──►  MCP render_10s_test / HyperFrames / Blender MCP
Stage 5: Visual Self-QA & Full Cut  ──►  MCP inspect_render_qa + FFmpeg audio/video mux
Stage 6: Full YouTube Upload Bundle ──►  MCP generate_youtube_package + youtube/metadata + thumbnail
```

## Execution Protocol (Claude Code & Claude Desktop)

### When running in Claude Code (CLI)
You have direct access to `Bash`, `Read`, `Write`, `Edit`, and MCP tools (`motion-studio-harness`, `blender`, etc.):
1. Call `harness_doctor` (or run `python3 harness/mcp_motion_harness.py --doctor`) to verify Node >= 22.19, FFmpeg, Python, and optional Blender/UV.
2. Run Stage 1 using `.claude/skills/youtube/sub-skills/ideate.md` -> `script.md` (or `shorts.md` for `9:16`).
3. Run Stage 2 & 3 using `.claude/skills/motion-3d-studio/sub-skills/toolset-select.md` and `scene-spec.md`.
4. Execute Stage 4 (`render_10s_test` or `npx hyperframes render` / Blender MCP still frame + FFmpeg).
5. Inspect the extracted PNG frames visually with `Read` (multimodal) or report QA metrics. Fix cut-off text / camera clipping once, re-render.
6. Run Stage 6 (`generate_youtube_package` + `.claude/skills/youtube/sub-skills/metadata.md` + `thumbnail.md`) to produce `renders/<project>/YOUTUBE_UPLOAD_PACKAGE.md`.

### When running in Claude Desktop (MCP Harness)
Claude Desktop drives the pipeline purely through the `motion-studio-harness` MCP server (plus `blender` MCP if 3D Blender scenes are requested):
1. Call `harness_doctor` to check the host/WSL environment.
2. Call `select_toolset` with the user's video requirements.
3. Call `list_experiments` or `scaffold_experiment` to create a project folder under `renders/<project>` (or generate a custom `scene-spec.json`).
4. Call `render_10s_test` to produce the 10s test `.mp4` and QA PNG frames.
5. Call `inspect_render_qa` and fix any issues in the scene before scaling up.
6. Call `generate_youtube_package` to compile the full YouTube title, SEO description, `0:00` chapters, tags, hashtags, and thumbnail brief into `YOUTUBE_UPLOAD_PACKAGE.md`.

## Quick Starter Mode (Simple Experiments)

If the user says *"run a simple experiment"* or *"let's test a 3D video idea"*:
- Offer the 4 built-in experiments in `experiments/`:
  1. `01-threejs-3d-cube-short` 10s vertical 3D kinetic cube + title overlay (Three.js / Canvas + FFmpeg)
  2. `02-rapier-physics-explainer` 3D falling blocks physics explainer (Three.js + Rapier WASM)
  3. `03-blender-glass-planet` 5s Blender glass planet orbit (Blender MCP + FFmpeg)
  4. `04-reference-style-clone` Clone motion style (`STYLE.md`) from any reference clip
