---
name: motion-3d-studio
description: >
  Code-driven 2D/3D video production studio for Claude Code and Claude Desktop.
  Builds deterministic motion graphics, browser 3D scenes, physics simulations,
  Blender renders, and visual QA loops using HyperFrames, FFmpeg, Blender MCP,
  Three.js, React Three Fiber, Rapier, Theatre.js, Postprocessing, Tone.js,
  GSAP, Remotion, and Manim.
  Triggers on: "/studio", "/video-3d", "/video-test", "/video-style",
  "3d video", "motion graphics", "hyperframes", "blender", "three.js",
  "rapier physics", "render mp4", "10 second test".
tools:
  - Read
  - Write
  - Edit
  - Bash
  - Grep
  - Glob
  - WebSearch
---

# Motion 3D Studio Skill (`/studio`)

> Code-driven motion graphics & 3D video production studio. Every pixel and
> camera coordinate is a deterministic function of time.

## Command Router

| Command | Sub-Skill | Purpose |
|---------|-----------|---------|
| `/studio toolset` | `sub-skills/toolset-select.md` | Pick the smallest set of repos for the video |
| `/studio spec` | `sub-skills/scene-spec.md` | Convert idea or YouTube script into `scene-spec.json` |
| `/studio test-10s` | `sub-skills/test-render-10s.md` | Render a 10s test clip + QA frames before full film |
| `/studio threejs` | `sub-skills/threejs-motion.md` | Browser 3D (Three.js, R3F, Rapier, Postprocessing, Tone.js) |
| `/studio blender` | `sub-skills/blender-3d.md` | Real 3D scenes via Blender MCP + still-frame gate + FFmpeg |
| `/studio style` | `sub-skills/style-clone.md` | Extract `STYLE.md` from a reference video without copying assets |
| `/studio qa` | `sub-skills/visual-qa.md` | FFmpeg frame extraction + cut-off text / pacing / contrast audit |
| `/studio package` | `sub-skills/package-youtube.md` | Build upload-ready YouTube description, chapters, tags, thumbnails |

## Reference Files (Load On-Demand)

| File | Content |
|------|---------|
| `references/motion-studio-repos.md` | All 20 Motion Studio repos, install lines, licenses, and caveats |
| `references/3d-camera-lighting-guide.md` | Camera trajectories, mobile safe zones, lighting, physics, audio sync |
| `references/cross-platform-wsl-guide.md` | Optimizing macOS, Linux, and Windows + WSL2 Ubuntu (Claude Code & Desktop) |

## Studio Guardrails

1. **No Bloat & Hardware Routing**: Run `benchmark_hardware_render` first. Start with local `Three.js` (`node_modules/three`) + FFmpeg for continuous 3D motion on CPU/low-RAM hosts (`10s–10m+`); scope headless CPU Blender to `--still-only` hero frames, thumbnails, and `<= 3s` stingers unless GPU acceleration is present. Add Rapier only for rigid-body physics; add Postprocessing only on Three.js scenes.
2. **10-Second Rule**: Never render a 60s+ video without first rendering and inspecting a 5–10s test.
3. **Always Verify Text Safety**: For `1080x1920` YouTube Shorts, keep titles and subtitles inside `x: 60..920`, `y: 180..1500` (clear of bottom `380px` and right `140px` UI overlays).
4. **Competitor Hook Research**: Use `fetch_youtube_transcript` to tear down pacing and hooks when planning new scripts without copying assets.
5. **Close the Loop with YouTube**: Every final render ends with `sub-skills/package-youtube.md` so the video ships with complete metadata, chapters (`0:00`), SEO description, and thumbnail concepts.
