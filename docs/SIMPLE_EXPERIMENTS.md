# Simple 3D & Motion Video Experiments to Try With Claude

Start small. Use these 4 starter experiments in `experiments/` to test your Claude Code or Claude Desktop harness end-to-end before investing tokens in a full film.

---

## Experiment Workflow

```mermaid
flowchart LR
    Pick["Pick Experiment (01-04)"] --> Scaffold["scaffold_experiment"]
    Scaffold --> Test["render_10s_test (10s or 5s)"]
    Test --> QA["inspect_render_qa (3 PNG frames)"]
    QA --> Pkg["generate_youtube_package"]
    Pkg --> Upload["Review MP4 + YOUTUBE_UPLOAD_PACKAGE.md"]
```

---

## 1. Kinetic 3D Cube Short (`experiments/01-threejs-3d-cube-short`)
- **Format**: `9:16` Vertical (`1080x1920`), `10s` test (`30 fps`)
- **Stack**: `three.js` + `FFmpeg` (with pure-FFmpeg safe-zone animatic fallback if Chromium isn't installed yet)
- **Hook**: *"STOP SHIPPING BLURRY AI VIDEO"* -> 3D glass/wireframe cube rotates with crisp typography inside mobile safe zones.
- **Paste into Claude**:
  > Use the `motion-youtube-harness`: run `harness_doctor`, scaffold `01-threejs-3d-cube-short` into `renders/cube-demo`, render the 10s test, inspect the QA frames, and generate the complete YouTube upload package.

## 2. Rapier 3D Physics Drop Explainer (`experiments/02-rapier-physics-explainer`)
- **Format**: `9:16` Vertical (`1080x1920`), `10s` test
- **Stack**: `three.js` + `@dimforge/rapier3d-compat` + `FFmpeg`
- **Idea**: Three glowing blocks representing *Hook*, *Retention*, and *SEO* drop onto a 3D stage with real gravity and bounce while kinetic labels lock into place.
- **Paste into Claude**:
  > Run `/studio toolset` for a physics 3D explainer, scaffold `02-rapier-physics-explainer`, render a 10s test first, check text safe zones in QA frames, and output the YouTube Shorts metadata package.

## 3. Blender 5-Second Glass Planet Orbit (`experiments/03-blender-glass-planet`)
- **Format**: `16:9` Wide (`1920x1080`), `5s` test (`150 frames @ 30fps`)
- **Stack**: `Blender MCP` (`mcp-for-blender`) + `FFmpeg`
- **Idea**: Frosted glass sphere with glowing orbital ring on a dark slate studio floor, one warm key light + cyan rim light, smooth 5s camera orbit.
- **Paste into Claude**:
  > Check that Blender MCP is running. Use `experiments/03-blender-glass-planet/build_scene.py` (or Blender MCP), render ONE still frame first for approval, then render 5s (`150` frames), encode with FFmpeg, and generate the YouTube title/description/chapters.

## 4. Reference Style Clone (`experiments/04-reference-style-clone`)
- **Format**: Matches your reference video (`STYLE.md`)
- **Stack**: `HyperFrames` + `FFmpeg`
- **Idea**: Give Claude any clip you admire, distill its pacing, colors, and typography rules into `STYLE.md` (zero copied assets), and render a fresh 15s test video on your own topic.
- **Paste into Claude**:
  > Watch/probe my reference video at `[path/to/ref.mp4]`, write `STYLE.md` using `experiments/04-reference-style-clone/STYLE.template.md`, then generate a 15s original HyperFrames video about `[my topic]` and run Visual QA.
