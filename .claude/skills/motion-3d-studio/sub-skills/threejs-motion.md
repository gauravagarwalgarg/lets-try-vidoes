# Sub-Skill: Browser 3D Motion Engine (`/studio threejs`)

Build deterministic 3D scenes, physics simulations, postprocessing film looks, and programmatic audio using `three.js` (`@react-three/fiber` optional), `Rapier`, `Postprocessing`, `GSAP`, and `Tone.js`, then encode crisp frames to `.mp4` with FFmpeg.

## Reference Files

- `references/3d-camera-lighting-guide.md`
- `references/motion-studio-repos.md`

## Engineering Rules

1. **Offline Local Import (`node_modules/three`)**: Never depend on external CDN scripts during headless rendering. Import Three.js via same-origin HTTP `/node_modules/three/build/three.module.js` (`mcp_motion_harness.py` serves `REPO_ROOT` fallback automatically).
2. **Deterministic Time Hook (`window.__renderAtTime(tSeconds)`)**: Expose `window.__renderAtTime(tSeconds)` driven strictly by `tSeconds` and `vo_tracks/cues.json` audio beat timestamps (zero `Math.random()` or `Date.now()`). Set `window.__SCENE_READY = true` once fonts, JSON cues, or textures finish loading.
3. **Dual-Canvas `#stage` Compositor**: Render Three.js onto an offscreen `WebGLRenderer({ preserveDrawingBuffer: true })` canvas, composite it onto `<canvas id="stage">` via `ctx2d.drawImage(glCanvas, 0, 0)`, then draw sharp safe-zone subtitles and HUD telemetry on `#stage` (`canvas#stage.toDataURL('image/jpeg', 0.94)` captures `~10x` faster than full DOM screenshots).
4. **Physics Stepping (Rapier)**: When using `@dimforge/rapier3d-compat`, step the physics world deterministically with fixed `dt = 1 / 60` inside `__renderAtTime` (reset & replay or cache transforms for reproducible scrubbing).
5. **Memory-Safe WSL2 Workers**: On hosts with `<= 4 GiB` RAM, cap headless Chromium workers to `2` with `--use-gl=angle --use-angle=swiftshader --disable-dev-shm-usage` so long-form `2m–10m` captures never trigger OOM kills.
