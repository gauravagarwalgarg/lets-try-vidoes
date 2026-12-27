# Sub-Skill: Visual Self-QA Loop (`/studio qa`)

Every rendered `.mp4` must be verified programmatically and visually before presenting it as complete or moving from a 10s test to a full film.

## Reference Files

- `references/3d-camera-lighting-guide.md`

## Execution Steps

1. **Run Technical Probe (`ffprobe`)** or call MCP `inspect_render_qa`:
   - Confirm non-zero file size, `yuv420p` pixel format, exact target width/height (`1080x1920` or `1920x1080`), fps, duration, and audio stream presence (`-14 LUFS` loudness when audio is included).
2. **Extract Multi-Beat Contact Sheet with FFmpeg**:
   - Sample **6–8 evenly spaced beat frames** (plus start/mid/end stills) and tile them into `qa_frames/contact_sheet.png` so the full pacing arc is visible at a glance.
3. **Inspect Frames Against QA Checklist**:
   - [ ] **No cut-off or clipped text** (`>= 14px` margin on `16:9`, and outside bottom `380px` / right `140px` Shorts UI zone on `9:16`).
   - [ ] **No accidental overlaps** between text labels or between text and 3D hero geometry.
   - [ ] **Typography legibility** at mobile thumbnail scale (high contrast, sufficient size).
   - [ ] **No static slides**: consecutive frames show real motion or progressive state changes, not identical layouts with swapped headlines.
   - [ ] **Lighting & contrast** (subject separated from background via rim/key light).
4. **Self-Anneal Fix**: If any check fails, fix the exact CSS/3D/camera parameter in code, re-render once, and report what changed.
