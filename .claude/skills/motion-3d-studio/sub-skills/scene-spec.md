# Sub-Skill: Deterministic 3D Scene Spec (`/studio spec`)

Convert a simple video idea or a `/youtube script` retention script into a deterministic, time-indexed `scene-spec.json` that both the render engine and the YouTube metadata generator consume as the single source of truth.

## Inputs Required

- **Topic & Hook Line**: From user or `/youtube script` / `/youtube shorts`
- **Toolset**: From `/studio toolset`
- **Target Duration & Resolution**: Default `10s` test at `1080x1920` (vertical) or `1920x1080` (wide), `30` or `60` fps

## Reference Files

- `references/3d-camera-lighting-guide.md`
- `../../youtube/references/retention-scripting-guide.md`

## Execution Steps

1. Break the video into **beats / chapters** (`0:00` hook, core visual beats, payoff/loop end). Ensure visual state changes at least every **2–3 seconds** for Shorts or **15–30 seconds** for long-form.
2. Assign exact **safe-zone typography** (`max 6–8 words per beat`, high-contrast scrim, mobile legibility).
3. Define **3D camera trajectory** as `pos(t)` / `lookAt(t)` and **three-point lighting** parameters.
4. Define **audio / SFX cues** and **YouTube metadata anchors** (target keyword, chapter labels, thumbnail frame timestamp).
5. Write `renders/<project>/scene-spec.json`.

## `scene-spec.json` Schema

```json
{
  "project": "glass-cube-hook",
  "title": "Why Code Beats Blurry AI Video",
  "target_keyword": "ai 3d video generation",
  "toolset": ["three.js", "ffmpeg"],
  "format": {
    "aspect_ratio": "9:16",
    "width": 1080,
    "height": 1920,
    "fps": 30,
    "test_duration_sec": 10,
    "full_duration_sec": 30
  },
  "style": {
    "palette": ["#020617", "#38BDF8", "#F8FAFC", "#F59E0B"],
    "font_family": "Inter, system-ui, sans-serif",
    "loop_seamless": true
  },
  "scenes": [
    {
      "id": "hook",
      "chapter_label": "The Blurry AI Problem",
      "start_sec": 0.0,
      "end_sec": 3.0,
      "overlay_text": "STOP USING BLURRY AI VIDEO",
      "narration": "Stop shipping blurry diffusion clips.",
      "camera": { "type": "dolly_in", "from": [0, 1.5, 6], "to": [0, 1.0, 3.6], "look_at": [0, 0, 0] },
      "3d_action": "Glass cube shatters or morphs into crisp wireframe grid",
      "audio_cue": "sub_bass_impact_0s"
    }
  ]
}
```
