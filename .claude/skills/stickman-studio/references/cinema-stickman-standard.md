# Cinema Narrative Stickman Standard (Cinema Quality Gate)

Bare wire stick-lines on a flat solid background fail production QA. Every
narrative stickman / comedy / thriller video must meet these six cinema laws:

---

## 1. Three-Layer Depth Composition (No Empty Stages)
Every shot must compose three distinct depth planes:
- **Far Background**: Architectural perspective, warm bokeh restaurant lights, concrete basement wall tiles, depth fog, or soft blurred silhouettes.
- **Midground Stage**: Props with volume, gradients, and cast shadows (tablecloth/wood grain, ceramic bowl + multi-strand pasta + curled steam, flickering pendant lamp casting a volumetric light cone, swinging stopwatch).
- **Foreground Framing & Lens FX**: Subtle radial vignette, soft dust motes / speedlines, chromatic aberration split on glitch beats, and subtle film grain.

## 2. Clothed, Shaded Character Silhouettes (No Raw Wire Sticks)
- Draw characters with **filled silhouette geometry** (hoodie shoulders/collar, rolled sleeves, tailored waiter vest & bow-tie, curved expressive hands) plus directional **rim highlights** matching the scene's key light.
- Give close-ups real facial acting: hooded shadow gradient over upper brow, narrowing eyelids, pupil dilation, sweat drops, and open/lip-synced mouth states.

## 3. Shot-Scale Cinematography Every 1.5–2.5 Seconds
Never hold a single static wide camera across an entire act. Cut continuously between shot scales:
- **ECU (Extreme Close-Up)**: Waiter's gloved hand setting down steaming pasta; protagonist's narrowed eyes under hood; glowing blue lips; stopwatch face.
- **MCU (Medium Close-Up)**: Dutch-tilted upper torso push-in during internal panic.
- **OTS / Two-Shot**: Over-the-shoulder restaurant standoff with background bokeh diners.
- **Rapid Montage (`0.7–1.2s` cuts)**: Swinging basement bulb, cardboard `LEVEL 1` cutout, wheelbarrow silhouettes, mirror stare.

## 4. Kinetic Word-Highlighted Captions (Not Tiny Boxes)
- Set high-impact uppercase/bold subtitles (`44–56px` on `1080x1920`) with a heavy dark outline (`8px` stroke) + soft drop shadow instead of cramped grey boxes.
- Highlight 1–2 power words per line in accent color (`#F59E0B` amber, `#38BDF8` cyan, `#EF4444` crimson).
- Keep strictly inside mobile safe zones (`x: 70..910`, `y: 1220..1460`, clear of bottom `380px` & right `140px`).

## 5. Voiceover + Soundscape Discipline
- A thriller/comedy story needs **spoken narration** (`raw/vo.mp3`, `edge-tts`, or Gemini TTS) driving exact cut points, layered over dark ambient underscore (`-9 dB` ducked under voice) and crisp Foley (`-14 LUFS` mastered).
- If no voiceover track is supplied yet, explicitly flag `audio_mode: foley_only` and offer TTS / `raw/vo.mp3` integration.

## 6. Optional Painted Plate Compositor (`assets/plates/`)
When `image-generator` (or external illustration tools) generates painted 2D/noir keyframes into `renders/<project>/assets/plates/`, composite them with deterministic 2.5D Ken Burns push-ins, volumetric light sweeps, speedlines, and kinetic word-highlighted subtitles instead of bare procedural shapes.
