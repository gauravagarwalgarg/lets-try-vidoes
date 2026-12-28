# Portable 3D, Explainer & Stickman AI Video Harness (`GEMINI.md`)

> Workspace rule for **Google Antigravity** (App, IDE, and `agy` CLI).
> Runs 100% locally on **macOS** and **WSL2 Ubuntu** with zero paid video SaaS subscriptions.

## Customization & Skills Discovery

- Shared video & YouTube skills in `.claude/skills/` are mounted automatically via `.agents/skills.json` alongside Antigravity-native skills in `.agents/skills/`.
- Always use progressive disclosure: read a skill's `SKILL.md` (and only needed `sub-skills/` or `references/`) when triggered.

## Local Media & Output Folders

```text
raw/                  # Optional user camera clips, voiceovers, music (gitignored)
assets/b-roll/        # Optional B-roll footage or images
experiments/          # 7 starter 3D, physics, isometric, stickman, comedy templates
renders/<project>/    # Generated scene-spec.json, v1/v2 renders, qa_frames/, YOUTUBE_UPLOAD_PACKAGE.md
```

## Picture-Perfect Video Protocol (Mandatory Gates)

1. **Confirm Inputs First**: Never guess topic, duration, orientation (`9:16` vs `16:9`), or style (`3D`, `Isometric/Explainer`, `Stickman`, `Raw Footage Edit`). Ask if missing.
2. **Smallest Toolset & Environment Check**: Call `harness_doctor` and `select_toolset` before installing or rendering. On Windows + WSL2 hosts, run `python3`, `node`, `ffmpeg`, and `playwright` inside WSL2 Ubuntu.
3. **10-Second Test First (`v1`)**: Always render a 5–10s test slice (`render_10s_test`) before a full film.
4. **Multimodal Visual Self-QA (Never Skip)**:
   - Run `inspect_render_qa` to probe `ffprobe` streams (`h264`, `yuv420p`, exact resolution/fps) and generate `qa_frames/contact_sheet.png` + start/mid/end PNGs.
   - **Visually inspect the PNG frames with `read_file`** (never trust exit codes alone!). Verify zero clipped text, zero overlaps, clean contrast, and Shorts safe zones (bottom `380px` and right `140px` clear on `9:16`).
   - If the renderer fell back to the FFmpeg animatic preview because `playwright` or `blender` is missing, tell the user explicitly instead of claiming a final 3D render.
5. **Iterative Director Re-Edit (`v1` -> `v2`)**: Tighten cuts, fix any visual defect once, mix voice/BGM (`-9 dB` ducking, `-14 LUFS` `loudnorm`), and re-verify `qa_frames/contact_sheet.png`.
6. **Complete YouTube Package**: Run `generate_youtube_package` using measured `ffprobe` duration and `0:00` chapters from `scene-spec.json`.
