# Cross-Platform Optimization (macOS & WSL2 Ubuntu Pure Bash)

This harness is optimized for **macOS** (Apple Silicon / Intel), **native Linux**, and **WSL2 Ubuntu** configured entirely from **bash**.

---

## macOS & WSL2 Ubuntu Architecture

```mermaid
flowchart LR
    subgraph Mac["macOS Host"]
        CDMac["Claude Desktop (macOS)\n~/Library/Application Support/Claude/"]
        CCMac["Claude Code CLI\n(Native Terminal + Metal Blender)"]
    end

    subgraph WinWSL["Windows Host + WSL2 Ubuntu"]
        CDWin["Claude Desktop GUI\n(%APPDATA%/Claude/claude_desktop_config.json)"]
        BlenderWin["Optional: Blender 4.x GPU\n(localhost:9876 mirrored)"]
        subgraph WSL["WSL2 Ubuntu (ext4: ~/Projects/lets-try-vidoes)"]
            CCWsl["Claude Code CLI\n(claude --model opus)"]
            MCP["harness/mcp_motion_harness.py\n(Launched via wsl.exe)"]
            Tools["Node 22.19+ · FFmpeg · Python3"]
            Renders["renders/<project>/test-10s.mp4"]
        end
    end

    CDWin -->|"wsl.exe -d Ubuntu-26.04 -- python3 ..."| MCP
    CCWsl --> MCP
    MCP --> Tools --> Renders
    MCP -.->|"Mirrored localhost:9876"| BlenderWin
```

---

## Setup Commands

### 1. macOS (Apple Silicon / Intel)

```bash
brew install ffmpeg node python uv
git clone <your-repo-url> && cd lets-try-vidoes
bash scripts/bootstrap.sh --link-global --write-desktop
python3 harness/validate_claude_setup.py
```

- `bootstrap.sh` resolves your absolute `python3` binary (so macOS GUI launchd PATH limits never affect Claude Desktop) and writes `~/Library/Application Support/Claude/claude_desktop_config.json`.

### 2. WSL2 Ubuntu (Recommended PC Setup)

1. **Clone inside the WSL2 ext4 filesystem** (`~/Projects/lets-try-vidoes`), not `/mnt/c/...` (5–10x faster `npm` and render I/O).
2. **Install core tools inside Ubuntu WSL2**:
   ```bash
   sudo apt update && sudo apt install -y ffmpeg python3 git curl
   # Install Node 22.19+ (via nvm)
   curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.1/install.sh | bash
   nvm install 22 && nvm use 22
   # Optional: Headless Chromium shared libs for browser 3D / Playwright capture
   sudo apt install -y libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libxkbcommon0 libxcomposite1 libxdamage1 libxfixes3 libxrandr2 libgbm1 libasound2t64
   ```
3. **Run the single bash bootstrapper right inside WSL2 Ubuntu**:
   ```bash
   bash scripts/bootstrap.sh --link-global --write-desktop --write-antigravity
   python3 harness/validate_claude_setup.py
   ```
   - Automatically locates your Windows `%APPDATA%/Claude/claude_desktop_config.json` and `%USERPROFILE%/.gemini/config/mcp_config.json` from inside WSL2, creates timestamped backups, and wires both Claude Desktop and Antigravity to launch `harness/mcp_motion_harness.py` via `wsl.exe`.
   - Built-in workspace file tools (`list_workspace_files`, `read_workspace_file`, `write_workspace_file`) run in pure Python inside WSL2, so no Windows-side Node or `npx` is needed.
4. **Optional GPU Blender Bridge**: If using Blender 3D, install Blender on the host with `mcp-for-blender` on port `9876` and enable `networkingMode=mirrored` in `.wslconfig`.

---

## Loading Skills in Antigravity, Claude Code & Claude Desktop

| Client | How Skills Load | How Tools Execute |
|--------|----------------|-------------------|
| **Google Antigravity** | Automatically discovers `GEMINI.md`, `AGENTS.md`, `.agents/skills.json` (mounting `.claude/skills`), `.agents/skills/`, and `.agents/plugins/motion-video-studio/` | Built-in terminal/file tools + `~/.gemini/config/mcp_config.json` (`motion-studio-harness`) |
| **Claude Code CLI** | Automatically reads `CLAUDE.md` + `.claude/skills/*` in repo root | Built-in `Bash` + `.mcp.json` (`motion-studio-harness`) |
| **Claude Desktop** | Upload all 6 zips from `dist/desktop-skills/*.zip` in **Settings → Capabilities → Skills** | Calls `motion-studio-harness` MCP tools (`harness_doctor`, `compile_script_to_scene`, `render_10s_test`, `inspect_render_qa`, `generate_youtube_package`) |
