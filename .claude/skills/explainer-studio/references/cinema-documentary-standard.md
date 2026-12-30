# Cinema Documentary Essay Standard (Museum-Grade HD Quality Gate)

Flat geometric triangles, circles, and basic gradients fail visual QA for philosophical, historical, or documentary scripts. Every cinematic essay must meet these five production laws:

## 1. Rich Painterly / Photoreal Visual Plates (Zero Flat Cartoon Shapes)
- Generate high-definition horizontal `16:9` (or `9:16`) painterly plates into `renders/<project>/assets/plates/` via `image-generator` (with rich chiaroscuro lighting, textured environments, natural proportions, and dark lower gradients for subtitle clarity).
- If illustration capacity is temporarily unavailable, use atmospheric WebGL/Three.js particle shaders, procedural watercolor noise textures, layered depth silhouettes, and multi-pass radial lighting — never bare unshaded polygons.

## 2. Beat Pacing (8–12s Cut Cap) & Continuous 60 fps Layering
- **Never hold a single visual frame across 30+ seconds**. Cut or morph to a dedicated new scene plate/diagram every **6–12 seconds** matched directly to the spoken script beat (wide -> medium -> macro -> abstract reveal -> payoff).
- Drive every beat through deterministic time `f(t)` at **`60 fps`** (or `30 fps` minimum for quick tests) combining varied camera choreography (alternating zoom-ins, pull-outs, horizontal/diagonal pans), `0.6s–0.9s` cross-dissolves, AND continuous foreground motion layers (drifting golden dust motes, mist wisps, rippling light shimmer, or floating embers) so every frame feels alive.

## 3. Museum Editorial Typography & Bilingual Accents
- Pair refined serif body subtitles (`#F5EFE6` warm ivory, subtle `8px` soft shadow) with muted antique gold (`#D4AF37` / `#F59E0B`) tracked uppercase section headers (`0.14em` letter-spacing) and subtle chapter thin rules.
- Reserve 1–3 keyword callouts or original script accents (e.g., `तत् त्वम् असि`) in calm editorial cards rather than noisy comic popups.

## 4. Warm Contemplative Soundscape (`-14 LUFS`, `-9 dB` Ducking)
- Avoid static continuous single-frequency sine buzzes. Layer gentle bowed/plucked harmonic fifths (`Sa–Pa–Sa`), slow LFO breathing envelopes, subtle low-pass water/wind texture, and clear melodic chime intervals on chapter transitions, ducked `-9 dB` under warm neural narration (`-14 LUFS`).

## 5. Fast HD Rendering Discipline
- Keep pre-scaled scene plates sized cleanly (`<= 1920x1080`) for `drawPlateCamera` cover-fit, encode in universal TV-range `yuv420p`, and always verify pixels via `contact_sheet.png` + `frame_mid.png` before full-length rendering.
