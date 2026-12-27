# Cross-Platform Optimization Guide (macOS, Linux, Windows via WSL2 Ubuntu)

This harness runs cleanly on **macOS**, **native Linux**, and **Windows via WSL2 Ubuntu**, for both **Claude Code CLI** and **Claude Desktop**.

---

## 1. Platform Matrix & Optimal Layout

| Platform | Where Repo Lives | Where Claude Code Runs | Where Claude Desktop Runs | Blender + GPU Strategy |
|----------|-----------------|------------------------|---------------------------|-----------------------|
| **macOS (Apple Silicon)** | `~/Projects/lets-try-vidoes` | Native Terminal (`claude`) | Native macOS app | Native macOS Blender (`Metal` GPU) + `uvx mcp-for-blender` |
| **Linux (Ubuntu/Fedora)** | `~/Projects/lets-try-vidoes` | Native Terminal (`claude`) | Unofficial / CLI-first | Native Linux Blender (`CUDA`/`Vulkan`) + `uvx mcp-for-blender` |
| **Windows + WSL2 Ubuntu (Recommended on PC)** | Inside WSL filesystem (`~/Projects/lets-try-vidoes`, **NOT** `/mnt/c/...`) | Inside WSL Ubuntu (`claude`) | Native Windows GUI app (`%APPDATA%\Claude\claude_desktop_config.json`) | **Split Bridge**: Repo, Node, FFmpeg & MCP harness run in WSL2 Ubuntu; Blender runs on **Windows** for full DirectX/CUDA GPU speed, bridged on `localhost:9876` |

---

## 2. Why Windows + WSL2 Ubuntu Needs Special Care

1. **Filesystem Performance**: Keep the repo and `renders/` inside the WSL2 ext4 filesystem (`~/Projects/...`), NOT `/mnt/c/...`. Node/HyperFrames/Remotion `node_modules` builds are **5–10x faster** on ext4 than over the 9P `/mnt/c` mount.
2. **Claude Desktop runs on Windows, Tools run in WSL2**:
   - Claude Desktop spawns MCP servers using Windows processes.
   - `harness/config_generator.py --target wsl` automatically writes `claude_desktop_config.json` entries using:
     ```json
     {
       "command": "wsl.exe",
       "args": ["-d", "Ubuntu-26.04", "--", "python3", "/home/<user>/Projects/lets-try-vidoes/harness/mcp_motion_harness.py"]
     }
     ```
   - This lets **Windows Claude Desktop** seamlessly invoke **WSL Ubuntu** Node 22+, FFmpeg, Python, and file renders!
3. **Windows GPU Blender ↔ WSL2 Bridge**:
   - Running Blender inside WSL2 often lacks full GPU Cycles/EEVEE hardware acceleration unless WSLg/CUDA is tuned.
   - Better pattern: Install **Blender 4.x on Windows** (full NVIDIA/AMD GPU), enable the `mcp-for-blender` addon on port `9876`, and connect from WSL2 using Windows host IP (or `localhost` when WSL2 `networkingMode=mirrored` is enabled in `%USERPROFILE%\.wslconfig`).
   - Add to `%USERPROFILE%\.wslconfig` on Windows 11 for zero-friction localhost bridging:
     ```ini
     [wsl2]
     networkingMode=mirrored
     ```
4. **Headless Chromium in WSL2 (for HyperFrames / Three.js / Remotion)**:
   - Install shared libraries once in Ubuntu WSL2:
     ```bash
     sudo apt update && sudo apt install -y ffmpeg libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libxkbcommon0 libxcomposite1 libxdamage1 libxfixes3 libxrandr2 libgbm1 libasound2t64
     ```
   - For WebGL inside headless Chromium on WSL2/Linux without a physical display, launch Chromium with `--use-gl=angle --use-angle=swiftshader` (CPU fallback) or `--use-angle=vulkan` / D3D12 WSLg GPU.

---

## 3. Claude Code vs. Claude Desktop Optimization

- **Claude Code CLI**:
  - Automatically reads `CLAUDE.md`, `.mcp.json`, and `.claude/skills/` when started inside the repo root (`claude --model opus`).
  - Use `/model` to select Opus 5.6 (or `claude --model opus`) and `/status` to confirm.
- **Claude Desktop**:
  - Reads MCP servers from `claude_desktop_config.json`.
  - Run `python3 harness/package_desktop_skills.py` to export `.zip` skill bundles into `dist/desktop-skills/`, then upload them in **Claude Desktop → Settings → Capabilities → Skills** (or paste `CLAUDE.md` into a **Claude Desktop Project**).
  - Use the `motion-studio-harness` MCP tools (`harness_doctor`, `select_toolset`, `scaffold_experiment`, `render_10s_test`, `inspect_render_qa`, `generate_youtube_package`) to run the entire pipeline from inside Claude Desktop chat!
