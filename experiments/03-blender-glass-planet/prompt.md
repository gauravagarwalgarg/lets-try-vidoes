# Experiment 03 Prompt (Blender 5-Second Glass Planet)

> Check that Blender MCP (`blender`) is connected (or run `build_scene.py` via Blender CLI).
> 1. Render ONE still frame first (`--still-only` at `t = 1.5s`) and show it to me before rendering all 150 frames.
> 2. Once approved, render all 150 frames (`5s @ 30fps`) and assemble `test-5s.mp4` with FFmpeg (`-c:v libx264 -pix_fmt yuv420p -crf 18`).
> 3. Run `inspect_render_qa` and `generate_youtube_package` to output the full YouTube upload bundle.
