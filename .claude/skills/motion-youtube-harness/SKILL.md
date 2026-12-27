---
name: motion-youtube-harness
description: >
  Unified first-principles AI harness for generating 3D, explainer, and stickman
  videos with complete YouTube strategy, retention scripting, Visual QA, and
  full upload metadata/descriptions. Combines YouTube growth skills, 3D Motion
  Studio (Three.js, Rapier, Blender MCP, HyperFrames, FFmpeg), Explainer Studio
  (isometric, diagrams, whiteboard, repo launch, wrapped batch), and Stickman Studio.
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

> From a one-sentence idea to a rendered 3D/explainer/stickman `.mp4`, visually
> QA'd multi-beat contact sheets, and a copy-paste-ready YouTube upload package
> (Titles, SEO Description, `0:00` Chapters, Tags, Thumbnail A/B Briefs, Shorts Loop).

## Skill Routing Matrix

| Request Type | Primary Skill Loaded |
|--------------|----------------------|
| Channel strategy, ideation, retention script, SEO, thumbnails, metadata | `../youtube/SKILL.md` (`/youtube`) |
| 3D scenes, physics sims, Blender renders, style cloning, FFmpeg QA | `../motion-3d-studio/SKILL.md` (`/studio`) |
| Isometric 2.5D, progressive diagrams, whiteboard scribe, repo launch, wrapped batch | `../explainer-studio/SKILL.md` (`/explainer`) |
| Stickman character explainers, paper hand-drawn, retro CRT, pixel theater | `../stickman-studio/SKILL.md` (`/stickman`) |

## Non-Negotiable First-Principles Rules

1. **Ask Before Guessing**: If topic, target duration, orientation (`9:16` vertical vs `16:9` wide), or visual style (`3D`, `Isometric/Diagram`, `Stickman/Whiteboard`) is missing, ask the user before scaffolding.
2. **Smallest Toolset First**: Never install unused dependencies. Use `select_toolset` to pick the minimal stack for the chosen format.
3. **10-Second Test Gate**: Always render a **10-second (or 5-second Blender) test** first, inspect the multi-beat contact sheet, get user feedback, and only then render the full film.
4. **One Continuous Stage & Factual Grounding**: Avoid generic slide decks (`Step 01` corner chrome, repeated centered headings over empty navy grounds). For repo launch videos, record every on-screen fact in `facts.md` before rendering.
5. **Visual & Audio Self-QA Loop**: Every rendered `.mp4` MUST pass `inspect_render_qa` (`ffprobe` + 6-beat contact sheet + edge/overlap check + `-14 LUFS` loudness when audio exists) before delivery.
6. **Grounded YouTube Package**: Generate the final YouTube description, `0:00` chapters, tags, and thumbnail brief from the **actual rendered timeline** via `generate_youtube_package` + `../youtube/sub-skills/metadata.md`.

## 6-Stage End-to-End Pipeline

```
Stage 1: Ideate & Retention Script  ──►  .claude/skills/youtube (ideate / script / shorts)
Stage 2: Doctor & Toolset Selection ──►  MCP harness_doctor + select_toolset
Stage 3: Scene Spec & Stage Design  ──►  motion-3d-studio / explainer-studio / stickman-studio
Stage 4: 10s Test Render + Still QA ──►  MCP render_10s_test / Playwright / HyperFrames / Blender
Stage 5: Multi-Beat QA & Audio Mix  ──►  MCP inspect_render_qa (6-frame sheet + -14 LUFS)
Stage 6: Full YouTube Upload Bundle ──►  MCP generate_youtube_package + youtube/metadata + thumbnail
```

## Quick `script.md` → Video Workflow

When the user attaches a `script.md` (or points to one in the workspace):
1. Call `compile_script_to_scene(project_name=..., script_markdown=...)` (or `script_path=...`) to generate `renders/<project>/scene-spec.json` and a runnable `index.html` matching the exact speakers, lines, and timestamps.
2. Call `render_10s_test`, inspect `qa_frames/contact_sheet.png` via `inspect_render_qa`, and generate `YOUTUBE_UPLOAD_PACKAGE.md` via `generate_youtube_package`.

## Starter Experiments (`experiments/`)

1. `01-threejs-3d-cube-short` 10s vertical 3D kinetic cube + safe-zone HUD (`Three.js` + `FFmpeg`)
2. `02-rapier-physics-explainer` 10s 3D falling blocks physics explainer (`Three.js` + `Rapier`)
3. `03-blender-glass-planet` 5s Blender glass planet orbit (`Blender` + `FFmpeg`)
4. `04-reference-style-clone` Style grammar template (`STYLE.template.md`)
5. `05-isometric-stack-explainer` Dual-aspect `16:9` / `9:16` 2.5D isometric stack + flowing data diagram
6. `06-stickman-whiteboard-short` Warm paper `#FDFDFC` stickman character + whiteboard stroke draw-on Short
