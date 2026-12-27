# Stickman Style Presets

| Preset ID | Ground & Ink | Accent Palette | Caption & Audio Grammar |
|-----------|--------------|----------------|--------------------------|
| **paper-minimal** | Warm off-white `#FDFDFC` with faint 64px grid (`rgba(76,90,105,0.04)`) | Charcoal `#1E293B` ink + warm amber `#F59E0B` / coral `#EF4444` marker | Stationary rounded sans/handwritten line (`#595F5A`), quiet Foley flips, low BGM |
| **whiteboard-scribe** | Crisp board `#FEFEFC` | Pure ink `#111827` + `#2563EB` highlight | Stroke-by-stroke SVG draw-on with tracked nib; soft marker & wipe SFX |
| **amber-noir** | Deep charcoal `#0B0F17` | Warm amber `#F59E0B` rim + soft fog | Dramatic silhouette contrast, subtle bass pulse, clean white single-line captions |
| **retro-crt** | Phosphor slate `#07130F` | Terminal green `#22C55E` / `#38BDF8` scanlines | Subtle optical glow + crisp monospace callouts (verify full-size legibility) |
| **pixel-theater** | Crisp integer pixel grid | High-contrast 16-bit palette | Stepped 12–15 fps sprite/tile motion, chiptune Foley, snappy 2-line captions |

## Dual-Aspect Layout Rules
- **16:9 (`1920x1080`)**: Reserve the bottom `140px` band for centered captions; keep character feet above `y = 850`.
- **9:16 (`1080x1920`)**: Keep characters and focal props in `y: 260..1380`; keep captions in `y: 1380..1500` above the bottom `380px` Shorts UI overlay and clear of the right `140px` button rail.
