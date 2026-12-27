#!/usr/bin/env python3
"""
Portable Motion Studio + YouTube MCP Harness (Pure Python Stdlib).

Works identically on macOS, Linux, and Windows (native or via WSL2 Ubuntu bridge)
for both Claude Desktop and Claude Code.

Run as MCP stdio server:
    python3 harness/mcp_motion_harness.py

Run diagnostics directly:
    python3 harness/mcp_motion_harness.py --doctor
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
EXPERIMENTS_DIR = REPO_ROOT / "experiments"
RENDERS_DIR = REPO_ROOT / "renders"

PROTOCOL_VERSION = "2024-11-05"
SERVER_INFO = {
    "name": "motion-studio-harness",
    "version": "1.0.0",
}


# ---------------------------------------------------------------------------
# Environment & Doctor Utilities
# ---------------------------------------------------------------------------

def detect_platform_profile() -> dict[str, Any]:
    """Detect OS, WSL2 status, and architecture."""
    system = platform.system()
    release = platform.release()
    is_wsl = False
    wsl_distro = os.environ.get("WSL_DISTRO_NAME", "")
    if system == "Linux" and ("microsoft" in release.lower() or wsl_distro):
        is_wsl = True

    return {
        "system": system,
        "release": release,
        "machine": platform.machine(),
        "is_wsl": is_wsl,
        "wsl_distro": wsl_distro or None,
        "repo_root": str(REPO_ROOT),
        "python_version": platform.python_version(),
    }


def _run_version(cmd: list[str]) -> str | None:
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        out = (proc.stdout or proc.stderr or "").strip()
        return out.splitlines()[0] if out else None
    except Exception:
        return None


def _parse_semver(raw: str | None) -> tuple[int, int, int] | None:
    if not raw:
        return None
    m = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", raw)
    if not m:
        return None
    return (int(m.group(1)), int(m.group(2)), int(m.group(3) or 0))


def run_doctor() -> dict[str, Any]:
    """Inspect host/WSL binaries and report readiness + missing installs."""
    prof = detect_platform_profile()
    checks: dict[str, Any] = {}

    binaries = {
        "node": ["node", "-v"],
        "npm": ["npm", "-v"],
        "npx": ["npx", "-v"],
        "ffmpeg": ["ffmpeg", "-version"],
        "ffprobe": ["ffprobe", "-version"],
        "blender": ["blender", "--version"],
        "git": ["git", "--version"],
        "uv": ["uv", "--version"],
        "claude": ["claude", "--version"],
    }

    for name, cmd in binaries.items():
        path = shutil.which(name)
        ver = _run_version(cmd) if path else None
        checks[name] = {
            "installed": bool(path),
            "path": path,
            "version": ver,
        }

    node_ver = _parse_semver(checks["node"]["version"])
    node_ok = bool(node_ver and (node_ver[0] > 22 or (node_ver[0] == 22 and node_ver[1] >= 19)))
    checks["node"]["meets_hyperframes_min_22_19"] = node_ok

    # Optional Python / Playwright check
    try:
        pw_proc = subprocess.run(
            [sys.executable, "-c", "import playwright; print(playwright.__file__)"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        pw_ok = pw_proc.returncode == 0
        pw_detail = (pw_proc.stdout or pw_proc.stderr or "").strip().splitlines()[0] if (pw_proc.stdout or pw_proc.stderr) else None
    except Exception as exc:
        pw_ok = False
        pw_detail = str(exc)
    checks["python_playwright"] = {"installed": pw_ok, "detail": pw_detail}

    recommendations: list[str] = []
    if not checks["ffmpeg"]["installed"]:
        if prof["system"] == "Darwin":
            recommendations.append("Install FFmpeg: brew install ffmpeg")
        elif prof["system"] == "Linux":
            recommendations.append("Install FFmpeg: sudo apt update && sudo apt install -y ffmpeg")
        else:
            recommendations.append("Install FFmpeg: winget install Gyan.FFmpeg")

    if not node_ok:
        recommendations.append("Install/upgrade Node.js >= 22.19 (recommended via nvm or fnm)")

    if not checks["blender"]["installed"]:
        if prof["is_wsl"]:
            recommendations.append(
                "Blender not found inside WSL2 (optional for 3D). Recommended on Windows+WSL2: "
                "install Blender 4.x natively on Windows for full GPU speed and enable mcp-for-blender on localhost:9876."
            )
        else:
            recommendations.append("Install Blender 3.0+ only if creating raytraced/mesh 3D scenes.")

    if not checks["uv"]["installed"]:
        recommendations.append("Install uv (for Blender MCP / Python tools): curl -LsSf https://astral.sh/uv/install.sh | sh")

    return {
        "platform": prof,
        "tools": checks,
        "core_2d_ready": bool(checks["ffmpeg"]["installed"] and node_ok),
        "browser_3d_ready": bool(checks["ffmpeg"]["installed"] and (checks["node"]["installed"] or checks["python_playwright"]["installed"])),
        "recommendations": recommendations,
    }


# ---------------------------------------------------------------------------
# Toolset Matrix Selector
# ---------------------------------------------------------------------------

def select_toolset(
    goal: str,
    aspect_ratio: str = "9:16",
    duration_sec: int = 15,
    needs_physics: bool = False,
    needs_audio: bool = False,
    needs_film_look: bool = False,
) -> dict[str, Any]:
    """Select the smallest Motion Studio repo stack for a video goal."""
    goal_norm = goal.strip().lower()
    repos: list[dict[str, str]] = []
    add_later: list[str] = []
    license_notes: list[str] = []

    if any(k in goal_norm for k in ("blender", "photoreal", "3d film", "glass", "mesh")):
        repos.append({"id": "03", "name": "Blender MCP", "repo": "ahujasid/mcp-for-blender", "install": "claude mcp add blender uvx mcp-for-blender"})
        repos.append({"id": "02", "name": "FFmpeg", "repo": "FFmpeg/FFmpeg", "install": "brew install ffmpeg / apt install ffmpeg"})
        add_later.append("Blender Skills (18: arjun988/blender-skills) for complex rigging/materials")
    elif any(k in goal_norm for k in ("math", "manim", "equation", "algorithm")):
        repos.append({"id": "13", "name": "Manim", "repo": "ManimCommunity/manim", "install": "pip install manim"})
        repos.append({"id": "02", "name": "FFmpeg", "repo": "FFmpeg/FFmpeg", "install": "brew install ffmpeg / apt install ffmpeg"})
    elif any(k in goal_norm for k in ("remotion", "react video")):
        repos.append({"id": "11", "name": "Remotion", "repo": "remotion-dev/remotion", "install": "npx create-video@latest"})
        repos.append({"id": "12", "name": "Remotion Skills", "repo": "remotion-dev/skills", "install": "npx remotion skills add"})
        repos.append({"id": "02", "name": "FFmpeg", "repo": "FFmpeg/FFmpeg", "install": "brew install ffmpeg / apt install ffmpeg"})
        license_notes.append("Remotion requires a paid company license for larger companies (free for individuals/small teams).")
    elif any(k in goal_norm for k in ("3d", "three", "physics", "cube", "planet", "orbit", "browser")) or needs_physics:
        repos.append({"id": "09", "name": "three.js", "repo": "mrdoob/three.js", "install": "npm install three"})
        repos.append({"id": "02", "name": "FFmpeg", "repo": "FFmpeg/FFmpeg", "install": "brew install ffmpeg / apt install ffmpeg"})
        if needs_physics:
            repos.append({"id": "04", "name": "Rapier", "repo": "dimforge/rapier", "install": "npm install @dimforge/rapier3d-compat"})
        if needs_film_look:
            repos.append({"id": "06", "name": "Postprocessing", "repo": "pmndrs/postprocessing", "install": "npm install three postprocessing"})
        add_later.append("Theatre.js (05) for keyframed camera curves; note studio is AGPL-3.0 and repo quiet since 2024.")
    elif any(k in goal_norm for k in ("stickman", "whiteboard", "doodle", "scribe", "character")):
        repos.append({"id": "01", "name": "HyperFrames / Canvas", "repo": "heygen-com/hyperframes", "install": "npx skills add heygen-com/hyperframes"})
        repos.append({"id": "02", "name": "FFmpeg", "repo": "FFmpeg/FFmpeg", "install": "brew install ffmpeg / apt install ffmpeg"})
        add_later.append("Optional narration track mixed at -14 LUFS with -9 dB BGM sidechain ducking.")
    elif any(k in goal_norm for k in ("isometric", "diagram", "explainer", "repo launch", "wrapped")):
        repos.append({"id": "01", "name": "HyperFrames / SVG+Canvas", "repo": "heygen-com/hyperframes", "install": "npx skills add heygen-com/hyperframes"})
        repos.append({"id": "08", "name": "GSAP", "repo": "greensock/GSAP", "install": "npm install gsap"})
        repos.append({"id": "02", "name": "FFmpeg", "repo": "FFmpeg/FFmpeg", "install": "brew install ffmpeg / apt install ffmpeg"})
        add_later.append("Three.js OrthographicCamera (09) for true 3D isometric meshes.")
    else:
        repos.append({"id": "01", "name": "HyperFrames", "repo": "heygen-com/hyperframes", "install": "npx skills add heygen-com/hyperframes && npx hyperframes init my-video"})
        repos.append({"id": "02", "name": "FFmpeg", "repo": "FFmpeg/FFmpeg", "install": "brew install ffmpeg / apt install ffmpeg"})
        add_later.append("GSAP (08) for fine timeline easing (check GSAP standard no-charge license).")

    if needs_audio:
        repos.append({"id": "07", "name": "Tone.js", "repo": "Tonejs/Tone.js", "install": "npm install tone"})

    resolution = "1080x1920" if aspect_ratio == "9:16" else "1920x1080"
    return {
        "goal": goal,
        "format": {"aspect_ratio": aspect_ratio, "resolution": resolution, "full_duration_sec": duration_sec, "mandatory_first_test_sec": min(10, duration_sec)},
        "minimal_stack": repos,
        "add_only_if_needed": add_later,
        "license_notes": license_notes,
        "next_step": "Scaffold a 10-second test with scaffold_experiment or build renders/<project>/scene-spec.json.",
    }


# ---------------------------------------------------------------------------
# Experiments & Scaffolding
# ---------------------------------------------------------------------------

def _safe_slug(name: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", name.strip()).strip("-").lower()
    if not slug:
        raise ValueError("Project/experiment name cannot be empty.")
    return slug


def list_experiments() -> dict[str, Any]:
    """List built-in starter experiments from experiments/."""
    items: list[dict[str, Any]] = []
    if EXPERIMENTS_DIR.exists():
        for entry in sorted(EXPERIMENTS_DIR.iterdir()):
            if not entry.is_dir():
                continue
            spec_file = entry / "scene-spec.json"
            spec_data = {}
            if spec_file.exists():
                try:
                    spec_data = json.loads(spec_file.read_text(encoding="utf-8"))
                except Exception:
                    spec_data = {}
            items.append({
                "id": entry.name,
                "path": str(entry),
                "title": spec_data.get("title", entry.name),
                "toolset": spec_data.get("toolset", []),
                "format": spec_data.get("format", {}),
                "files": sorted(p.name for p in entry.iterdir() if p.is_file()),
            })
    return {"experiments": items}


def scaffold_experiment(experiment_id: str, project_name: str | None = None) -> dict[str, Any]:
    """Copy a starter experiment into renders/<project_name>/."""
    exp_slug = _safe_slug(experiment_id)
    src = (EXPERIMENTS_DIR / exp_slug).resolve()
    if not src.exists() or src.parent != EXPERIMENTS_DIR.resolve():
        available = [p.name for p in EXPERIMENTS_DIR.iterdir() if p.is_dir()] if EXPERIMENTS_DIR.exists() else []
        raise FileNotFoundError(f"Unknown experiment '{experiment_id}'. Available: {available}")

    dest_slug = _safe_slug(project_name or experiment_id)
    dest = (RENDERS_DIR / dest_slug).resolve()
    RENDERS_DIR.mkdir(parents=True, exist_ok=True)
    if dest.parent != RENDERS_DIR.resolve():
        raise ValueError("Invalid destination path.")

    shutil.copytree(src, dest, dirs_exist_ok=True)
    return {
        "project": dest_slug,
        "project_dir": str(dest),
        "files": sorted(p.name for p in dest.iterdir() if p.is_file()),
        "next_step": f"Run render_10s_test with project_name='{dest_slug}' to render a 10s test and QA frames.",
    }


# ---------------------------------------------------------------------------
# Rendering & Visual QA
# ---------------------------------------------------------------------------

def _probe_media(mp4_path: Path) -> dict[str, Any]:
    if not shutil.which("ffprobe"):
        return {"error": "ffprobe not installed"}
    proc = subprocess.run(
        [
            "ffprobe",
            "-v",
            "quiet",
            "-print_format",
            "json",
            "-show_format",
            "-show_streams",
            str(mp4_path),
        ],
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )
    if proc.returncode != 0:
        return {"error": proc.stderr.strip() or "ffprobe failed"}
    try:
        raw = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        return {"error": f"Failed to parse ffprobe output: {exc}"}

    v_stream = next((s for s in raw.get("streams", []) if s.get("codec_type") == "video"), {})
    a_stream = next((s for s in raw.get("streams", []) if s.get("codec_type") == "audio"), None)
    fmt = raw.get("format", {})
    return {
        "duration_sec": round(float(fmt.get("duration", 0.0)), 2),
        "size_bytes": int(fmt.get("size", 0)),
        "width": v_stream.get("width"),
        "height": v_stream.get("height"),
        "pix_fmt": v_stream.get("pix_fmt"),
        "codec": v_stream.get("codec_name"),
        "avg_frame_rate": v_stream.get("avg_frame_rate"),
        "has_audio": a_stream is not None,
    }


def inspect_render_qa(project_name: str, video_filename: str = "test-10s.mp4") -> dict[str, Any]:
    """Run ffprobe and extract start/mid/end QA frames + 3x1 contact sheet."""
    slug = _safe_slug(project_name)
    proj_dir = (RENDERS_DIR / slug).resolve()
    mp4_path = (proj_dir / video_filename).resolve()
    if not mp4_path.exists() or proj_dir not in mp4_path.parents:
        raise FileNotFoundError(f"Rendered video not found: {mp4_path}")

    probe = _probe_media(mp4_path)
    duration = float(probe.get("duration_sec") or 10.0)
    qa_dir = proj_dir / "qa_frames"
    qa_dir.mkdir(parents=True, exist_ok=True)

    extracted: list[str] = []
    if shutil.which("ffmpeg"):
        timestamps = [
            ("frame_start.png", min(0.5, max(0.0, duration * 0.05))),
            ("frame_mid.png", duration * 0.5),
            ("frame_end.png", max(0.1, duration - 0.5)),
        ]
        for fname, ts in timestamps:
            out_png = qa_dir / fname
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-ss",
                    f"{ts:.2f}",
                    "-i",
                    str(mp4_path),
                    "-frames:v",
                    "1",
                    str(out_png),
                ],
                capture_output=True,
                timeout=15,
                check=False,
            )
            if out_png.exists():
                extracted.append(str(out_png))

        sheet_path = qa_dir / "contact_sheet.png"
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(mp4_path),
                "-vf",
                f"fps=6/{max(duration, 1.0):.2f},scale=360:-1,tile=3x2",
                "-frames:v",
                "1",
                str(sheet_path),
            ],
            capture_output=True,
            timeout=20,
            check=False,
        )
        if sheet_path.exists():
            extracted.append(str(sheet_path))

    checklist = {
        "valid_mp4": probe.get("size_bytes", 0) > 0 and "error" not in probe,
        "universal_yuv420p": probe.get("pix_fmt") == "yuv420p",
        "extracted_frames_count": len(extracted),
        "manual_visual_checks_required": [
            "Open extracted QA frames to verify typography is not cut off or inside Shorts bottom 380px / right 140px UI zone.",
            "Confirm 3D subject is centered, well-lit, and contrasts cleanly with background.",
        ],
    }

    return {
        "video_path": str(mp4_path),
        "probe": probe,
        "qa_frames": extracted,
        "qa_checklist": checklist,
    }


def render_10s_test(project_name: str, duration_sec: int = 10) -> dict[str, Any]:
    """
    Render a 10s test (or 5s Blender test) for a scaffolded project.

    Priority:
    1. Project's own `render.sh` (runs headless Chromium/Three.js, HyperFrames, or Blender).
    2. If `ffmpeg` is available and no browser/Blender renderer ran, generates a labeled
       timecode + safe-zone wireframe preview via FFmpeg testsrc/drawtext fallback (explicitly tagged).
    """
    slug = _safe_slug(project_name)
    proj_dir = (RENDERS_DIR / slug).resolve()
    if not proj_dir.exists():
        raise FileNotFoundError(f"Project directory not found: {proj_dir}. Call scaffold_experiment first.")

    if not shutil.which("ffmpeg"):
        return {
            "status": "blocked_missing_ffmpeg",
            "message": "FFmpeg is required to encode frames into MP4. Install FFmpeg and re-run.",
            "doctor": run_doctor(),
        }

    out_mp4 = proj_dir / "test-10s.mp4"
    render_sh = proj_dir / "render.sh"
    spec_path = proj_dir / "scene-spec.json"
    width, height, fps = 1080, 1920, 30
    title_text = slug.replace("-", " ").upper()
    if spec_path.exists():
        try:
            spec = json.loads(spec_path.read_text(encoding="utf-8"))
            fmt = spec.get("format", {})
            width = int(fmt.get("width", width))
            height = int(fmt.get("height", height))
            fps = int(fmt.get("fps", fps))
            title_text = str(spec.get("title", title_text))[:42]
        except Exception:
            pass

    engine_used = "unknown"
    logs = ""

    if render_sh.exists() and os.name != "nt":
        proc = subprocess.run(
            ["bash", str(render_sh), str(duration_sec)],
            cwd=str(proj_dir),
            capture_output=True,
            text=True,
            timeout=180,
            check=False,
        )
        logs = (proc.stdout + "\n" + proc.stderr).strip()
        if proc.returncode == 0 and out_mp4.exists():
            engine_used = "project_render_sh"

    # Generic deterministic Playwright capture for any index.html with window.__renderAtTime(t)
    index_html = proj_dir / "index.html"
    if not out_mp4.exists() and index_html.exists() and shutil.which("node"):
        pw_check = subprocess.run(["node", "-e", "require('playwright')"], capture_output=True, check=False)
        if pw_check.returncode == 0:
            frames_dir = proj_dir / "frames"
            frames_dir.mkdir(parents=True, exist_ok=True)
            capture_js = (
                "const { chromium } = require('playwright'); const path = require('path');"
                "(async () => {"
                f" const dur = {int(duration_sec)}, fps = {int(fps)}, total = dur * fps;"
                " const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader'] });"
                f" const page = await browser.newPage({{ viewport: {{ width: {width}, height: {height} }} }});"
                " await page.goto('file://' + path.resolve('index.html'));"
                " await page.evaluate(() => { window.__manualMode = true; });"
                " for (let i = 0; i < total; i++) {"
                "   await page.evaluate((ts) => window.__renderAtTime && window.__renderAtTime(ts), i / fps);"
                "   await page.screenshot({ path: `frames/frame_${String(i).padStart(4, '0')}.png` });"
                " }"
                " await browser.close();"
                "})();"
            )
            cap = subprocess.run(["node", "-e", capture_js], cwd=str(proj_dir), capture_output=True, text=True, timeout=240, check=False)
            logs = (logs + "\n" + cap.stdout + "\n" + cap.stderr).strip()
            if cap.returncode == 0 and any(frames_dir.glob("frame_*.png")):
                enc = subprocess.run(
                    ["ffmpeg", "-y", "-framerate", str(fps), "-i", str(frames_dir / "frame_%04d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", str(out_mp4)],
                    capture_output=True, text=True, timeout=120, check=False,
                )
                logs = (logs + "\n" + enc.stderr).strip()
                if enc.returncode == 0 and out_mp4.exists():
                    engine_used = "shared_playwright_html_capture"

    # Generic Blender headless runner when build_scene.py + blender binary are present
    build_py = proj_dir / "build_scene.py"
    if not out_mp4.exists() and build_py.exists() and shutil.which("blender"):
        bl = subprocess.run(["blender", "-b", "-P", str(build_py)], cwd=str(proj_dir), capture_output=True, text=True, timeout=300, check=False)
        logs = (logs + "\n" + bl.stdout + "\n" + bl.stderr).strip()
        frames_dir = proj_dir / "frames"
        if bl.returncode == 0 and any(frames_dir.glob("frame_*.png")):
            enc = subprocess.run(
                ["ffmpeg", "-y", "-framerate", str(fps), "-i", str(frames_dir / "frame_%04d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", str(out_mp4)],
                capture_output=True, text=True, timeout=120, check=False,
            )
            logs = (logs + "\n" + enc.stderr).strip()
            if enc.returncode == 0 and out_mp4.exists():
                engine_used = "blender_headless_render"

    if not out_mp4.exists():
        # Deterministic FFmpeg safe-zone animatic preview fallback when Chromium/Blender isn't wired
        dur = max(2, min(15, int(duration_sec)))
        safe_title = title_text.replace(":", " ").replace("'", "")
        vf = (
            f"drawbox=x=60:y=180:w={width-200}:h={height-560}:color=cyan@0.35:t=3,"
            f"drawtext=text='{safe_title}':fontcolor=white:fontsize=52:x=(w-text_w)/2:y=(h-text_h)/2-60,"
            f"drawtext=text='10S SAFE-ZONE TEST':fontcolor=yellow:fontsize=34:x=(w-text_w)/2:y=(h-text_h)/2+20"
        )
        proc = subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-f",
                "lavfi",
                "-i",
                f"color=c=0x0f172a:s={width}x{height}:r={fps}:d={dur}",
                "-f",
                "lavfi",
                "-i",
                f"sine=frequency=220:sample_rate=48000:duration={dur}",
                "-vf",
                vf,
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-crf",
                "20",
                "-c:a",
                "aac",
                "-b:a",
                "128k",
                "-shortest",
                str(out_mp4),
            ],
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
        logs = (logs + "\n" + proc.stderr).strip()
        engine_used = "ffmpeg_safezone_animatic_fallback"

    qa = inspect_render_qa(slug, "test-10s.mp4") if out_mp4.exists() else {"error": "Render failed"}
    return {
        "project": slug,
        "engine_used": engine_used,
        "video_path": str(out_mp4),
        "qa": qa,
        "logs_tail": logs[-1200:],
    }


def _resolve_repo_path(rel_path: str) -> Path:
    """Resolve a relative path safely inside REPO_ROOT."""
    target = (REPO_ROOT / rel_path).resolve()
    root = REPO_ROOT.resolve()
    if target != root and root not in target.parents:
        raise ValueError(f"Path escapes repository root: {rel_path}")
    return target


def list_workspace_files(rel_dir: str = ".") -> dict[str, Any]:
    """List files inside a repo subdirectory (pure Python, no Node/npx required)."""
    target = _resolve_repo_path(rel_dir)
    if not target.exists() or not target.is_dir():
        raise FileNotFoundError(f"Directory not found: {rel_dir}")
    entries = []
    for p in sorted(target.iterdir()):
        if p.name in (".git", "node_modules", "__pycache__"):
            continue
        entries.append({
            "name": p.name,
            "type": "dir" if p.is_dir() else "file",
            "rel_path": p.relative_to(REPO_ROOT).as_posix(),
        })
    return {"dir": target.relative_to(REPO_ROOT).as_posix(), "entries": entries}


def read_workspace_file(rel_path: str, max_chars: int = 24000) -> dict[str, Any]:
    """Read a UTF-8 text file inside the repo."""
    target = _resolve_repo_path(rel_path)
    if not target.exists() or not target.is_file():
        raise FileNotFoundError(f"File not found: {rel_path}")
    text = target.read_text(encoding="utf-8")
    return {"rel_path": target.relative_to(REPO_ROOT).as_posix(), "truncated": len(text) > max_chars, "content": text[:max_chars]}


def write_workspace_file(rel_path: str, content: str) -> dict[str, Any]:
    """Write a UTF-8 text file inside renders/, experiments/, or docs/."""
    target = _resolve_repo_path(rel_path)
    allowed_roots = {(REPO_ROOT / d).resolve() for d in ("renders", "experiments", "docs")}
    if not any(ar == target or ar in target.parents for ar in allowed_roots):
        raise ValueError("Writes via MCP are restricted to renders/, experiments/, or docs/.")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return {"written": target.relative_to(REPO_ROOT).as_posix(), "bytes": len(content.encode("utf-8"))}


# ---------------------------------------------------------------------------
# YouTube Upload Package Generator
# ---------------------------------------------------------------------------

def _fmt_ts(sec: float) -> str:
    total = max(0, int(round(sec)))
    return f"{total // 60}:{total % 60:02d}"


def generate_youtube_package(project_name: str, video_filename: str = "test-10s.mp4") -> dict[str, Any]:
    """Generate a copy-paste-ready YouTube metadata & description package from scene-spec.json + ffprobe."""
    slug = _safe_slug(project_name)
    proj_dir = (RENDERS_DIR / slug).resolve()
    spec_path = proj_dir / "scene-spec.json"
    if not spec_path.exists():
        raise FileNotFoundError(f"Missing scene-spec.json in {proj_dir}")

    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    title = spec.get("title", slug.replace("-", " ").title())
    keyword = spec.get("target_keyword", "3d motion video")
    fmt = spec.get("format", {})
    aspect = fmt.get("aspect_ratio", "9:16")
    toolset = ", ".join(spec.get("toolset", ["three.js", "ffmpeg"]))
    scenes = spec.get("scenes", [])

    mp4_path = proj_dir / video_filename
    probe = _probe_media(mp4_path) if mp4_path.exists() else {}
    actual_dur = probe.get("duration_sec") or fmt.get("test_duration_sec", 10)

    # Chapters grounded in scene-spec.json
    chapters_lines = []
    for idx, sc in enumerate(scenes):
        ts = _fmt_ts(float(sc.get("start_sec", 0.0)))
        if idx == 0 and ts != "0:00":
            ts = "0:00"
        label = sc.get("chapter_label") or sc.get("id", f"Scene {idx+1}").replace("_", " ").title()
        chapters_lines.append(f"{ts} {label}")
    if not chapters_lines:
        chapters_lines = ["0:00 Hook", "0:03 3D Visual Breakdown", "0:08 Payoff & Next Step"]
    chapters_block = "\n".join(chapters_lines)

    # 3 distinct titles
    if aspect == "9:16":
        t_search = f"{keyword.title()}: {title}"[:40]
        t_browse = f"Why {title}?"[:40]
        t_hybrid = f"{title} ({keyword})"[:40]
    else:
        t_search = f"{keyword.title()} {title} [3D Code Walkthrough]"[:95]
        t_browse = f"Stop Rendering Blurry AI Video Build This 3D Pipeline"[:95]
        t_hybrid = f"{title}: Real {keyword.title()} With Claude + Code"[:95]

    tags_list = [
        keyword,
        f"{keyword} tutorial",
        "claude code",
        "3d motion studio",
        "3d motion graphics",
        "threejs video",
        "ffmpeg automation",
        "programmatic video",
        "ai video pipeline",
    ]
    tags_str = ", ".join(tags_list)[:490]
    hashtags = "#3DMotion #ClaudeCode #AIWorkflow #MotionDesign #YouTubeCreators"

    description = (
        f"Learn how {keyword} works using a deterministic code-driven 3D studio ({toolset}) "
        f"instead of blurry frame guessing.\n\n"
        f"In this {actual_dur}s breakdown ({aspect}), we move from a retention-engineered hook "
        f"into real-time 3D scene choreography, automated visual QA, and upload-ready SEO.\n\n"
        f"TIMESTAMPS:\n{chapters_block}\n\n"
        f"TOOLS & STACK USED:\n- Render Stack: {toolset}\n"
        f"- Harness: Motion Studio + YouTube AI Harness\n\n"
        f"SUBSCRIBE for weekly 3D AI video pipelines and open-source creator workflows.\n\n"
        f"{hashtags}"
    )[:4950]

    package_md = f"""# Upload Metadata Package: "{title}"

- **Project**: `{slug}`
- **Measured Duration**: `{actual_dur}s` (`{aspect}`)
- **Target Keyword**: `{keyword}`
- **Toolset**: `{toolset}`

---

## TITLE OPTIONS (3 variants)

| Type | Title | Chars |
|------|-------|-------|
| Search-optimised | {t_search} | {len(t_search)} |
| Browse-optimised | {t_browse} | {len(t_browse)} |
| Hybrid (recommended) | {t_hybrid} | {len(t_hybrid)} |

---

## FINAL DESCRIPTION (copy-paste ready)

```text
{description}
```

**Character count**: {len(description)} / 5000

---

## TAGS (copy-paste, comma-separated)

```text
{tags_str}
```

**Character count**: {len(tags_str)} / 500

---

## HASHTAGS

```text
{hashtags}
```

---

## THUMBNAIL A/B CONCEPTS (Information Split Rule)

1. **Primary (3D Focal Object)**: High-contrast 3D object from midpoint frame on `#020617` dark slate, cyan rim light `#38BDF8`, text overlay: `CODE > AI` (2 words, bold white sans-serif, 4px black stroke).
2. **Variant A (Split Comparison)**: Left side blurry pixelated frame labeled `RAW AI`, right side crisp 3D wireframe labeled `3D CODE` (`#F59E0B` amber divider).
3. **Variant B (Curiosity Metric)**: Close-up 3D camera trajectory gizmo + `10 SEC` bold badge in upper-left safe zone.

---

## PRE-PUBLISH CHECKLIST

- [ ] Primary keyword `{keyword}` in first 40 chars of title & first 25 words of description
- [ ] Chapters start at `0:00`
- [ ] Visual QA frames checked (`qa_frames/contact_sheet.png`) for mobile legibility
- [ ] Custom 1920x1080 (or 1280x720) thumbnail uploaded (for 16:9) or vertical frame 0 hook verified (for 9:16)
"""

    out_path = proj_dir / "YOUTUBE_UPLOAD_PACKAGE.md"
    out_path.write_text(package_md, encoding="utf-8")
    return {
        "package_path": str(out_path),
        "title_recommended": t_hybrid,
        "description_chars": len(description),
        "tags_chars": len(tags_str),
        "chapters": chapters_lines,
    }


# ---------------------------------------------------------------------------
# MCP JSON-RPC 2.0 Stdio Server
# ---------------------------------------------------------------------------

TOOLS = [
    {
        "name": "harness_doctor",
        "description": "Inspect macOS, Linux, or Windows+WSL2 environment for Node >=22.19, FFmpeg, FFprobe, Blender, Python, uv, git, and Claude CLI.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "select_toolset",
        "description": "Select the minimal set of Motion Studio repositories for a video goal, aspect ratio, physics, film look, and audio needs.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "goal": {"type": "string", "description": "Video goal, e.g. '3d cube short', 'blender glass planet', 'physics explainer', '2d promo'"},
                "aspect_ratio": {"type": "string", "enum": ["9:16", "16:9"], "default": "9:16"},
                "duration_sec": {"type": "integer", "default": 15},
                "needs_physics": {"type": "boolean", "default": False},
                "needs_audio": {"type": "boolean", "default": False},
                "needs_film_look": {"type": "boolean", "default": False},
            },
            "required": ["goal"],
        },
    },
    {
        "name": "list_experiments",
        "description": "List starter 3D and motion video experiments available in experiments/.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "scaffold_experiment",
        "description": "Copy a starter experiment from experiments/ into renders/<project_name>/ so it can be customized and rendered.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "experiment_id": {"type": "string", "description": "Folder name under experiments/, e.g. '01-threejs-3d-cube-short'"},
                "project_name": {"type": "string", "description": "Target project slug under renders/ (defaults to experiment_id)"},
            },
            "required": ["experiment_id"],
        },
    },
    {
        "name": "render_10s_test",
        "description": "Render a 10-second test MP4 (or 5s Blender test) in renders/<project_name>/ and extract QA PNG frames.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_name": {"type": "string"},
                "duration_sec": {"type": "integer", "default": 10},
            },
            "required": ["project_name"],
        },
    },
    {
        "name": "inspect_render_qa",
        "description": "Probe rendered MP4 with ffprobe and extract start/mid/end PNG frames plus a 3x1 contact sheet for Visual QA.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_name": {"type": "string"},
                "video_filename": {"type": "string", "default": "test-10s.mp4"},
            },
            "required": ["project_name"],
        },
    },
    {
        "name": "generate_youtube_package",
        "description": "Generate YOUTUBE_UPLOAD_PACKAGE.md with 3 titles, <5000 char SEO description, 0:00 chapters, <500 char tags, hashtags, and A/B thumbnail concepts.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_name": {"type": "string"},
                "video_filename": {"type": "string", "default": "test-10s.mp4"},
            },
            "required": ["project_name"],
        },
    },
    {
        "name": "list_workspace_files",
        "description": "List files and directories inside the repo (pure Python, works without Windows Node/npx).",
        "inputSchema": {
            "type": "object",
            "properties": {"rel_dir": {"type": "string", "default": "."}},
        },
    },
    {
        "name": "read_workspace_file",
        "description": "Read a text file (e.g. scene-spec.json, index.html, YOUTUBE_UPLOAD_PACKAGE.md) inside the repo.",
        "inputSchema": {
            "type": "object",
            "properties": {"rel_path": {"type": "string"}},
            "required": ["rel_path"],
        },
    },
    {
        "name": "write_workspace_file",
        "description": "Write or update a text file under renders/, experiments/, or docs/ (e.g. customize scene-spec.json or index.html).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "rel_path": {"type": "string"},
                "content": {"type": "string"},
            },
            "required": ["rel_path", "content"],
        },
    },
]

PROMPTS = [
    {
        "name": "make_3d_short",
        "description": "Run the 6-stage Motion Studio + YouTube harness from a simple idea to a 10s 3D test + full YouTube description.",
        "arguments": [
            {"name": "topic", "description": "Simple 1-sentence video idea", "required": True},
            {"name": "aspect_ratio", "description": "9:16 or 16:9", "required": False},
        ],
    },
    {
        "name": "run_starter_experiment",
        "description": "Pick and run one of the built-in 3D experiments end to end.",
        "arguments": [
            {"name": "experiment_id", "description": "e.g. 01-threejs-3d-cube-short", "required": False},
        ],
    },
]


def _dispatch_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "harness_doctor":
        return run_doctor()
    if name == "select_toolset":
        return select_toolset(
            goal=str(args.get("goal", "")),
            aspect_ratio=str(args.get("aspect_ratio", "9:16")),
            duration_sec=int(args.get("duration_sec", 15)),
            needs_physics=bool(args.get("needs_physics", False)),
            needs_audio=bool(args.get("needs_audio", False)),
            needs_film_look=bool(args.get("needs_film_look", False)),
        )
    if name == "list_experiments":
        return list_experiments()
    if name == "scaffold_experiment":
        return scaffold_experiment(
            experiment_id=str(args["experiment_id"]),
            project_name=args.get("project_name"),
        )
    if name == "render_10s_test":
        return render_10s_test(
            project_name=str(args["project_name"]),
            duration_sec=int(args.get("duration_sec", 10)),
        )
    if name == "inspect_render_qa":
        return inspect_render_qa(
            project_name=str(args["project_name"]),
            video_filename=str(args.get("video_filename", "test-10s.mp4")),
        )
    if name == "generate_youtube_package":
        return generate_youtube_package(
            project_name=str(args["project_name"]),
            video_filename=str(args.get("video_filename", "test-10s.mp4")),
        )
    if name == "list_workspace_files":
        return list_workspace_files(str(args.get("rel_dir", ".")))
    if name == "read_workspace_file":
        return read_workspace_file(str(args["rel_path"]))
    if name == "write_workspace_file":
        return write_workspace_file(str(args["rel_path"]), str(args["content"]))
    raise ValueError(f"Unknown tool: {name}")


def handle_jsonrpc(req: dict[str, Any]) -> dict[str, Any] | None:
    req_id = req.get("id")
    method = req.get("method", "")
    params = req.get("params") or {}

    if method == "notifications/initialized" or method.startswith("notifications/"):
        return None

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}, "prompts": {}},
                "serverInfo": SERVER_INFO,
            },
        }

    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}

    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}

    if method == "tools/call":
        tname = params.get("name", "")
        targs = params.get("arguments") or {}
        try:
            payload = _dispatch_tool(tname, targs)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(payload, indent=2)}],
                    "isError": False,
                },
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": f"Tool error ({tname}): {exc}"}],
                    "isError": True,
                },
            }

    if method == "prompts/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"prompts": PROMPTS}}

    if method == "prompts/get":
        pname = params.get("name", "")
        pargs = params.get("arguments") or {}
        if pname == "make_3d_short":
            topic = pargs.get("topic", "How 3D code beats blurry AI video")
            ar = pargs.get("aspect_ratio", "9:16")
            text = (
                f"Use the motion-youtube-harness workflow. Topic: '{topic}', Aspect Ratio: {ar}.\n"
                "1. Call harness_doctor.\n"
                "2. Call select_toolset for a 3D video.\n"
                "3. Scaffold or create scene-spec.json, run render_10s_test first, inspect QA frames, "
                "and finally call generate_youtube_package for the complete YouTube description."
            )
        elif pname == "run_starter_experiment":
            exp = pargs.get("experiment_id", "01-threejs-3d-cube-short")
            text = (
                f"Call list_experiments, then scaffold_experiment('{exp}'), then render_10s_test, "
                "inspect_render_qa, and generate_youtube_package."
            )
        else:
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": f"Unknown prompt: {pname}"}}
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {"messages": [{"role": "user", "content": {"type": "text", "text": text}}]},
        }

    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def serve_stdio() -> None:
    """Run MCP stdio loop (newline-delimited JSON-RPC 2.0)."""
    for line in sys.stdin:
        raw = line.strip()
        if not raw:
            continue
        try:
            req = json.loads(raw)
        except json.JSONDecodeError as exc:
            err = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": f"Parse error: {exc}"}}
            sys.stdout.write(json.dumps(err) + "\n")
            sys.stdout.flush()
            continue

        resp = handle_jsonrpc(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()


def main() -> None:
    parser = argparse.ArgumentParser(description="Motion Studio + YouTube MCP Harness")
    parser.add_argument("--doctor", action="store_true", help="Print environment diagnostics and exit")
    parser.add_argument("--list-experiments", action="store_true", help="List built-in experiments and exit")
    args = parser.parse_args()

    if args.doctor:
        print(json.dumps(run_doctor(), indent=2))
        return
    if args.list_experiments:
        print(json.dumps(list_experiments(), indent=2))
        return

    serve_stdio()


if __name__ == "__main__":
    main()
