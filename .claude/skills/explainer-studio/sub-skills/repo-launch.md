# Sub-Skill: Factual Repo Launch Video

Create a 15–30s launch or release video directly from a software repository's own files, outputting a crisp MP4 and an optional README GIF.

## Mandatory Grounding Gate (`facts.md`)

Before designing any frame, inspect `README*`, manifest (`package.json` / `pyproject.toml`), `CHANGELOG*`, and `examples/`:
1. Write `renders/<project>/facts.md` listing every string, CLI flag, API symbol, and number allowed on screen along with its exact source file and line.
2. **Never Invent Metrics**: No fabricated star counts, speedups, or user counts. Copy real commands and code snippets verbatim (shortened cleanly without changing semantics).

## Narrative & Visual Execution

- **Choose One Spine**:
  - *Before → After* (painful legacy snippet collapses into clean new API)
  - *Watch It Work* (type real command → live terminal output arrives → 1–2 variations)
  - *What's New* (version bump → 2–3 real changes demonstrated → upgrade command)
- **Continuous Terminal/Editor Stage**: Keep one editor/terminal frame at ~80% width (`fontSize = min(72, 0.8 * W / (0.6 * maxLineChars))`). Type with a caret, stream output line-by-line, and end on a 1.5–2.0s hold showing project name + exact install command.
- **Deliverables**: `launch.mp4` (`1920x1080 @ 30fps`) + optional README GIF (`fps=12, scale=960:-1` via palettegen/paletteuse, `< 5 MB`).
