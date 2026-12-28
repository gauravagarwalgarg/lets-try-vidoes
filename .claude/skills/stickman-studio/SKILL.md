---
name: stickman-studio
description: >
  Direct and render character-driven 2D stickman and whiteboard animated MP4
  videos for explainers, short stories, and faceless YouTube channels across
  hand-drawn paper, dark noir, retro CRT, and pixel-theater styles in native
  16:9 and 9:16.
  Triggers on: "/stickman", "stickman video", "stick figure animation",
  "faceless stickman", "hand drawn explainer", "character explainer",
  "stickman story".
tools:
  - Read
  - Write
  - Edit
  - Bash
  - Grep
  - Glob
---

# Stickman Studio Skill (`/stickman`)

> Scale character-driven explainers and faceless stories using deterministic
> layered canvas/SVG animation (Code Engine) or storyboarded clip prompts
> (Model Engine) with synchronized captions and SFX.

## Two Production Engines

| Engine | Best For | How It Works |
|--------|----------|--------------|
| **Code Engine (Default)** | Faceless explainers, tutorials, whiteboards, `$0` API cost | Renders layered vector/canvas stick figures, props, and stroke-drawn diagrams frame-by-frame to local MP4 via FFmpeg. |
| **Model Engine (Optional)** | Cinematic lighting, fluid dynamic camera motion | Outputs locked character/style storyboard prompts for external video models, then stitches, captions, and mixes audio locally. |

## Reference Files (Load On-Demand)

- `references/cinema-stickman-standard.md` **Mandatory quality bar** (3-layer depth, clothed cel-shaded silhouettes, 1.5-2.5s ECU/MCU/OTS camera cuts, volumetric lighting, kinetic word-highlighted captions, painted-plate compositing).
- `references/character-acting-guide.md` Slender proportions, exaggerated readable expressions, prop contact, stationary planted feet, and word-onset cue alignment.
- `references/style-presets.md` Curated visual presets (Warm Paper Hand-Drawn, Dark Noir, Retro CRT, Pixel Theater, Whiteboard Scribe) with colors, typography, and caption rules.

## Visual Quality Reject Gates (Auto-Fail If Triggered)

Reject and rebuild `v1` before showing final delivery if ANY of these appear in `qa_frames/contact_sheet.png`:
- **Bare wire sticks on flat background**: Characters lack clothed torso/hoodie silhouettes, rim light, or 3-layer depth backgrounds.
- **Frozen single-camera framing**: Consecutive frames share identical wide camera distance (`> 2.5s` without an ECU/MCU cut, dolly push-in, or dynamic prop action).
- **Cramped box captions or clipping**: Captions spill outside container bounds or overlap the bottom `380px` / right `140px` Shorts UI zones.

## Workflow (Dual-Format `16:9` & `9:16`)

1. **Clarify Inputs**: Topic/script, target length, orientation (`16:9` landscape vs `9:16` portrait), style preset, and narration/caption preference.
2. **Script & Word-Onset Timing**: Write spoken-word lines (`~2.3 words/sec`). Map visual reveals and prop actions directly to **spoken word boundaries** (never arbitrary rapid bursts before the narrator says the concept).
3. **Character & Prop Separation**: Keep characters, hands, and story props as independent drawable layers so characters can act, lean, point, or hold objects without redrawing the whole frame.
4. **10-Second Preview Gate**: Render a 10s sample (`render_10s_test`), generate a multi-beat contact sheet (`inspect_render_qa`), check proportions, contact points, and mobile safe-zone captions before rendering the full cut.
5. **YouTube Package**: Generate `YOUTUBE_UPLOAD_PACKAGE.md` (`generate_youtube_package`) with matching chapters and thumbnail brief.
