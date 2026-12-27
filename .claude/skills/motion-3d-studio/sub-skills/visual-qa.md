# Sub-Skill: Visual Self-QA Loop (`/studio qa`)

Every rendered `.mp4` must be verified programmatically and visually before presenting it as complete or moving from a 10s test to a full film.

## Reference Files

- `references/3d-camera-lighting-guide.md`

## Execution Steps

1. **Run Technical Probe (`ffprobe`)** or call MCP `inspect_render_qa`:
   - Confirm non-zero file size, `yuv420p` pixel format, exact target width/height (`1080x1920` or `1920x1080`), fps, duration, and audio stream presence (if audio expected).
2. **Extract Keyframes with FFmpeg**:
   - Extract start (`t=0.5s`), mid (`t=duration*0.5`), and end (`t=duration-0.5s`) PNG frames plus a 3x2 contact sheet.
3. **Inspect Frames Against QA Checklist**:
   - [ ] **No cut-off or clipped text** at any edge or Shorts UI zone (bottom `380px`, right `140px`).
   - [ ] **Typography legibility** at mobile thumbnail scale (high contrast, sufficient size).
   - [ ] **3D subject framing** (not clipped by camera near/far plane or out of view).
   - [ ] **Lighting & contrast** (subject separated from background via rim/key light).
   - [ ] **Pacing**: Visual state changes at least every 3s for Shorts.
4. **Self-Anneal Fix**: If any check fails, fix the exact CSS/3D/camera parameter in code, re-render once, and report what changed.
