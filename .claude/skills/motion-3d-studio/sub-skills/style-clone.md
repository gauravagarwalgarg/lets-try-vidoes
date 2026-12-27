# Sub-Skill: Reference Style Cloner (`/studio style`)

Analyze any reference video the user likes, distill its visual grammar into `STYLE.md` (without copying footage, music, or text), and recreate a fresh 10–15s video in that style.

## Inputs Required

- **Reference Video Path**: Local `.mp4` / `.mov` path
- **New Topic**: Subject for the original video

## Execution Steps

1. **Probe & Sample Reference**: Use FFmpeg / `inspect_render_qa` to extract `ffprobe` specs (fps, resolution, duration) and 5–8 evenly spaced frames + scene-change timestamps.
2. **Author `renders/<project>/STYLE.md`**: Document purely structural attributes:
   - Average shot length (ASL) & cut rhythm
   - Typography hierarchy (font weight, case, stroke/pill style, screen position)
   - Color palette (hex approximations for background, primary, accent)
   - Camera motion grammar (push-in, whip pan, orbit, static locked)
   - Transitions & audio pacing (whoosh/riser beats)
3. **Strict Originality Gate**: Do NOT reuse any audio, footage, brand marks, or verbatim copy from the reference.
4. **Build 15s Original Video**: Map `STYLE.md` into `scene-spec.json` and render a 15s test via `/studio test-10s`.
5. **Side-by-Side Frame Comparison**: Compare 3 frames against the reference's visual rhythm/contrast, fix the single biggest visual gap once, and re-render.
