# Sub-Skill: Minimal Toolset Selector (`/studio toolset`)

Select the smallest set of Motion Studio repositories required for the user's video before installing anything.

## Inputs Required

1. **Video Goal / Format**: Promo, Explainer, 3D Film, Physics Sim, Math Explainer, or Repurpose/Cut
2. **Aspect Ratio & Duration**: `9:16` Shorts (`1080x1920`, 10–60s) vs `16:9` Wide (`1920x1080`, 1–15m)
3. **Dimension**: `2D Motion` vs `Browser 3D (WebGL)` vs `Photoreal / Mesh 3D (Blender)`
4. **Special Needs**: Rigid-body physics? Programmatic audio/SFX? Math equations?

## Reference Files

- `references/motion-studio-repos.md`

## Execution Steps

1. Run `harness_doctor` and `benchmark_hardware_render` to inspect CPU cores, RAM, CUDA/GPU availability, local `node_modules/three`, and Blender before choosing a render engine.
2. Map the user's answers to the **Hardware-Aware Stack Decision Matrix**:
   - **2D Motion / Documentary Essay**: **HyperFrames (01) + FFmpeg (02)**.
   - **Animated Browser 3D (`10s–10m+` Long-Form or Shorts, esp. CPU-only / `<= 4 GiB` WSL2 hosts)**: **three.js (local `node_modules/three` served over same-origin HTTP) + FFmpeg (02)** (~`0.25s–0.45s/frame` via SwiftShader with `<= 2` Playwright workers). Add **Rapier (04)** only for rigid-body physics; **Postprocessing (06)** only for bloom/DoF; **Tone.js (07)** only for code-generated audio.
   - **Blender 5.x (CPU Headless / GPU)**: On hosts without a discrete CUDA/Metal GPU (`has_cuda_gpu == false`), Blender EEVEE/Cycles CPU averages `~12–27s/frame`. Scope headless CPU Blender strictly to **hero still frames, YouTube thumbnails, 3D prop stills, and `<= 3s` title stingers** unless GPU rendering (native GPU or Windows bridge) is active.
3. Flag any license constraints (`LYGIA` non-commercial, `Remotion` company tier, `Theatre.js` AGPL studio + quiet since Aug 2024, `GSAP` standard no-charge terms).
4. Check install commands against the upstream repo's README before executing, and ask user permission before running any remote installer script.

## Output Template

```markdown
## Selected Toolset

- **Primary Engine**: [e.g., three.js + FFmpeg]
- **Optional Add-ons**: [e.g., Rapier WASM]
- **Skipped (Not Needed Yet)**: [List]
- **License Notes**: [Any commercial/AGPL caveats]
- **Missing Host Prerequisites**: [From harness_doctor]
- **Next Command**: Proceed to `/studio spec` or `/studio test-10s`.
```
