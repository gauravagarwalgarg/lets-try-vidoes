# First-Principles Architecture

Most AI video workflows break in one of two ways:
1. **Strategy without pixels**: Creator skills write scripts and titles, leaving you to manually wrestle with video software.
2. **Pixels without strategy**: Code-driven renderers output an `.mp4` with no hook retention structure, no mobile safe zones, and no SEO metadata.

This repository unifies both from **first principles** around a single deterministic artifact (`scene-spec.json`) and a portable **MCP + Skills harness** that Claude Code and Claude Desktop load automatically.

---

## 3-Layer Harness Architecture

```mermaid
flowchart TB
    subgraph Clients["Claude Clients (Mac / Linux / Windows + WSL2)"]
        CC["Claude Code CLI\n(loads CLAUDE.md + .claude/skills + .mcp.json)"]
        CD["Claude Desktop\n(loads Desktop Skills .zip + claude_desktop_config.json)"]
    end

    subgraph Skills["Layer 1 & 2: Modular Agent Skills (.claude/skills/)"]
        Master["motion-youtube-harness\n(/harness orchestrator)"]
        YT["youtube\n(14 sub-skills: ideate, script, shorts, seo, metadata, thumbnail...)"]
        M3D["motion-3d-studio\n(8 sub-skills: toolset, spec, test-10s, threejs, blender, style, qa, package)"]
        Master --> YT
        Master --> M3D
    end

    subgraph MCP["Layer 3: Portable MCP Harness (harness/)"]
        Server["mcp_motion_harness.py\n(Pure Python Stdlib JSON-RPC 2.0)"]
        Doctor["harness_doctor"]
        Toolset["select_toolset"]
        Scaffold["scaffold_experiment"]
        Render["render_10s_test"]
        QA["inspect_render_qa"]
        Pkg["generate_youtube_package"]
        Server --> Doctor & Toolset & Scaffold & Render & QA & Pkg
    end

    subgraph Engines["Execution Engines (Selected Minimally)"]
        HF["HyperFrames + GSAP"]
        Three["Three.js + Rapier + Postprocessing + Tone.js"]
        Blender["Blender MCP + Blender Skills"]
        FF["FFmpeg / FFprobe"]
    end

    CC --> Master
    CD --> Master
    CC --> Server
    CD --> Server
    Render --> HF & Three & Blender & FF
    QA --> FF
```

---

## YouTube Intelligence + 3D Studio Integration

The YouTube creator skill (`.claude/skills/youtube/`) provides:
- **14 Sub-Skills**: `ideate`, `script`, `hook`, `shorts`, `thumbnail`, `seo`, `metadata`, `strategy`, `calendar`, `analyze`, `audit`, `competitor`, `repurpose`, `monetize`.
- **9 Reference Guides**: algorithm mechanics, retention scripting, thumbnail CTR, Shorts playbook, SEO playbook, analytics, monetization, repurposing, DataForSEO.
- **9 Channel Templates** & **6 YouTube API Python Scripts**.

### First-Principles Video Generation Bridge

| Traditional Text-Only Skill | This Harness |
|-----------------------------|--------------|
| Stops at text scripts & briefs | Compiles scripts into deterministic `scene-spec.json` 3D timelines |
| No video rendering engine | Integrates HyperFrames, Three.js/R3F, Rapier, Blender MCP, Manim, Remotion, FFmpeg |
| No visual quality verification | Enforces `10s test first` + FFmpeg frame extraction + mobile safe-zone QA |
| Chapters & durations guessed manually | `generate_youtube_package` reads actual `ffprobe` duration + `scene-spec.json` timestamps |
| CLI-only (`~/.claude/skills`) | Adds pure-Python MCP server + Claude Desktop `.zip` packager + WSL2 bridge |
