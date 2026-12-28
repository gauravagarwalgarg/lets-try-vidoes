---
name: free-ai-video-editor
description: >-
  Use this skill when editing raw local footage, trimming dead air/silence,
  overlaying B-roll and kinetic captions, or running an iterative v1 -> director
  notes -> v2 picture-perfect video editing loop locally with FFmpeg and
  programmatic renders in Antigravity or Claude.
---

# Free Local AI Video Editor & Picture-Perfect Loop

Edit raw clips, sync B-roll and captions, trim silences, and run an iterative
`v1 -> inspect -> re-edit v2` workflow completely locally with zero paid
editing subscriptions.

## Local Workspace Layout

- `raw/`   Raw talking-head clips, screen recordings, voiceovers, or music.
- `assets/b-roll/`   Contextual B-roll clips or reference stills.
- `renders/<project>/`   Project specs, `v1` draft, `qa_frames/`, `final.mp4`, and `YOUTUBE_UPLOAD_PACKAGE.md`.

## Step-by-Step Workflow

### Step 1: Inspect Environment & Raw Media
1. Run `harness_doctor` to verify `ffmpeg`, `ffprobe`, `node >= 22.19`, and optional `playwright` / `blender`.
2. If raw footage exists in `raw/`, inspect every file with `inspect_raw_media` (or `ffprobe`) to lock exact source resolution, fps, duration, and audio channels before cutting.

### Step 2: Trim Silence & Assemble Rough Cut (`v1`)
1. Remove dead air and false starts from voice/talking-head clips using `trim_silence_cut` (FFmpeg `silenceremove` / `silencedetect` threshold `-35dB`, minimum silence `0.45s`).
2. Align visual cuts, B-roll overlays, or programmatic 3D/Stickman/Isometric layers to spoken beats (`~2.3 words/sec` or exact transcript timestamps) in `renders/<project>/scene-spec.json`.
3. Render a **10-second test slice first** (`render_10s_test`) to validate typography, safe zones, and framing before processing the full timeline.

### Step 3: Picture-Perfect Visual QA Gate (Multimodal Inspection)
1. Call `inspect_render_qa` on `test-10s.mp4` (or `draft-v1.mp4`).
2. Open the generated `qa_frames/contact_sheet.png` and `qa_frames/frame_mid.png` using `read_file` to inspect the actual rendered pixels:
   - Check that **zero text is clipped**, microscopic, or overlapping characters/UI overlays.
   - Verify **cinema visual quality** (3-layer backgrounds, clothed/shaded silhouettes or painted scene plates, dynamic ECU/MCU/OTS shot cuts every 1.5-2.5s, volumetric lighting, kinetic captions).
   - Confirm `yuv420p` pixel format, `h264` codec, zero black/frozen frames (`qa_checks.black_frames == 0`), and `>= 14px` safe margins.
3. If audio is present, normalize loudness to YouTube broadcast standard (`-14 LUFS`, `-1.5 dBTP`) with `-9 dB` BGM sidechain ducking under speech.

### Step 4: Iterative Re-Editing (`v1` -> Director's Notes -> `v2`)
1. Present `v1` + 3 specific improvements (e.g., tighter 0–3s hook cut, punch-in zoom on key phrases, B-roll swap on beat 4).
2. Apply the user's director notes cleanly to `scene-spec.json` / `index.html` / FFmpeg filtergraph, re-render `final.mp4`, and re-run `inspect_render_qa`.
3. Finish by calling `generate_youtube_package` using measured `final.mp4` timestamps.
