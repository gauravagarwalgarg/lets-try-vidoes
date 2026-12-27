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

1. Run `harness_doctor` (or check installed binaries) to see what is already available on the host/WSL.
2. Map the user's answers to the **Minimal Stack Decision Matrix** in `references/motion-studio-repos.md`.
   - Default 2D motion/explainer: **HyperFrames (01) + FFmpeg (02)**.
   - Default browser 3D: **three.js (09) + FFmpeg (02)** (add **Rapier (04)** only for physics; **Postprocessing (06)** only for bloom/DoF; **Tone.js (07)** only for code-generated audio).
   - Default photoreal 3D: **Blender MCP (03) + FFmpeg (02)** (add **Blender Skills (18)** for complex modeling/rigging).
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
