# Sub-Skill: Browser 3D Motion Engine (`/studio threejs`)

Build deterministic 3D scenes, physics simulations, postprocessing film looks, and programmatic audio using `three.js` (`@react-three/fiber` optional), `Rapier`, `Postprocessing`, `GSAP`, and `Tone.js`, then encode crisp frames to `.mp4` with FFmpeg.

## Reference Files

- `references/3d-camera-lighting-guide.md`
- `references/motion-studio-repos.md`

## Engineering Rules

1. **Deterministic Time Hook**: Expose `window.__renderAtTime(tSeconds)` on the page so a headless browser (Playwright/Puppeteer) or HyperFrames can step through exact timestamps `t = i / fps` without real-time frame drops.
2. **Physics Stepping (Rapier)**: When using `@dimforge/rapier3d-compat`, step the physics world deterministically with fixed `dt = 1 / 60` inside `__renderAtTime` (reset & replay or cache transforms for reproducible scrubbing).
3. **Film Look (Postprocessing)**: Add subtle UnrealBloom + Vignette (`pmndrs/postprocessing`) sparingly; verify text overlays sit in a crisp DOM/Canvas HUD layer *after* bloom so typography stays razor-sharp.
4. **Audio in Code (Tone.js)**: Render synths/risers/impacts via `Tone.Offline` to a `.wav` buffer and mix into the `.mp4` with FFmpeg (`-af loudnorm=I=-14:TP=-1.5:LRA=11`).
5. **Headless WebGL on WSL2/Linux**: Pass `--use-gl=angle --use-angle=swiftshader` (or Vulkan/WSLg GPU) when launching headless Chromium.
