# Motion Video Studio Plugin Rules

- Always run `harness_doctor` before assuming `ffmpeg`, `playwright`, or `blender` is installed.
- Never deliver a video without running `inspect_render_qa` and visually inspecting the generated PNG contact sheet frames.
- Never render a multi-minute film before validating a 5–10s test slice (`render_10s_test`).
- Always generate `YOUTUBE_UPLOAD_PACKAGE.md` from measured `ffprobe` duration and `scene-spec.json` chapters.
