# First-Principles 3D Camera, Lighting & Typography Guide

## 1. Frame Geometry & Safe Zones

Never place key 3D geometry or kinetic captions near screen edges where platform UI covers them.

### YouTube Shorts / Reels (`9:16` `1080x1920`)
- **Top margin**: reserve `140px` (status bar / Shorts header).
- **Bottom margin**: reserve `380px` (channel handle, title, description, audio pill).
- **Right margin**: reserve `140px` (like, dislike, comment, share, remix stack).
- **Safe center canvas**: `x: 60..920`, `y: 180..1500` (`860x1320`).
- **Minimum font size**: `56px` for body captions, `84px–110px` for 1–3 word hooks.

### YouTube Long-Form (`16:9` `1920x1080` or `3840x2160`)
- **Title-safe margin**: 5% inset (`x: 96..1824`, `y: 54..1026`).
- **End screen zone (final 20s)**: keep lower-center and upper-right/left pockets uncluttered for 16:9 video cards and circular subscribe button.
- **Minimum font size**: `44px` for lower-thirds, `72px+` for hero callouts.

---

## 2. Deterministic Time Function (`f(t)`)

Every visual property should be a pure function of normalized progress `u = clamp((t - t0) / duration, 0, 1)` rather than frame-dependent increments (`pos += speed` breaks when FPS changes or frames drop!).

- **Position / Camera**: `pos(t) = lerp(start, end, easeOutCubic(u))`
- **Camera Orbit**: `x = R * cos(theta0 + omega * t)`, `z = R * sin(theta0 + omega * t)`
- **Spring / Overshoot**: damped harmonic `1 - exp(-zeta * t) * cos(omega * t)`
- **Cut Cadence**:
  - Shorts (`9:16`): visual state change or camera angle shift **every 2–3 seconds**.
  - Long-form (`16:9`): pattern interrupt **every 30–60 seconds** (camera cut, B-roll 3D inset, stat pop).

---

## 3. Three-Point Lighting Baseline (Three.js & Blender)

Avoid flat ambient lighting. Start every 3D scene with:
1. **Key Light**: Warm/neutral directional or area light (`45°` azimuth, `35°` elevation, casts soft shadows).
2. **Fill Light**: Cool/soft light on opposite side at `30%–40%` key intensity to preserve shadow detail.
3. **Rim / Back Light**: High-contrast edge light (`1.2x` intensity) behind subject to separate dark objects from dark backgrounds.
4. **Environment / IBL**: Subtle HDRI or procedural hemisphere gradient (`sky #1e293b`, `ground #020617`) for realistic metallic/glass reflections.

---

## 4. Visual Contrast & Readability

- Background behind white typography should have luminance `< 0.25` (or add a soft dark gradient scrim `rgba(2, 6, 23, 0.72)`).
- Use `3px–5px` crisp drop shadow or stroke on kinetic overlays so text remains legible at `168x94px` mobile preview thumbnails.
- Limit simultaneous moving text groups to **1 primary focal line** per beat.

---

## 5. Audio Sync & FFmpeg Encoding Baseline

- **Video Codec**: `libx264`, `-pix_fmt yuv420p` (universal playback on QuickTime, Windows, Chrome, YouTube), `-crf 18`, `-preset medium`.
- **Frame Rate**: `30 fps` for fast 10s tests; `60 fps` for final smooth 3D camera pans.
- **Audio**: `aac` `192k` `48000 Hz` stereo; normalize loudness to `-14 LUFS` (`loudnorm=I=-14:TP=-1.5:LRA=11`) for YouTube.
- **Shorts Loop Rule**: If generating a loopable Short, match `camera(t=0)` and `camera(t=T)` position, angle, and ambient audio tail so frame `N` transitions invisibly back to frame `0`.
