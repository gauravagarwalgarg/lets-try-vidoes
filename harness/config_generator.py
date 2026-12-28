#!/usr/bin/env python3
"""
Cross-platform Claude Code (.mcp.json) and Claude Desktop (claude_desktop_config.json)
configuration generator for macOS, Linux, Windows, and Windows+WSL2 Ubuntu.

Usage:
    python3 harness/config_generator.py --target auto
    python3 harness/config_generator.py --target wsl --wsl-distro Ubuntu-26.04
    python3 harness/config_generator.py --target mac --include-blender --write-desktop
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent


def detect_target() -> str:
    sys_name = platform.system()
    if sys_name == "Darwin":
        return "mac"
    if sys_name == "Linux":
        if "microsoft" in platform.release().lower() or os.environ.get("WSL_DISTRO_NAME"):
            return "wsl"
        return "linux"
    return "windows"


def build_desktop_mcp_config(
    target: str,
    wsl_distro: str,
    include_blender: bool = False,
    include_filesystem: bool = False,
) -> dict[str, Any]:
    """Build portable Claude Desktop mcpServers config for the target OS."""
    harness_script = (REPO_ROOT / "harness" / "mcp_motion_harness.py").as_posix()
    renders_dir = (REPO_ROOT / "renders").as_posix()

    if target == "wsl":
        # Claude Desktop runs on Windows GUI and launches the WSL2 Python MCP server cleanly.
        # Workspace file tools are built directly into mcp_motion_harness.py so Windows Node/npx is NOT required.
        servers: dict[str, Any] = {
            "motion-studio-harness": {
                "command": "wsl.exe",
                "args": ["-d", wsl_distro, "--", "python3", harness_script],
            }
        }
        if include_filesystem:
            win_unc_repo = f"\\\\wsl.localhost\\{wsl_distro}" + str(REPO_ROOT).replace("/", "\\")
            servers["workspace-files"] = {
                "command": "npx",
                "args": ["-y", "@modelcontextprotocol/server-filesystem", win_unc_repo],
            }
        if include_blender:
            uvx_bin = shutil.which("uvx") or "uvx"
            servers["blender"] = {
                "command": uvx_bin,
                "args": ["mcp-for-blender"],
            }
    elif target == "windows":
        servers = {
            "motion-studio-harness": {
                "command": sys.executable or "python",
                "args": [str(REPO_ROOT / "harness" / "mcp_motion_harness.py")],
            }
        }
        if include_filesystem:
            servers["workspace-files"] = {
                "command": shutil.which("npx") or "npx",
                "args": ["-y", "@modelcontextprotocol/server-filesystem", str(REPO_ROOT)],
            }
        if include_blender:
            servers["blender"] = {"command": shutil.which("uvx") or "uvx", "args": ["mcp-for-blender"]}
    else:
        # macOS / native Linux: resolve absolute python3 path so GUI apps don't suffer minimal PATH issues
        py_bin = shutil.which("python3") or sys.executable or "python3"
        servers = {
            "motion-studio-harness": {
                "command": py_bin,
                "args": [harness_script],
            }
        }
        if include_filesystem:
            servers["workspace-files"] = {
                "command": shutil.which("npx") or "npx",
                "args": ["-y", "@modelcontextprotocol/server-filesystem", str(REPO_ROOT)],
            }
        if include_blender:
            servers["blender"] = {"command": shutil.which("uvx") or "uvx", "args": ["mcp-for-blender"]}

    return {
        "_meta": {
            "generated_for": target,
            "repo_root": str(REPO_ROOT),
            "renders_dir": renders_dir,
        },
        "mcpServers": servers,
    }


def _wsl_windows_appdata() -> Path | None:
    """Resolve the host Roaming AppData directory from inside WSL2."""
    try:
        proc = subprocess.run(
            ["cmd.exe", "/c", "echo", "%APPDATA%"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        win_path = (proc.stdout or "").strip().strip('"')
        if win_path and ":" in win_path and "%" not in win_path:
            drive = win_path[0].lower()
            rest = win_path[2:].lstrip("\\/").replace("\\", "/")
            p = Path(f"/mnt/{drive}/{rest}")
            if p.exists():
                return p
    except Exception:
        pass

    # Fallback: scan /mnt/c/Users/*/AppData/Roaming/Claude
    users_root = Path("/mnt/c/Users")
    if users_root.exists():
        for user_dir in sorted(users_root.iterdir()):
            if user_dir.name in ("Public", "Default", "Default User", "All Users"):
                continue
            claude_dir = user_dir / "AppData" / "Roaming" / "Claude"
            if claude_dir.exists():
                return claude_dir.parent
    return None


def desktop_config_path(target: str) -> Path | None:
    if target == "mac":
        return Path.home() / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json"
    if target == "windows":
        appdata = os.environ.get("APPDATA")
        return Path(appdata) / "Claude" / "claude_desktop_config.json" if appdata else None
    if target == "wsl":
        appdata_wsl = _wsl_windows_appdata()
        if appdata_wsl:
            return appdata_wsl / "Claude" / "claude_desktop_config.json"
    return None


def _wsl_windows_userprofile() -> Path | None:
    """Resolve host %USERPROFILE% inside WSL2 without shell assumptions."""
    try:
        proc = subprocess.run(
            ["cmd.exe", "/c", "echo", "%USERPROFILE%"],
            capture_output=True, text=True, timeout=5, check=False,
        )
        win_path = (proc.stdout or "").strip().strip('"')
        if win_path and ":" in win_path and "%" not in win_path:
            drive = win_path[0].lower()
            rest = win_path[2:].lstrip("\\/").replace("\\", "/")
            p = Path(f"/mnt/{drive}/{rest}")
            if p.exists():
                return p
    except Exception:
        pass
    return None


def antigravity_config_path(target: str) -> Path | None:
    if target == "wsl":
        up = _wsl_windows_userprofile()
        if up:
            return up / ".gemini" / "config" / "mcp_config.json"
    return Path.home() / ".gemini" / "config" / "mcp_config.json"


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Claude Desktop & Antigravity MCP config")
    parser.add_argument("--target", choices=["auto", "mac", "linux", "wsl", "windows"], default="auto")
    parser.add_argument("--wsl-distro", default=os.environ.get("WSL_DISTRO_NAME", "Ubuntu-26.04"))
    parser.add_argument("--include-blender", action="store_true", help="Include ahujasid/mcp-for-blender")
    parser.add_argument("--include-filesystem", action="store_true", help="Also include @modelcontextprotocol/server-filesystem (requires npx on host)")
    parser.add_argument("--write-desktop", action="store_true", help="Merge mcpServers into live claude_desktop_config.json (creates backup)")
    parser.add_argument("--write-antigravity", action="store_true", help="Merge mcpServers into Antigravity ~/.gemini/config/mcp_config.json (creates backup)")
    args = parser.parse_args()

    target = detect_target() if args.target == "auto" else args.target
    cfg = build_desktop_mcp_config(
        target=target,
        wsl_distro=args.wsl_distro,
        include_blender=args.include_blender,
        include_filesystem=args.include_filesystem,
    )

    out_dir = REPO_ROOT / "dist"
    out_dir.mkdir(parents=True, exist_ok=True)
    generated_file = out_dir / "claude_desktop_config.generated.json"
    generated_file.write_text(json.dumps({"mcpServers": cfg["mcpServers"]}, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote generated Claude Desktop config: {generated_file}")

    agy_generated = out_dir / "antigravity_mcp_config.generated.json"
    agy_generated.write_text(json.dumps({"mcpServers": cfg["mcpServers"]}, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote generated Antigravity MCP config: {agy_generated}")

    def _merge_mcp_file(dest: Path, label: str) -> None:
        dest.parent.mkdir(parents=True, exist_ok=True)
        existing: dict[str, Any] = {}
        if dest.exists():
            backup = dest.with_suffix(f".backup-{datetime.now().strftime('%Y%m%d%H%M%S')}.json")
            shutil.copy2(dest, backup)
            print(f"Backed up existing {label} config to: {backup}")
            try:
                existing = json.loads(dest.read_text(encoding="utf-8"))
            except Exception:
                existing = {}
        merged_servers = existing.get("mcpServers", {})
        merged_servers.update(cfg["mcpServers"])
        existing["mcpServers"] = merged_servers
        dest.write_text(json.dumps(existing, indent=2) + "\n", encoding="utf-8")
        print(f"Updated live {label} config: {dest}")

    if args.write_desktop:
        dest = desktop_config_path(target)
        if not dest:
            print("Could not locate claude_desktop_config.json automatically; copy dist/claude_desktop_config.generated.json manually.")
        else:
            _merge_mcp_file(dest, "Claude Desktop")

    if args.write_antigravity:
        agy_dest = antigravity_config_path(target)
        if agy_dest:
            _merge_mcp_file(agy_dest, "Antigravity")


if __name__ == "__main__":
    main()
