# Sub-Skill: Blender 3D Cinematic Pipeline (`/studio blender`)

Generate true 3D scenes (glass, PBR materials, volumetric lighting, camera orbits) via `ahujasid/mcp-for-blender` (`blender` MCP) + `arjun988/blender-skills` + FFmpeg.

## Reference Files

- `references/motion-studio-repos.md`
- `references/3d-camera-lighting-guide.md`
- `references/cross-platform-wsl-guide.md`

## Execution Steps

1. **Verify Connection & Hardware Budget**: Run `benchmark_hardware_render` first. Check if Blender (`blender --version` in WSL2/macOS or `mcp-for-blender` on `localhost:9876`) has hardware GPU acceleration (`has_cuda_gpu == true`). On CPU-only / headless Mesa hosts (~12–27s/frame), restrict Blender to **`--still-only` hero frames, YouTube thumbnails, and `<= 3s` stingers**, and route `10s–10m` continuous 3D motion to local `three.js` (`node_modules/three`).
2. **Build Minimal Smooth Scene**: Clear default cube, set `BLENDER_EEVEE_NEXT` (Blender 4.2+/5.x) or `CYCLES` with denoiser, apply `shade_smooth` on all organic/curved meshes, use soft volumetric/glass shaders rather than flat opaque solids, and constrain every key/spot light + Camera with `TRACK_TO` empties so no shot frames empty void or clips geometry.
3. **Single Still-Frame Gate (`--still-only`)**: Render **1 single frame** per beat first. Inspect actual pixels via `read_file` for framing, smoothness, contrast, and Shorts safe zones (`9:16` bottom `380px` & right `140px` clear) before launching any multi-frame sequence.
4. **Frame Sequence Render (GPU or <= 3s CPU Stinger)**: Render `<= 90` frames (`3s @ 30fps`) on CPU or full sequences on GPU into `renders/<project>/frames/frame_%04d.png`.
5. **FFmpeg Universal Assembly**:
   ```bash
   ffmpeg -y -framerate 30 -i renders/<project>/frames/frame_%04d.png \
     -vf "scale=in_range=pc:out_range=tv,format=yuv420p" \
     -c:v libx264 -pix_fmt yuv420p -color_range tv -crf 18 renders/<project>/test-5s.mp4
   ```
6. **Optional Text & Audio Overlay**: Add kinetic titles / captions in HyperFrames or FFmpeg `drawtext` and proceed to `/studio qa` and `/studio package`.
