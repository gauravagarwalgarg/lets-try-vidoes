# Motion Studio 20-Repo Reference Catalog

> Curated catalog of open-source rendering, physics, camera, shader, and audio libraries.
> Rule: Always pick the **smallest set of repos** for the video you are making today.
> Always read the upstream README & license before commercial client delivery.

---

## Core: Make the Video

| # | Tool | Repo | Install / Setup | Prereqs | License & Caveats |
|---|------|------|-----------------|---------|-------------------|
| 01 | **HyperFrames** | `heygen-com/hyperframes` | `npx skills add heygen-com/hyperframes` -> `npx hyperframes init my-video` -> `npx hyperframes preview` / `render` (or Claude plugin: `claude plugin marketplace add heygen-com/hyperframes`) | Node >= 22.19, FFmpeg | Apache-2.0. HTML/GSAP-to-MP4 engine. |
| 02 | **FFmpeg** | `FFmpeg/FFmpeg` | macOS: `brew install ffmpeg`; Ubuntu/WSL: `sudo apt install -y ffmpeg`; Windows: `winget install Gyan.FFmpeg` | Native binary | LGPL / GPL (depending on build flags). Essential for mux, trim, probe, frame QA. |
| 03 | **Blender MCP** | `ahujasid/mcp-for-blender` | macOS/Linux: `curl -LsSf https://www.mcp-for-blender.com/install.sh \| sh`; Windows PS: `irm https://www.mcp-for-blender.com/install.ps1 \| iex`; Manual: `claude mcp add blender uvx mcp-for-blender` | Blender 3.0+, Python 3.10+, `uv` | GPL-3.0. Core is free; some optional extras have paid tiers. Inspect remote scripts before running. |

## Physics, Camera, Film Look, Audio-in-Code

| # | Tool | Repo | Install / Setup | Prereqs | License & Caveats |
|---|------|------|-----------------|---------|-------------------|
| 04 | **Rapier** | `dimforge/rapier` | `npm install @dimforge/rapier3d-compat` (WASM) | Pair with Three.js | Apache-2.0. Real rigid-body physics (collisions, gravity, vehicles). |
| 05 | **Theatre.js** | `theatre-js/theatre` | `npm install --save @theatre/core @theatre/studio` | Three.js / web | Apache-2.0 (`@theatre/core`), **AGPL-3.0** (`@theatre/studio`). No repo push since Aug 2024; check before depending in products. |
| 06 | **Postprocessing** | `pmndrs/postprocessing` | `npm install three postprocessing` | Three.js | Zlib. Bloom, Depth of Field, vignette, film grain. |
| 07 | **Tone.js** | `Tonejs/Tone.js` | `npm install tone` | Web Audio / OfflineAudioContext | MIT. Programmatic synths/SFX; export WAV and mux with FFmpeg for MP4. |

## 3D & Animation Building Blocks

| # | Tool | Repo | Install / Setup | Prereqs | License & Caveats |
|---|------|------|-----------------|---------|-------------------|
| 08 | **GSAP** | `greensock/GSAP` | `npm install gsap` | JS/HTML | GSAP "no charge" standard license (check terms for paid SaaS/client resale). Default motion engine in HyperFrames. |
| 09 | **three.js** | `mrdoob/three.js` | `npm install three` | Browser / Headless Chromium | MIT. Foundation for browser 3D, Rapier, Postprocessing, Theatre.js. |
| 10 | **React Three Fiber** | `pmndrs/react-three-fiber` | `npm install three @types/three @react-three/fiber` | React 18 (R3F v8) or React 19 (R3F v9) | MIT. Declarative Three.js in React/Remotion. |

## Other Programmatic Video Engines

| # | Tool | Repo | Install / Setup | Prereqs | License & Caveats |
|---|------|------|-----------------|---------|-------------------|
| 11 | **Remotion** | `remotion-dev/remotion` | `npx create-video@latest` | Node, FFmpeg | Custom Remotion License (free for individuals & small companies; paid license for larger companies). |
| 12 | **Remotion Skills** | `remotion-dev/skills` | `npx remotion skills add` (inside project) or `npx skills add remotion-dev/skills` | Remotion | Teaches Claude best practices for Remotion compositions & captions. |
| 13 | **Manim** | `ManimCommunity/manim` | `pip install manim` | FFmpeg, Cairo, Pango, LaTeX (for formulas) | MIT. Mathematical & technical explainers in Python. |
| 14 | **MoviePy** | `Zulko/moviepy` | `pip install moviepy` | FFmpeg | MIT. Python timeline cutting, overlays, concatenation. |

## Shaders, Motion Design Rules, & Base Agent Stack

| # | Tool | Repo | Install / Setup | Prereqs | License & Caveats |
|---|------|------|-----------------|---------|-------------------|
| 15 | **LYGIA** | `patriciogonzalezvivo/lygia` | `npx degit https://github.com/patriciogonzalezvivo/lygia.git lygia` | GLSL/Shader setup | **Prosperity + Patron license**: free for non-commercial; commercial use requires sponsor/commercial license. |
| 16 | **Lottie Motion Skill** | `LottieFiles/motion-design-skill` | `npx skills add LottieFiles/motion-design-skill` | Any animation tool | MIT. Teaches easing, timing, choreography before coding. |
| 17 | **Motion Skills** | `iart-ai/motion-skills` | `npx skills add iart-ai/motion-skills` | Local preview studio | MIT. 10 skills for explainers, charts, launch videos (optional MCP needs API key). |
| 18 | **Blender Skills** | `arjun988/blender-skills` | `git clone https://github.com/arjun988/blender-skills.git` -> copy `.claude/skills` | Blender MCP (03) | MIT. Modeling, materials, rigging, export habits for Claude. |
| 19 | **Claude Code** | `anthropics/claude-code` | macOS/Linux/WSL: `curl -fsSL https://claude.ai/install.sh \| bash`; Win PS: `irm https://claude.ai/install.ps1 \| iex` | Paid Claude plan or API | Core CLI runtime (`claude --model opus`). |
| 20 | **Claude Skills** | `anthropics/skills` | `/plugin marketplace add anthropics/skills` | Claude Code | Per-skill license. Reference agent skill patterns. |

---

## Minimal Stack Decision Matrix

| Video Goal | Install First | Add Only If Needed |
|------------|---------------|-------------------|
| Titles, product promo, explainer, animated captions | **HyperFrames (01) + FFmpeg (02)** | GSAP (08) or Lottie Skill (16) |
| Photoreal 3D scene or short 3D film | **Blender MCP (03) + FFmpeg (02)** | Blender Skills (18) |
| Interactive/browser 3D scene | **three.js (09) + FFmpeg (02)** | React Three Fiber (10) if React |
| Cars, crashes, falling blocks with real physics | **Rapier (04) + three.js (09) + FFmpeg (02)** | Postprocessing (06) |
| Directed cinematic camera curves | **Theatre.js (05) + three.js (09)** | Postprocessing (06) for DoF |
| Film look (bloom, DoF, vignette, grain) | **Postprocessing (06) + three.js (09)** | LYGIA (15) *check commercial license!* |
| Soundtrack & SFX generated in code | **Tone.js (07) + FFmpeg (02)** | |
| Maths / algorithms / equation animations | **Manim (13) + FFmpeg (02)** | |
| React-native video components & captions | **Remotion (11) + Remotion Skills (12)** | GSAP (08), R3F (10) |
| Python batch clipping & concatenating | **MoviePy (14) + FFmpeg (02)** | Motion Skills (17) |
