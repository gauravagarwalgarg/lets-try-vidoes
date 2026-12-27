# Sub-Skill: Blender 3D Cinematic Pipeline (`/studio blender`)

Generate true 3D scenes (glass, PBR materials, volumetric lighting, camera orbits) via `ahujasid/mcp-for-blender` (`blender` MCP) + `arjun988/blender-skills` + FFmpeg.

## Reference Files

- `references/motion-studio-repos.md`
- `references/3d-camera-lighting-guide.md`
- `references/cross-platform-wsl-guide.md`

## Execution Steps

1. **Verify Connection**: Check that Blender 3.0+ is open with the `mcp-for-blender` addon active (`localhost:9876`) and the `blender` MCP server is connected. On Windows + WSL2, verify Windows Blender is reachable via mirrored localhost (`~/.wslconfig`).
2. **Build Minimal Scene**: Clear default cube, set render engine (`BLENDER_EEVEE_NEXT` for fast iteration or `CYCLES` with denoiser for final), add 1 hero mesh + PBR material + 3-point/HDRI lighting + camera track-to constraint.
3. **Single Still-Frame Gate**: Render **1 single frame** (midpoint `t = 2.5s`) first. Inspect framing, material reflections, and exposure. Fix before rendering all frames.
4. **Frame Sequence Render**: Render `150` frames (`5s @ 30fps`) or `300` frames (`10s @ 30fps`) into `renders/<project>/frames/frame_%04d.png`.
5. **FFmpeg Assembly**:
   ```bash
   ffmpeg -y -framerate 30 -i renders/<project>/frames/frame_%04d.png \
     -c:v libx264 -pix_fmt yuv420p -crf 18 renders/<project>/test-5s.mp4
   ```
6. **Optional Text & Audio Overlay**: Add kinetic titles / captions in HyperFrames or FFmpeg `drawtext` and proceed to `/studio qa` and `/studio package`.
