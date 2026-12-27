# Cross-Platform Optimization (macOS, Linux, Windows via WSL2 Ubuntu)

This harness is designed to be **cloned once and run anywhere**: macOS (Apple Silicon / Intel), native Linux, or Windows PCs running **WSL2 Ubuntu**.

---

## Windows + WSL2 Ubuntu + Claude Desktop Architecture

On Windows, **Claude Desktop** is a native Windows GUI app, while Node 22+, FFmpeg, Python, and Chromium headless renders run fastest inside **WSL2 Ubuntu's ext4 filesystem**. Meanwhile, **Blender** gets maximum GPU acceleration when running natively on Windows.

```mermaid
flowchart LR
    subgraph Win["Windows Host"]
        CD["Claude Desktop GUI\n(%APPDATA%/Claude/claude_desktop_config.json)"]
        BlenderWin["Blender 4.x Native\n(CUDA / DirectX GPU)\nmcp-for-blender :9876"]
    end

    subgraph WSL["WSL2 Ubuntu (ext4: ~/Projects/lets-try-vidoes)"]
        CC["Claude Code CLI\n(claude --model opus)"]
        MCP["harness/mcp_motion_harness.py\n(Launched via wsl.exe)"]
        Node["Node 22.19+ / HyperFrames / Three.js"]
        FF["FFmpeg + FFprobe"]
        Renders["renders/<project>/test-10s.mp4"]
    end

    CD -->|"wsl.exe -d Ubuntu-26.04 -- python3 ..."| MCP
    CD -->|"uvx mcp-for-blender"| BlenderWin
    CC --> MCP
    MCP --> Node & FF --> Renders
    MCP -.->|"Mirrored localhost:9876 (.wslconfig)"| BlenderWin
```

---

## Platform Setup Commands

### 1. Windows + WSL2 Ubuntu (Recommended PC Setup)

1. **Keep the repo inside WSL2 ext4** (`~/Projects/lets-try-vidoes`), never under `/mnt/c/...` (avoids 5–10x slower `npm install`).
2. **Install core tools inside Ubuntu WSL2**:
   ```bash
   sudo apt update && sudo apt install -y ffmpeg python3 git curl
   # Install Node 22.19+ (via nvm)
   curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.1/install.sh | bash
   nvm install 22 && nvm use 22
   # Optional: Headless Chromium libs for HyperFrames / Three.js capture
   sudo apt install -y libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libxkbcommon0 libxcomposite1 libxdamage1 libxfixes3 libxrandr2 libgbm1 libasound2t64
   ```
3. **Enable Mirrored Networking** (for Windows Blender GPU ↔ WSL2 bridge) in `%USERPROFILE%\.wslconfig`:
   ```ini
   [wsl2]
   networkingMode=mirrored
   ```
4. **Run the single bash bootstrapper right inside WSL2 Ubuntu** (no PowerShell required):
   ```bash
   bash scripts/bootstrap.sh --link-global --write-desktop
   ```
   This automatically finds Windows `%APPDATA%\Claude\claude_desktop_config.json` from inside WSL2, backs it up, and wires Claude Desktop to launch `mcp_motion_harness.py` via `wsl.exe`. *(PowerShell `.\scripts\bootstrap.ps1 -WriteDesktop` also remains available if you prefer.)*

### 2. macOS (Apple Silicon / Intel)

1. **Install core tools**:
   ```bash
   brew install ffmpeg node python uv
   ```
2. **Bootstrap skills & Claude Desktop config**:
   ```bash
   bash scripts/bootstrap.sh --link-global --write-desktop
   ```
   Add `--with-blender` if using Blender MCP.

### 3. Native Linux (Ubuntu / Debian)

```bash
sudo apt update && sudo apt install -y ffmpeg python3 git curl
bash scripts/bootstrap.sh --link-global
```

---

## Loading Skills in Claude Code vs. Claude Desktop

| Client | How Skills Load | How Tools Execute |
|--------|----------------|-------------------|
| **Claude Code CLI** | Automatically reads `CLAUDE.md` + `.claude/skills/*` in repo root | Built-in `Bash` + `.mcp.json` (`motion-studio-harness`) |
| **Claude Desktop** | Upload generated zips from `dist/desktop-skills/*.zip` in **Settings → Capabilities → Skills** | Calls `motion-studio-harness` MCP tools (`harness_doctor`, `scaffold_experiment`, `render_10s_test`, `inspect_render_qa`, `generate_youtube_package`) |
