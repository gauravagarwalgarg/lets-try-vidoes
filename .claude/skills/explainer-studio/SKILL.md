---
name: explainer-studio
description: >
  Direct and render narrated 15-90s technical explainers, isometric 2.5D builds,
  animated architecture diagrams, whiteboard draw-on videos, repository launch
  trailers, and data-driven wrapped recaps in pure deterministic code.
  Triggers on: "/explainer", "explainer video", "isometric animation",
  "animate diagram", "flowchart animation", "whiteboard animation",
  "repo launch video", "wrapped video", "narrated explainer".
tools:
  - Read
  - Write
  - Edit
  - Bash
  - Grep
  - Glob
---

# Explainer Studio Skill (`/explainer`)

> An explainer is an argument on one continuous stage, never a slide deck.
> Lock one core idea, compute timing from spoken words (~2.3 words/sec),
> and drive every pixel strictly as a deterministic function of time `t`.

## Sub-Skill Router

| Mode | Sub-Skill | Best For |
|------|-----------|----------|
| Isometric 2.5D | `sub-skills/isometric-25d.md` | Tech stacks, extruded blocks, exploded Z-layer diagrams |
| Diagram & Data | `sub-skills/diagram-data.md` | Progressive node/edge reveals, flowing packets, growing charts |
| Whiteboard Scribe | `sub-skills/whiteboard-scribe.md` | Stroke-by-stroke SVG draw-on with tracked pen nib |
| Repo Launch | `sub-skills/repo-launch.md` | 15-30s factual project launch MP4 + README GIF from repo files |
| Wrapped Batch | `sub-skills/wrapped-batch.md` | One parameterized template × data table → personalized 9:16 videos |

## Reference Files (Load On-Demand)

- `references/cinema-documentary-standard.md` **Mandatory HD quality gate** for historical, philosophical, and documentary scripts (painterly chiaroscuro plates, 2.5D Ken Burns push-ins, antique-gold editorial serif typography, and acoustic harmonic underscores).
- `references/readcheck-and-audio-qa.md` Dual-aspect (`16:9` & `9:16`) bounding-box overlap check, blank-frame variance guard, and `-14 LUFS` sidechain audio mastering.

## Core Narrative & Visual Rules

### 1. Story Arc & VO Timing Math
1. **One Core Sentence**: State the video's thesis in one sentence before writing code. Drop anything that does not serve it.
2. **Script-First Spine**:
   - **Problem (~20%)**: Name the pain in the viewer's words.
   - **Solution (~15%)**: Introduce the fix in one crisp line.
   - **How It Works (~45%)**: 1–3 concrete steps using **one consistent metaphor** (never switch analogies mid-film).
   - **Payoff / CTA (~20%)**: After-state + one clear action.
3. **Timing Budget**: Estimate `scene_seconds = (words / 2.3) + 0.4` for narration (~140 wpm); pure visual beats still need `>= 1.0s` to register.

### 2. Anti-Slide Film Rules
- **Subject-Derived Palette**: Choose light or dark ground + one accent from the subject itself. Avoid generic dark-navy + neon glow + `Step 01` corner chrome.
- **Subject Fills the Frame**: Size hero visuals to ~80% of frame width and 60–70% of height. For code/terminal panels, size monospace type arithmetically: `fontSize = min(72, 0.8 * frameWidth / (0.6 * longestLineChars))`.
- **One Continuous Stage**: Keep the primary stage (browser, engine, architecture grid) on screen across beats; zoom in, open internals, or morph elements across cuts instead of fading to disconnected layouts.
- **Few Words, Large Type**: ~6 on-screen keywords per beat beside the action; never dump paragraph subtitles on a silent film.

### 3. Deterministic Execution & Dual-Aspect QA
- Expose `window.__renderAtTime(t)` (or Remotion `useCurrentFrame()`). Never use `Math.random()`, `Date.now()`, or CSS wall-clock transitions.
- Support both `16:9` (`1920x1080`) and `9:16` (`1080x1920`) natively via safe-area padding.
- Before final delivery, tile **6–8 beat stills** into a contact sheet (`inspect_render_qa`), verify zero edge clipping or text-on-object collisions (`references/readcheck-and-audio-qa.md`), and confirm audio loudness (`-14 LUFS`).
