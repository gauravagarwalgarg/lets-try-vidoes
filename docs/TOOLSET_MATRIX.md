# Minimal Toolset Selection Matrix (20 Motion Studio Repos)

First-principles rule: **the model alone is not enough, and you do not need all 20 tools**. Always install the smallest stack that solves your video.

---

## Decision Flowchart

```mermaid
flowchart TD
    Start["What kind of video are you making?"] --> HW["Run benchmark_hardware_render()"]
    HW --> Q1{"Photoreal still, thumbnail,\nor has discrete CUDA/Metal GPU?"}
    Q1 -->|Yes| B1["Blender 5.x / MCP (03) + FFmpeg (02)\nOn CPU-only: scope to --still-only or <=3s stingers"]
    Q1 -->|No| Q2{"Need 3D conversation,\ncamera cuts, or physics (10s-10m)?"}

    Q2 -->|Yes| Q3{"Need rigid-body\nphysics/collisions?"}
    Q3 -->|Yes| T1["local three.js (09) + Rapier (04) + FFmpeg (02)"]
    Q3 -->|No| T2["local three.js (09) + FFmpeg (02)\nDual-canvas #stage + workers=2 on <=4GB RAM"]
    T1 --> Opt3D["Optional Add-ons:\nPostprocessing (06), Theatre.js (05), Tone.js (07)"]
    T2 --> Opt3D

    Q2 -->|No| Q4{"Maths/equations or\nReact components?"}
    Q4 -->|Maths / Proofs| M1["Manim (13) + FFmpeg (02)"]
    Q4 -->|React Timeline| R1["Remotion (11) + Remotion Skills (12) + FFmpeg (02)"]
    Q4 -->|Python Clip Edit| P1["MoviePy (14) + FFmpeg (02)"]
    Q4 -->|2D Motion / Promo / Captions| H1["HyperFrames (01) + FFmpeg (02)\nOptional: GSAP (08), Lottie Skill (16)"]
```

---

## License & Maintenance Guardrails

Before shipping commercial or client work, verify these specific caveats from the 20-repo catalog:

| Repo | License / Status | Practical Rule |
|------|------------------|----------------|
| **HyperFrames (01)** | Apache-2.0 | Safe default for promos, explainers, animated captions. Requires Node >= 22.19 + FFmpeg. |
| **FFmpeg (02)** | LGPL / GPL | Required backbone for all rendering, probing, and frame QA. |
| **Blender MCP (03)** | GPL-3.0 | Core MCP is free; some optional paid extras exist. |
| **Rapier (04)** | Apache-2.0 | Use `@dimforge/rapier3d-compat` WASM package with Three.js. |
| **Theatre.js (05)** | Apache-2.0 core / **AGPL-3.0 studio** | Quiet repo since Aug 2024; avoid shipping `@theatre/studio` inside proprietary products. |
| **GSAP (08)** | GSAP "No Charge" License | Read terms before paid SaaS redistribution. |
| **Remotion (11)** | Custom Remotion License | Free for individuals & small teams; paid company license for larger orgs. |
| **LYGIA (15)** | **Prosperity + Patron** | Free for non-commercial use only; commercial work requires sponsor/commercial license. |

See full install lines in [`.claude/skills/motion-3d-studio/references/motion-studio-repos.md`](../.claude/skills/motion-3d-studio/references/motion-studio-repos.md).
