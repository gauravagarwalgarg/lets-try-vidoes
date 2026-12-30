# Sample Prompts (Antigravity, Claude Code & Claude Desktop)

Copy and paste any prompt below to run the full hardware-aware **Three.js + Blender + FFmpeg + YouTube** pipeline from a script, reference video, or simple idea.

> **Hardware Note**: Always let the agent run `harness_doctor` and `benchmark_hardware_render` first. On CPU-only / `<= 4 GiB` WSL2 systems, continuous `10s–10m` 3D animations automatically route to local `Three.js` (`node_modules/three`, `2` memory-safe workers) while `Blender 5.x` (`--still-only`) renders hero thumbnails, key props, or `<= 3s` stingers.

---

## 1. Full 10-Minute 3D Sketch Comedy From Repo Script (`16:9` Three.js)

Use this prompt directly with the included 10-minute comedy screenplay [`docs/SAMPLE_COMEDY_SCRIPT_10MIN.md`](./SAMPLE_COMEDY_SCRIPT_10MIN.md):

```text
Follow GEMINI.md, AGENTS.md, and .claude/skills/motion-3d-studio/SKILL.md using @docs/SAMPLE_COMEDY_SCRIPT_10MIN.md:

1. Check environment & hardware first: run `harness_doctor` and `benchmark_hardware_render`. Use local Three.js (`/node_modules/three/build/three.module.js`) for continuous 16:9 3D animation and reserve Blender (`--still-only`) for the 1920x1080 YouTube thumbnail if desired.
2. Compile `@docs/SAMPLE_COMEDY_SCRIPT_10MIN.md` into `renders/splitwise-court-martial/` via `compile_script_to_scene(project_name="splitwise-court-martial", script_path="docs/SAMPLE_COMEDY_SCRIPT_10MIN.md", style="3d", aspect_ratio="16:9")`.
3. Synthesize distinct multi-voice neural narration (`edge-tts`) + ducked SFX/score (`-14 LUFS`, exact timestamps in `vo_tracks/cues.json`), then upgrade `renders/splitwise-court-martial/index.html` into a multi-set Three.js 3D conversation stage with speaker-driven camera cuts, animated jaws/brows/gestures, props from the script, and crisp 16:9 safe-zone subtitles.
4. Render the mandatory 10s hook test (`render_10s_test`) + 6-act contact sheet, open `qa_frames/contact_sheet.png` and `qa_frames/frame_mid.png` with `read_file` to inspect actual pixels (framing, lighting, character occlusion, safe zones), and fix any defect once before launching the full 10:00 render (`render_full_video`, memory-safe workers).
5. Run `inspect_render_qa("splitwise-court-martial", "final.mp4")`, re-inspect final PNGs, and call `generate_youtube_package("splitwise-court-martial", "final.mp4")`.
```

---

## 2. Any Attached `script.md` -> End-to-End 3D Video (`9:16` Shorts or `16:9`)

Attach any local `script.md` (see [`script.example.md`](../script.example.md)) and paste:

```text
Compile my attached script using `compile_script_to_scene(project_name="my-story", script_markdown=..., style="3d")`:
- Run `harness_doctor`, `benchmark_hardware_render`, and `select_toolset` first so we pick the right engine (`Three.js` for 10s-10m 3D motion, `Blender --still-only` for thumbnails/stingers).
- Generate synced voiceover cues (`vo_tracks/cues.json`) and audio master (`-14 LUFS`) BEFORE finalizing camera choreography so every camera cut, facial expression, and gesture snaps to spoken lines.
- Render `test-10s.mp4`, inspect `qa_frames/contact_sheet.png` and `qa_frames/frame_mid.png` visually via `read_file`, list 3 v2 visual/pacing upgrades, apply them, render `final.mp4`, and build `YOUTUBE_UPLOAD_PACKAGE.md`.
```

---

## 3. Competitor YouTube Teardown -> New 3D Video Script & Render

Uses `fetch_youtube_transcript` from the YouTube skill before writing and rendering:

```text
1. Call `fetch_youtube_transcript` on [PASTE_YOUTUBE_URL_OR_ID] to study its hook pacing, open loops, and beat shifts (never copy assets or wording).
2. Using `.claude/skills/youtube` + `motion-3d-studio`, write an original high-retention script about "[YOUR_TOPIC]" saved to `renders/topic-3d/script.md` with explicit timestamps, `[Visual]` camera beats, `[SFX]` markers, and speaker dialogue.
3. Run `compile_script_to_scene(project_name="topic-3d", script_path="renders/topic-3d/script.md", style="3d")`, verify a 10s test + QA frames first, polish v2, render `final.mp4`, and generate `YOUTUBE_UPLOAD_PACKAGE.md`.
```

---

## 4. Blender 5.x Hero 3D Still + Three.js Hybrid Workflow

Best when you want photoreal/cycles lighting on the thumbnail/intro card and fast 30fps Three.js across the full runtime:

```text
Run `benchmark_hardware_render` first.
1. Use Blender (`blender -b -P ... -- --still-only`) ONLY to render a clean 1920x1080 hero thumbnail (`thumb.png`) and a <=3s metallic logo/title stinger (`stinger.mp4`).
2. Render the main 2-5 minute animated 3D story in local `Three.js` (`node_modules/three`, 2 Playwright workers) composited onto `<canvas id="stage">` with `vo_tracks/cues.json` camera cuts.
3. Concatenate `stinger.mp4` + main render via FFmpeg (`yuv420p`, `-14 LUFS`), inspect `qa_frames/contact_sheet.png` via `read_file`, and output `YOUTUBE_UPLOAD_PACKAGE.md`.
```

---

## 5. Raw Local Camera Footage (`raw/`) -> Edited Video

```text
Follow `.agents/skills/free-ai-video-editor/SKILL.md`:
1. Call `inspect_raw_media("raw")` and `harness_doctor`.
2. Trim silence / dead air (`trim_silence_cut`) and assemble captions + B-roll overlays inside safe zones (`9:16` bottom 380px / right 140px clear).
3. Render v1 (`test-10s.mp4`), visually inspect `qa_frames/contact_sheet.png` with `read_file`, propose 3 director edits for v2, finalize `final.mp4` at `-14 LUFS`, and generate `YOUTUBE_UPLOAD_PACKAGE.md`.
```
