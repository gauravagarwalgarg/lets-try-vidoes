# Motion Studio + YouTube AI Harness (`CLAUDE.md`)

> Automatically loaded by Claude Code (and referenced by Claude Desktop Projects).
> First-principles harness unifying YouTube creator strategy/scripting with
> deterministic 3D motion, technical explainers, and stickman character rendering
> on macOS and WSL2 Ubuntu.

## Architecture

```
.claude/skills/
  motion-youtube-harness/SKILL.md   # Master end-to-end orchestrator (/harness, /make-video)
  motion-3d-studio/                 # 3D & motion production skill (8 sub-skills, 3 refs)
  explainer-studio/                 # Isometric 2.5D, diagrams, whiteboard, repo launch, wrapped batch
  stickman-studio/                  # Character-driven stickman & paper-grid explainers
  youtube/                          # YouTube creator skill (14 sub-skills, 9 refs, 9 templates, 6 scripts)
harness/
  mcp_motion_harness.py             # Pure-Python MCP stdio server (Claude Desktop + Claude Code)
  config_generator.py               # macOS / Linux / WSL2 Ubuntu MCP config generator
  package_desktop_skills.py         # Packages .claude/skills/* into Claude Desktop .zip bundles
  validate_claude_setup.py          # Claude skill, config, and hygiene validator
experiments/                        # 6 starter 3D / isometric / stickman experiments (01..06)
docs/                               # Mermaid-style GitHub pipeline & setup docs
scripts/                            # Cross-platform bash bootstrap (bootstrap.sh)
```

## Non-Negotiable Operating Rules

1. **Always Confirm Inputs First**: Ask for topic, target length, orientation (`9:16` vertical vs `16:9` wide), and style (`3D`, `Explainer/Isometric/Diagram`, or `Stickman/Whiteboard`) before scaffolding.
2. **Smallest Toolset First**: Run `select_toolset`. Start with `HyperFrames + FFmpeg` for 2D/explainers/stickman, `three.js + FFmpeg` for browser 3D, or `Blender MCP + FFmpeg` only when real 3D meshes/raytracing are required.
3. **10-Second Test First**: Always render a **10s test** (or **5s + 1 still frame** for Blender) and get user notes before rendering the full film.
4. **One Continuous Stage & Grounded Facts**: Never fall back to disconnected slide decks or `Step 01` chrome. For repo launch videos, record every on-screen fact in `facts.md` first.
5. **Multi-Beat Visual & Audio Self-QA**: Run `inspect_render_qa` on every `.mp4`, inspect the 6-beat `contact_sheet.png` for clipped/overlapping text (`16:9` & `9:16` safe zones), and verify `-14 LUFS` audio mixing when audio is included.
6. **Complete YouTube Package**: Every finished video ends with `generate_youtube_package` (or `/youtube metadata` + `/youtube thumbnail`) using the **measured** duration and `0:00` chapters from `scene-spec.json`.

## Primary Commands

- `/harness` or `/make-video` — Run the full 6-stage pipeline from idea -> rendered MP4 -> YouTube package
- `/studio toolset | spec | test-10s | threejs | blender | style | qa | package` — Motion 3D Studio sub-skills
- `/explainer` — Isometric 2.5D, progressive diagrams, whiteboard scribe, repo launch, or wrapped batch
- `/stickman` — Stickman character explainers (`paper-minimal`, `whiteboard-scribe`, `amber-noir`, `retro-crt`, `pixel-theater`)
- `/youtube ideate | script | hook | shorts | thumbnail | seo | metadata | strategy | calendar | analyze | audit | competitor | repurpose | monetize` — YouTube growth sub-skills

## Model Tip (Claude Code)

Run `claude --model opus` (or `/model` -> Opus, then `/status` to verify).
