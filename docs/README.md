# Motion Studio + YouTube Harness Documentation

Documentation hub for the **Portable 3D, Explainer & Stickman AI Video Harness** running on **macOS** and **WSL2 Ubuntu** for both **Claude Code** and **Claude Desktop**.

## System At A Glance

```mermaid
flowchart LR
    Idea["Simple Idea / Repo / Data"] --> YT["Layer 1: YouTube Intelligence\n(.claude/skills/youtube)"]
    YT --> Spec["Deterministic Scene Spec\n(scene-spec.json)"]
    Spec --> Engines["Layer 2: Visual Directors\n(motion-3d-studio / explainer-studio / stickman-studio)"]
    Engines --> Harness["Layer 3: Portable MCP Harness\n(harness/mcp_motion_harness.py)"]
    Harness --> Test10["10s Test Render + 6-Beat Contact Sheet QA"]
    Test10 -->|"Visual & Audio QA Fix"| Engines
    Test10 -->|"Approved"| Full["Full MP4 (-14 LUFS) + YouTube Upload Package\n(Titles, Description, 0:00 Chapters, Tags, Thumbnails)"]
```

## Documentation Index

| Document | What You Will Find |
|----------|--------------------|
| [ARCHITECTURE.md](./ARCHITECTURE.md) | First-principles 3-layer design across all 5 skills and pure-Python MCP server |
| [PIPELINE.md](./PIPELINE.md) | End-to-end 6-stage pipeline, sequence diagrams, and 10s test + 6-beat QA state machine |
| [TOOLSET_MATRIX.md](./TOOLSET_MATRIX.md) | Hardware-aware selector across `three.js`, `Blender 5.x`, and 20 motion tools + licenses |
| [CROSS_PLATFORM_SETUP.md](./CROSS_PLATFORM_SETUP.md) | Pure-bash macOS & WSL2 Ubuntu setup for Antigravity, Claude Code, and Claude Desktop |
| [SIMPLE_EXPERIMENTS.md](./SIMPLE_EXPERIMENTS.md) | 7 starter 3D, isometric, stickman & comedy experiments with copy-paste prompts |
| [SAMPLE_PROMPTS.md](./SAMPLE_PROMPTS.md) | Ready-to-run prompts for full-context Three.js 3D, Blender stills, YouTube teardown & raw edits |
| [SAMPLE_COMEDY_SCRIPT_10MIN.md](./SAMPLE_COMEDY_SCRIPT_10MIN.md) | Full 10-minute (`16:9`) 3-character hard-core comedy script ready for `compile_script_to_scene` |
