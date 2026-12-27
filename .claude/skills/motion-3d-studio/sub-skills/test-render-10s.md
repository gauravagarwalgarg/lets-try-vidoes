# Sub-Skill: 10-Second Test Render Gate (`/studio test-10s`)

Never render a full film first. Build and render a **10-second test** (or 5-second Blender test), extract QA frames, and confirm with the user before full production.

## Inputs Required

- `renders/<project>/scene-spec.json` (or simple idea + orientation)

## Reference Files

- `references/3d-camera-lighting-guide.md`
- `references/motion-studio-repos.md`

## Execution Steps

1. Confirm prerequisites via `harness_doctor` (Node >= 22.19 + FFmpeg for HyperFrames/Three.js, or Blender + FFmpeg for Blender MCP).
2. Render **only `0s–10s`** (or `0s–5s` for raytraced Blender) at `30 fps` to save tokens and time:
   - **HyperFrames**: `npx hyperframes render --duration 10` -> `test-10s.mp4`
   - **Three.js / Canvas**: Render deterministic frames `frame_%04d.png` at `t = frame / fps` and encode via FFmpeg (`-c:v libx264 -pix_fmt yuv420p -crf 18`).
   - **Blender MCP**: Render **1 single still frame** first (`t = 2.0s`), inspect lighting/composition, then render remaining frames and encode with FFmpeg.
   - Or invoke MCP `render_10s_test` for automated rendering + QA extraction.
3. Run `/studio qa` (`inspect_render_qa`) on `test-10s.mp4` to extract `0s`, `5s`, `9s` frames and `ffprobe` metadata.
4. Present the `.mp4` path, the 3 QA observations, and **3 specific improvements** to make before rendering the full-length video. Wait for user notes!
