# First-Principles Architecture

This repository unifies **YouTube growth intelligence** with **deterministic code-driven video production** around a single source of truth (`scene-spec.json`) and a portable **MCP + Skills harness** that Claude Code and Claude Desktop load out of the box on macOS and WSL2 Ubuntu.

---

## 3-Layer Harness Architecture

```mermaid
flowchart TB
    subgraph Clients["AI Clients (macOS & WSL2 Ubuntu)"]
        AGY["Google Antigravity (App / IDE / CLI)\n(loads GEMINI.md + .agents/skills.json + .agents/plugins/)"]
        CC["Claude Code CLI\n(loads CLAUDE.md + .claude/skills + .mcp.json)"]
        CD["Claude Desktop\n(loads 5 Skill .zips + claude_desktop_config.json)"]
    end

    subgraph Skills["Layer 1 & 2: Modular Agent Skills (.claude/skills/ + .agents/skills/)"]
        Master["motion-youtube-harness\n(/harness orchestrator)"]
        YT["youtube\n(14 sub-skills: ideate, script, shorts, seo, metadata, thumbnail...)"]
        M3D["motion-3d-studio\n(8 sub-skills: toolset, spec, test-10s, threejs, blender, style, qa, package)"]
        EXP["explainer-studio\n(5 sub-skills: isometric, diagram, whiteboard, repo-launch, wrapped)"]
        STK["stickman-studio\n(Code & Model engines, acting & presets)"]
        EDIT["free-ai-video-editor\n(raw/ inspect, silence trim, v1 -> director notes -> v2 loop)"]
        Master --> YT & M3D & EXP & STK & EDIT
    end

    subgraph MCP["Layer 3: Portable MCP Harness (harness/)"]
        Server["mcp_motion_harness.py\n(Pure Python Stdlib JSON-RPC 2.0)"]
        Doctor["harness_doctor"]
        Toolset["select_toolset"]
        Scaffold["scaffold_experiment / compile_script_to_scene"]
        RawEdit["inspect_raw_media / trim_silence_cut"]
        Render["render_10s_test (DOM QA + Playwright/Blender)"]
        QA["inspect_render_qa (6-beat sheet + blackdetect)"]
        Pkg["generate_youtube_package"]
        Files["list / read / write workspace files"]
        Server --> Doctor & Toolset & Scaffold & RawEdit & Render & QA & Pkg & Files
    end

    subgraph Engines["Execution Engines (Selected Minimally)"]
        HF["HyperFrames + GSAP"]
        Three["Three.js + Rapier + Postprocessing + Tone.js"]
        Canvas["HTML/SVG Isometric & Stickman Canvas"]
        Blender["Blender MCP + Blender Skills"]
        FF["FFmpeg / FFprobe (-14 LUFS)"]
    end

    AGY --> Master
    CC --> Master
    CD --> Master
    AGY --> Server
    CC --> Server
    CD --> Server
    Render --> HF & Three & Canvas & Blender & FF
    QA --> FF
```

---

## Core Design Guarantees

| Principle | How It Is Enforced |
|-----------|--------------------|
| **Deterministic Time `f(t)`** | Scenes expose `window.__renderAtTime(t)` or frame-driven transforms never `Math.random()` or wall-clock timers |
| **One Continuous Stage** | Explainers and stickman videos keep one continuous stage and subject-derived palette rather than slide-deck chrome |
| **Dual-Aspect Native** | Layouts adapt cleanly to both `16:9` (`1920x1080`) and `9:16` (`1080x1920`) with Shorts UI safe zones |
| **Multi-Beat Contact Sheet QA** | `inspect_render_qa` samples 6 beats (`3x2` sheet) + `ffprobe` so clipped or overlapping text is caught before final render |
| **Zero-Friction Portability** | Pure-Python MCP server + bash-only `bootstrap.sh` works across macOS and WSL2 Ubuntu without extra host dependencies |
