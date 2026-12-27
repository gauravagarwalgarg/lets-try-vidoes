# Motion Studio + YouTube Harness Documentation

Welcome to the documentation hub for the **Portable 3D Motion Video & YouTube Creator AI Harness** — combining YouTube creator strategy and retention scripting with a code-driven 2D/3D Motion Studio stack for both **Claude Code** and **Claude Desktop**.

## System At A Glance

```mermaid
flowchart LR
    Idea["Simple Idea or Reference Clip"] --> YT["Layer 1: YouTube Intelligence\n(.claude/skills/youtube)"]
    YT --> Spec["Deterministic Scene Spec\n(scene-spec.json)"]
    Spec --> Studio["Layer 2: 3D Motion Studio\n(.claude/skills/motion-3d-studio)"]
    Studio --> Harness["Layer 3: Portable MCP Harness\n(harness/mcp_motion_harness.py)"]
    Harness --> Test10["10s Test Render + FFprobe QA"]
    Test10 -->|"Visual QA Fix"| Studio
    Test10 -->|"Approved"| Full["Full MP4 + YouTube Upload Package\n(Title, Description, 0:00 Chapters, Tags, Thumbnails)"]
```

## Documentation Index

| Document | What You Will Find |
|----------|--------------------|
| [ARCHITECTURE.md](./ARCHITECTURE.md) | First-principles 3-layer design, skill adoption map, and MCP tool architecture |
| [PIPELINE.md](./PIPELINE.md) | End-to-end 6-stage video pipeline, sequence diagrams, and 10s test + visual QA state machine |
| [TOOLSET_MATRIX.md](./TOOLSET_MATRIX.md) | Minimal repo selector flowchart across all 20 Motion Studio repos + license caveats |
| [CROSS_PLATFORM_SETUP.md](./CROSS_PLATFORM_SETUP.md) | macOS, Linux, and Windows + WSL2 Ubuntu optimization for Claude Code & Claude Desktop |
| [SIMPLE_EXPERIMENTS.md](./SIMPLE_EXPERIMENTS.md) | 4 starter 3D & motion experiments with copy-paste prompts for Claude |
