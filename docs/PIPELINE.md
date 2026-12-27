# End-to-End 3D Video & YouTube Pipeline

Every video flows through **6 deterministic stages** with two mandatory gates:
1. **The 10-Second Test Gate** (never burn tokens/GPU on a full render before validating a 5–10s slice).
2. **The Visual Self-QA Gate** (extract frames, check typography safe zones and lighting, fix once before scaling).

---

## Pipeline Sequence Diagram

```mermaid
sequenceDiagram
    actor User
    participant Claude as Claude (Desktop or Code)
    participant YT as youtube Skill
    participant M3D as motion-3d-studio Skill
    participant MCP as MCP Motion Harness
    participant Engine as 3D Engine + FFmpeg

    User->>Claude: "Make a 3D Short on why code beats blurry AI video"
    Claude->>MCP: harness_doctor()
    MCP-->>Claude: OS/WSL2, Node, FFmpeg, Blender status

    Claude->>YT: Run ideate / shorts / script
    YT-->>Claude: Hook (0-3s), visual cues, target keyword

    Claude->>MCP: select_toolset(goal, aspect_ratio="9:16")
    MCP-->>Claude: Minimal stack (e.g. three.js + ffmpeg)

    Claude->>M3D: Build deterministic scene-spec.json
    Claude->>MCP: render_10s_test(project_name)
    MCP->>Engine: Render frames + encode test-10s.mp4
    Engine-->>MCP: test-10s.mp4 + ffprobe stats
    MCP->>Engine: Extract start/mid/end PNG + contact_sheet.png
    MCP-->>Claude: Video path + QA frames

    Claude->>User: Present 10s test + 3 suggested fixes
    User-->>Claude: "Looks crisp, scale to full video"

    Claude->>Engine: Render full video + Tone.js/FFmpeg loudnorm (-14 LUFS)
    Claude->>MCP: inspect_render_qa(final.mp4)
    Claude->>MCP: generate_youtube_package(final.mp4)
    MCP-->>Claude: YOUTUBE_UPLOAD_PACKAGE.md (Titles, Description, 0:00 Chapters, Tags, Thumbnails)
    Claude-->>User: Final MP4 + Complete Upload Package
```

---

## 10-Second Test & Self-QA State Machine

```mermaid
stateDiagram-v2
    [*] --> ContextCheck: Topic + 9:16/16:9 + 2D/3D
    ContextCheck --> ToolsetSelect: harness_doctor + minimal stack
    ToolsetSelect --> SceneSpec: Write scene-spec.json
    SceneSpec --> StillGate: If Blender, render 1 still frame first
    StillGate --> Test10s: Frame approved
    SceneSpec --> Test10s: Browser 3D / HyperFrames
    Test10s --> VisualQA: Extract 0s, mid, end PNGs + ffprobe
    VisualQA --> FixScene: Cut-off text / bad contrast / clipping
    FixScene --> Test10s: Re-render test once
    VisualQA --> UserReview: QA Checklist Passed
    UserReview --> FullRender: User approves 10s test
    FullRender --> FinalQA: Inspect final MP4 streams + loudnorm
    FinalQA --> YouTubePackage: Generate SEO description, 0:00 chapters, tags, thumbnails
    YouTubePackage --> [*]
```
