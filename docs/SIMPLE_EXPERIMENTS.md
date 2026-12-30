# Starter 3D, Explainer & Stickman Experiments

Start small. Use these 6 starter experiments in `experiments/` to test your Claude Code or Claude Desktop harness end-to-end before investing tokens in a full film.

---

## Experiment Workflow

```mermaid
flowchart LR
    Pick["Pick Experiment (01-06)"] --> Scaffold["scaffold_experiment"]
    Scaffold --> Test["render_10s_test (10s or 5s)"]
    Test --> QA["inspect_render_qa (6-Beat Sheet)"]
    QA --> Pkg["generate_youtube_package"]
    Pkg --> Upload["Review MP4 + YOUTUBE_UPLOAD_PACKAGE.md"]
```

---

## 1. Kinetic 3D Cube Short (`experiments/01-threejs-3d-cube-short`)
- **Format**: `9:16` Vertical (`1080x1920`), `10s` test (`30 fps`) · **Stack**: `three.js` + `FFmpeg`
- **Paste into Claude**:
  > Use `/harness`: run `harness_doctor`, scaffold `01-threejs-3d-cube-short` into `renders/cube-demo`, render the 10s test, inspect the 6-beat QA contact sheet, and generate `YOUTUBE_UPLOAD_PACKAGE.md`.

## 2. Rapier 3D Physics Drop Explainer (`experiments/02-rapier-physics-explainer`)
- **Format**: `9:16` Vertical (`1080x1920`), `10s` test · **Stack**: `three.js` + `Rapier` + `FFmpeg`
- **Paste into Claude**:
  > Run `/studio toolset` for a physics 3D explainer, scaffold `02-rapier-physics-explainer`, render a 10s test first, verify safe zones in QA frames, and output the YouTube Shorts metadata package.

## 3. Blender 5-Second Glass Planet Orbit (`experiments/03-blender-glass-planet`)
- **Format**: `16:9` Wide (`1920x1080`), `5s` test (`150 frames @ 30fps`) · **Stack**: `Blender MCP` + `FFmpeg`
- **Paste into Claude**:
  > Check Blender MCP, render ONE still frame first (`build_scene.py --still-only`), then render 5s, encode with FFmpeg, and generate the YouTube title/description/chapters.

## 4. Reference Style Clone (`experiments/04-reference-style-clone`)
- **Format**: Matches reference video (`STYLE.md`) · **Stack**: `HyperFrames` + `FFmpeg`
- **Paste into Claude**:
  > Probe my reference video at `[path/to/ref.mp4]`, fill out `STYLE.md` using `experiments/04-reference-style-clone/STYLE.template.md` (zero copied assets), render a 15s test about `[topic]`, and run Visual QA.

## 5. Isometric 2.5D Stack Explainer (`experiments/05-isometric-stack-explainer`)
- **Format**: Dual-Aspect `16:9` / `9:16`, `10s` test · **Stack**: `CSS 3D Isometric` + `SVG` + `FFmpeg`
- **Paste into Claude**:
  > Use `/explainer` (`isometric-25d.md`) on `05-isometric-stack-explainer`, scaffold into `renders/iso-demo`, render 10s test, verify zero clipped/overlapping text in `qa_frames/contact_sheet.png`, and generate `YOUTUBE_UPLOAD_PACKAGE.md`.

## 6. Stickman Whiteboard Short (`experiments/06-stickman-whiteboard-short`)
- **Format**: `9:16` Vertical (`1080x1920`), `10s` test · **Stack**: `HTML5 Canvas` (`#FDFDFC` paper grid) + `FFmpeg`
- **Paste into Claude / Antigravity**:
  > Use `/stickman` on `06-stickman-whiteboard-short`, scaffold into `renders/stickman-demo`, render 10s test, confirm planted feet and bottom-380px safe-zone captions in QA, and generate `YOUTUBE_UPLOAD_PACKAGE.md`.

## 7. Two-Character 3D / Sketch Comedy (`experiments/07-two-character-comedy-short` & 10-Min Sample)
- **Format**: `9:16` (`10s` hook) or `16:9` (`10m` full sketch) · **Stack**: local `three.js` (`node_modules/three`) + `edge-tts` + `FFmpeg`
- **Paste into Claude / Antigravity**:
  > Follow `docs/SAMPLE_PROMPTS.md` (`#1`) using `docs/SAMPLE_COMEDY_SCRIPT_10MIN.md`, run `benchmark_hardware_render`, compile with `style="3d"`, verify `test-10s.mp4` + `contact_sheet.png` pixels first, then render the full cut and generate `YOUTUBE_UPLOAD_PACKAGE.md`.
