# End-to-End Video & YouTube Pipeline

Every video flows through **6 deterministic stages** with two mandatory gates:
1. **The 10-Second Test Gate** (never burn tokens/GPU on a full render before validating a 5–10s slice).
2. **The Multi-Beat Visual & Audio QA Gate** (`ffprobe` + 6-beat `3x2` contact sheet + edge/overlap check + `-14 LUFS` loudness).

---

## Pipeline Sequence Diagram

```mermaid
sequenceDiagram
    actor User
    participant Claude as Claude (Desktop or Code)
    participant YT as youtube Skill
    participant Dir as Director Skill (3D / Explainer / Stickman)
    participant MCP as MCP Motion Harness
    participant Engine as Render Engine + FFmpeg

    User->>Claude: "Make a 3D / isometric / stickman video on [topic]"
    Claude->>MCP: harness_doctor()
    MCP-->>Claude: macOS or WSL2 Ubuntu tool readiness

    Claude->>YT: Run ideate / shorts / script
    YT-->>Claude: Hook (0-3s), word-timed beats, target keyword

    Claude->>MCP: select_toolset(goal, aspect_ratio)
    MCP-->>Claude: Minimal stack (e.g. three.js + ffmpeg or HTML/Canvas + ffmpeg)

    Claude->>Dir: Build one-stage scene-spec.json (dual-aspect 16:9 / 9:16)
    Claude->>MCP: render_10s_test(project_name)
    MCP->>Engine: Render frames + encode test-10s.mp4
    Engine-->>MCP: test-10s.mp4 + ffprobe stats
    MCP->>Engine: Extract 6-beat 3x2 contact_sheet.png + start/mid/end PNGs
    MCP-->>Claude: Video path + QA contact sheet

    Claude->>User: Present 10s test + 3 concrete improvements
    User-->>Claude: "Looks crisp, render full cut"

    Claude->>Engine: Render full video + -14 LUFS sidechain audio mix
    Claude->>MCP: inspect_render_qa(final.mp4)
    Claude->>MCP: generate_youtube_package(final.mp4)
    MCP-->>Claude: YOUTUBE_UPLOAD_PACKAGE.md (Titles, Description, 0:00 Chapters, Tags, Thumbnails)
    Claude-->>User: Final MP4 + Complete Upload Package
```

---

## 10-Second Test & Multi-Beat Self-QA State Machine

```mermaid
stateDiagram-v2
    [*] --> ContextCheck: Topic + 9:16/16:9 + Style (3D / Explainer / Stickman)
    ContextCheck --> ToolsetSelect: harness_doctor + minimal stack
    ToolsetSelect --> SceneSpec: One-stage scene-spec.json (+ facts.md if repo launch)
    SceneSpec --> StillGate: If Blender, render 1 still frame first
    StillGate --> Test10s: Frame approved
    SceneSpec --> Test10s: Browser 3D / Isometric / Stickman Canvas
    Test10s --> VisualQA: ffprobe + 6-beat 3x2 contact_sheet.png
    VisualQA --> FixScene: Clipped text / overlap / static slide / bad contrast
    FixScene --> Test10s: Re-render test once
    VisualQA --> UserReview: Multi-Beat QA Passed
    UserReview --> FullRender: User approves 10s test
    FullRender --> FinalQA: Inspect final MP4 + -14 LUFS loudness
    FinalQA --> YouTubePackage: Generate SEO description, 0:00 chapters, tags, thumbnails
    YouTubePackage --> [*]
```
