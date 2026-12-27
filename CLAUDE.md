# Motion Studio + YouTube AI Harness (`CLAUDE.md`)

> Automatically loaded by Claude Code (and referenced by Claude Desktop Projects).
> First-principles harness unifying YouTube creator strategy/scripting with
> deterministic 3D & motion video rendering.

## Architecture

```
.claude/skills/
  motion-youtube-harness/SKILL.md   # Master end-to-end orchestrator (/harness, /make-video)
  motion-3d-studio/                 # 3D & motion production skill (8 sub-skills, 3 refs)
  youtube/                          # YouTube creator skill (14 sub-skills, 9 refs, 9 templates, 6 scripts)
harness/
  mcp_motion_harness.py             # Pure-Python MCP stdio server (Claude Desktop + Claude Code)
  config_generator.py               # Cross-platform Mac/Linux/WSL2/Windows MCP config generator
  package_desktop_skills.py         # Packages .claude/skills/* into Claude Desktop .zip bundles
experiments/                        # 4 starter 3D/motion experiments (01..04)
docs/                               # Mermaid-style GitHub pipeline & setup docs
scripts/                            # Cross-platform bootstrap.sh & bootstrap.ps1
```

## Non-Negotiable Operating Rules

1. **Always Confirm Inputs First**: Ask for topic, target length, orientation (`9:16` vertical vs `16:9` wide), and dimension (`2D` vs `3D`) before scaffolding.
2. **Smallest Toolset First**: Run `select_toolset` (or `.claude/skills/motion-3d-studio/sub-skills/toolset-select.md`). Start with `HyperFrames + FFmpeg` for 2D/captions, `three.js + FFmpeg` for browser 3D, or `Blender MCP + FFmpeg` only when real 3D meshes/raytracing are required.
3. **10-Second Test First**: Always render a **10s test** (or **5s + 1 still frame** for Blender) and get user notes before rendering the full film.
4. **Verify Installs & Respect Licenses**: Check any external repo install command against its current README before running; flag license terms (`LYGIA` non-commercial, `Remotion` company tier, `Theatre.js` AGPL studio, `GSAP` standard license).
5. **Visual Self-QA Gate**: Run `inspect_render_qa` on every `.mp4`, inspect extracted PNG frames for clipped/tiny text or Shorts UI overlap (bottom `380px`, right `140px`), and fix once before scaling.
6. **Complete YouTube Package**: Every finished video ends with `generate_youtube_package` (or `/youtube metadata` + `/youtube thumbnail`) using the **measured** duration and `0:00` chapters from `scene-spec.json`.

## Primary Commands

- `/harness` or `/make-video` Run the full 6-stage pipeline from idea -> 3D MP4 -> YouTube package
- `/studio toolset | spec | test-10s | threejs | blender | style | qa | package` Motion 3D Studio sub-skills
- `/youtube ideate | script | hook | shorts | thumbnail | seo | metadata | strategy | calendar | analyze | audit | competitor | repurpose | monetize` YouTube growth sub-skills

## Model Tip (Claude Code)

Run `claude --model opus` (or `/model` -> Opus, then `/status` to verify).
