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


def detect_hardware_profile() -> dict[str, Any]:
    """Measure CPU cores, host RAM, GPU presence, and local Three.js/Blender capabilities."""
    cpu_count = os.cpu_count() or 2
    cpu_model = platform.processor() or platform.machine()
    cpuinfo = Path("/proc/cpuinfo")
    if cpuinfo.exists():
        for line in cpuinfo.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.lower().startswith("model name"):
                cpu_model = line.split(":", 1)[1].strip()
                break

    ram_gib: float | None = None
    meminfo = Path("/proc/meminfo")
    if meminfo.exists():
        for line in meminfo.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("MemTotal:"):
                kb = int(re.sub(r"[^0-9]", "", line))
                ram_gib = round(kb / (1024 * 1024), 2)
                break

    has_gpu = bool(shutil.which("nvidia-smi")) or Path("/dev/dxg").exists()
    nvidia_ok = False
    if shutil.which("nvidia-smi"):
        nvidia_ok = subprocess.run(["nvidia-smi"], capture_output=True, check=False).returncode == 0

    three_module = REPO_ROOT / "node_modules" / "three" / "build" / "three.module.js"
    low_ram = ram_gib is not None and ram_gib <= 5.0
    recommended_workers = 2 if (low_ram or cpu_count <= 4) else min(4, max(2, cpu_count // 2))

    return {
        "cpu_model": cpu_model,
        "cpu_count": cpu_count,
        "ram_gib": ram_gib,
        "low_ram_host": low_ram,
        "has_cuda_gpu": nvidia_ok,
        "has_wsl_dxg": Path("/dev/dxg").exists(),
        "local_threejs_ready": three_module.exists(),
        "local_threejs_path": str(three_module) if three_module.exists() else None,
        "blender_installed": bool(shutil.which("blender")),
        "recommended_playwright_workers": recommended_workers,
        "recommended_3d_longform_engine": "threejs" if (three_module.exists() and not nvidia_ok) else ("blender" if shutil.which("blender") else "html-canvas"),
        "recommended_blender_scope": "stills, thumbnails, <=3s stingers" if not nvidia_ok else "full 3D + stills",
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

    # Node Playwright + Chromium launch readiness check
    node_pw_ok = False
    node_pw_detail = "node not installed"
    if checks["node"]["installed"]:
        try:
            node_env = {**os.environ, "NODE_PATH": str(REPO_ROOT / "node_modules")}
            npw = subprocess.run(
                [
                    "node",
                    "-e",
                    "const {chromium}=require('playwright');chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader']}).then(b=>b.close()).then(()=>process.exit(0)).catch(e=>{console.error(e.message.split('\\n')[0]);process.exit(1);})",
                ],
                cwd=str(REPO_ROOT),
                env=node_env,
                capture_output=True,
                text=True,
                timeout=12,
                check=False,
            )
            node_pw_ok = npw.returncode == 0
            node_pw_detail = "chromium launch OK" if node_pw_ok else (npw.stderr or npw.stdout or "launch failed").strip().splitlines()[0]
        except Exception as exc:
            node_pw_ok = False
            node_pw_detail = str(exc)
    checks["node_playwright_chromium"] = {"ready": node_pw_ok, "detail": node_pw_detail}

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

    if not node_pw_ok:
        recommendations.append(
            "Install Playwright Chromium & OS shared libs: npm install -D playwright && npx playwright install chromium && sudo npx playwright install-deps chromium"
        )

    if not checks["blender"]["installed"]:
        if prof["is_wsl"]:
            recommendations.append(
                "Blender not found inside WSL2 (optional for hero stills/thumbnails). Install `sudo apt install blender` "
                "or use local Three.js (`node_modules/three`) for fast 10s-10m 3D animations."
            )
        else:
            recommendations.append("Install Blender 3.0+ for 3D stills/thumbnails, or use local Three.js for fast 3D motion.")

    hw = detect_hardware_profile()
    if not hw["local_threejs_ready"]:
        recommendations.append("Run `npm install --save-dev three` so local 3D Three.js animations render offline with zero CDN failures.")
    checks["three_npm_package"] = {"installed": hw["local_threejs_ready"], "path": hw["local_threejs_path"]}

    if not checks["uv"]["installed"]:
        recommendations.append("Install uv (for Blender MCP / Python tools): curl -LsSf https://astral.sh/uv/install.sh | sh")

    return {
        "platform": prof,
        "hardware": hw,
        "tools": checks,
        "core_2d_ready": bool(checks["ffmpeg"]["installed"] and node_ok),
        "browser_3d_ready": bool(checks["ffmpeg"]["installed"] and (node_pw_ok or pw_ok)),
        "threejs_3d_ready": bool(checks["ffmpeg"]["installed"] and node_pw_ok and hw["local_threejs_ready"]),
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
    hw = detect_hardware_profile()
    repos: list[dict[str, str]] = []
    add_later: list[str] = []
    license_notes: list[str] = []

    wants_blender = any(k in goal_norm for k in ("blender", "photoreal", "3d film", "glass", "mesh"))
    wants_still = any(k in goal_norm for k in ("still", "thumbnail", "stinger", "keyframe"))
    prefer_threejs_longform = wants_blender and not wants_still and duration_sec >= 10 and not hw["has_cuda_gpu"] and hw["local_threejs_ready"]

    if wants_blender and not prefer_threejs_longform:
        repos.append({"id": "03", "name": "Blender MCP", "repo": "ahujasid/mcp-for-blender", "install": "claude mcp add blender uvx mcp-for-blender"})
        repos.append({"id": "02", "name": "FFmpeg", "repo": "FFmpeg/FFmpeg", "install": "brew install ffmpeg / apt install ffmpeg"})
        add_later.append("Blender Skills (18: arjun988/blender-skills) for complex rigging/materials")
    elif prefer_threejs_longform or any(k in goal_norm for k in ("3d", "three", "physics", "cube", "planet", "orbit", "browser")) or needs_physics:
        repos.append({"id": "09", "name": "three.js", "repo": "mrdoob/three.js", "install": "npm install --save-dev three"})
        repos.append({"id": "02", "name": "FFmpeg", "repo": "FFmpeg/FFmpeg", "install": "brew install ffmpeg / apt install ffmpeg"})
        if prefer_threejs_longform:
            add_later.append("Blender 5.x (--still-only) for hero thumbnails / 3D stills / <=3s stingers (~12-27s/frame headless CPU vs ~0.3s/frame Three.js).")
        if needs_physics:
            repos.append({"id": "04", "name": "Rapier", "repo": "dimforge/rapier", "install": "npm install @dimforge/rapier3d-compat"})
        if needs_film_look:
            repos.append({"id": "06", "name": "Postprocessing", "repo": "pmndrs/postprocessing", "install": "npm install three postprocessing"})
        add_later.append("Theatre.js (05) for keyframed camera curves; note studio is AGPL-3.0 and repo quiet since 2024.")
    elif any(k in goal_norm for k in ("math", "manim", "equation", "algorithm")):
        repos.append({"id": "13", "name": "Manim", "repo": "ManimCommunity/manim", "install": "pip install manim"})
        repos.append({"id": "02", "name": "FFmpeg", "repo": "FFmpeg/FFmpeg", "install": "brew install ffmpeg / apt install ffmpeg"})
    elif any(k in goal_norm for k in ("remotion", "react video")):
        repos.append({"id": "11", "name": "Remotion", "repo": "remotion-dev/remotion", "install": "npx create-video@latest"})
        repos.append({"id": "12", "name": "Remotion Skills", "repo": "remotion-dev/skills", "install": "npx remotion skills add"})
        repos.append({"id": "02", "name": "FFmpeg", "repo": "FFmpeg/FFmpeg", "install": "brew install ffmpeg / apt install ffmpeg"})
        license_notes.append("Remotion requires a paid company license for larger companies (free for individuals/small teams).")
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
        "hardware_routing": hw,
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
        try:
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-i",
                    str(mp4_path),
                    "-vf",
                    f"fps=6/{max(duration, 1.0):.2f},scale=480:-1,tile=3x2",
                    "-frames:v",
                    "1",
                    str(sheet_path),
                ],
                capture_output=True,
                timeout=180,
                check=False,
            )
        except subprocess.TimeoutExpired:
            pass
        if sheet_path.exists():
            extracted.append(str(sheet_path))

    black_events = 0
    if shutil.which("ffmpeg"):
        try:
            blk = subprocess.run(
                ["ffmpeg", "-i", str(mp4_path), "-vf", "blackdetect=d=0.4:pix_th=0.10", "-an", "-f", "null", "-"],
                capture_output=True, text=True, timeout=180, check=False,
            )
            black_events = len(re.findall(r"black_start:", blk.stderr or ""))
        except subprocess.TimeoutExpired:
            black_events = -1

    checklist = {
        "valid_mp4": probe.get("size_bytes", 0) > 0 and "error" not in probe,
        "universal_yuv420p": probe.get("pix_fmt") == "yuv420p",
        "h264_codec": probe.get("codec") == "h264",
        "black_frame_segments": black_events,
        "extracted_frames_count": len(extracted),
        "multimodal_visual_qa_required": [
            "Read qa_frames/contact_sheet.png and qa_frames/frame_mid.png with read_file to inspect actual pixels.",
            "Confirm zero cut-off text, zero character/bubble overlaps, and clear Shorts bottom 380px / right 140px safe zones.",
        ],
    }

    return {
        "video_path": str(mp4_path),
        "probe": probe,
        "qa_frames": extracted,
        "qa_checklist": checklist,
    }


def _encode_frames_with_audio(
    frames_dir: Path,
    out_mp4: Path,
    fps: int,
    audio_path: Path | None = None,
    duration_sec: float | None = None,
) -> tuple[bool, str]:
    """Encode JPG frames to universal TV-range yuv420p H.264 and mux optional master audio."""
    silent = out_mp4.with_name(out_mp4.stem + "_silent.mp4")
    enc = subprocess.run(
        [
            "ffmpeg", "-y", "-framerate", str(fps), "-i", str(frames_dir / "frame_%04d.jpg"),
            "-vf", "scale=in_range=pc:out_range=tv,format=yuv420p",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-color_range", "tv", "-crf", "18",
            str(silent),
        ],
        capture_output=True, text=True, timeout=300, check=False,
    )
    logs = enc.stderr
    if enc.returncode != 0 or not silent.exists():
        return False, logs

    if audio_path and audio_path.exists():
        mux_cmd = ["ffmpeg", "-y", "-i", str(silent), "-i", str(audio_path)]
        if duration_sec is not None:
            mux_cmd.extend(["-t", str(duration_sec)])
        mux_cmd.extend([
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(out_mp4),
        ])
        mux = subprocess.run(mux_cmd, capture_output=True, text=True, timeout=180, check=False)
        logs = (logs + "\n" + mux.stderr).strip()
        if silent.exists():
            silent.unlink()
        return mux.returncode == 0 and out_mp4.exists(), logs

    if out_mp4.exists():
        out_mp4.unlink()
    silent.rename(out_mp4)
    return True, logs


def _capture_html_frames(
    proj_dir: Path,
    frames_dir: Path,
    width: int,
    height: int,
    duration_sec: float,
    fps: int = 30,
    workers: int = 2,
    resume: bool = False,
) -> tuple[bool, str]:
    """Capture deterministic frames over same-origin HTTP using fast canvas.toDataURL or screenshot fallback."""
    if not resume and frames_dir.exists():
        for old_f in frames_dir.glob("frame_*.jpg"):
            old_f.unlink()
    frames_dir.mkdir(parents=True, exist_ok=True)
    node_env = {**os.environ, "NODE_PATH": str(REPO_ROOT / "node_modules")}
    hw = detect_hardware_profile()
    total = max(1, int(round(duration_sec * fps)))
    workers = max(1, min(6, workers))
    if hw["low_ram_host"]:
        workers = min(workers, hw["recommended_playwright_workers"])
    resume_js = "true" if resume else "false"
    repo_root_js = json.dumps(str(REPO_ROOT))
    proj_root_js = json.dumps(str(proj_dir))
    capture_js = (
        "const { chromium } = require('playwright'); const fs = require('fs'); const http = require('http'); const path = require('path');"
        "const mime = { '.html': 'text/html', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.json': 'application/json', '.js': 'application/javascript', '.mjs': 'application/javascript', '.css': 'text/css', '.svg': 'image/svg+xml' };"
        f"const PROJ_ROOT = {proj_root_js}, REPO_ROOT = {repo_root_js};"
        "const srv = http.createServer((req, res) => {"
        "  const rel = decodeURIComponent(req.url.split('?')[0].replace(/^\\//, '') || 'index.html');"
        "  let fp = path.resolve(PROJ_ROOT, rel);"
        "  if (!fp.startsWith(PROJ_ROOT) || !fs.existsSync(fp)) {"
        "    const repoFp = path.resolve(REPO_ROOT, rel);"
        "    if (repoFp.startsWith(REPO_ROOT) && fs.existsSync(repoFp)) fp = repoFp;"
        "  }"
        "  if ((!fp.startsWith(PROJ_ROOT) && !fp.startsWith(REPO_ROOT)) || !fs.existsSync(fp)) { res.writeHead(404); return res.end(); }"
        "  res.writeHead(200, { 'Content-Type': mime[path.extname(fp).toLowerCase()] || 'application/octet-stream' });"
        "  fs.createReadStream(fp).pipe(res);"
        "});"
        "(async () => {"
        " await new Promise((r) => srv.listen(0, '127.0.0.1', r));"
        " const port = srv.address().port;"
        f" const fps = {fps}, total = {total}, WORKERS = {workers}, RESUME = {resume_js};"
        " const chunk = Math.ceil(total / WORKERS);"
        " const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--disable-dev-shm-usage'] });"
        " await Promise.all(Array.from({ length: WORKERS }, async (_, w) => {"
        f"   const page = await browser.newPage({{ viewport: {{ width: {width}, height: {height} }} }});"
        "   await p_goto(page, port);"
        "   const hasStage = await page.evaluate(() => Boolean(document.getElementById('stage') && document.getElementById('stage').toDataURL));"
        "   const s = w * chunk, e = Math.min(total, s + chunk);"
        "   for (let i = s; i < e; i++) {"
        f"     const outPath = `{frames_dir.name}/frame_${{String(i).padStart(4, '0')}}.jpg`;"
        "     if (RESUME && fs.existsSync(outPath) && fs.statSync(outPath).size > 1024) continue;"
        "     const ts = i / fps;"
        "     if (hasStage) {"
        "       const dataUrl = await page.evaluate((t) => { window.__renderAtTime && window.__renderAtTime(t); return document.getElementById('stage').toDataURL('image/jpeg', 0.94); }, ts);"
        "       const b64 = dataUrl.slice(dataUrl.indexOf(',') + 1);"
        "       fs.writeFileSync(outPath, Buffer.from(b64, 'base64'));"
        "     } else {"
        "       await page.evaluate((t) => window.__renderAtTime && window.__renderAtTime(t), ts);"
        "       await page.screenshot({ path: outPath, type: 'jpeg', quality: 94 });"
        "     }"
        "   }"
        "   await page.close();"
        " }));"
        " await browser.close(); srv.close();"
        "})();"
        "async function p_goto(page, port) {"
        "  await page.goto(`http://127.0.0.1:${port}/index.html`);"
        "  await page.waitForFunction(() => (window.__PLATES_READY === undefined || window.__PLATES_READY === true) && (window.__SCENE_READY === undefined || window.__SCENE_READY === true), null, { timeout: 15000 });"
        "  await page.evaluate(() => { window.__manualMode = true; });"
        "}"
    )
    try:
        cap = subprocess.run(
            ["node", "-e", capture_js],
            cwd=str(proj_dir), env=node_env, capture_output=True, text=True, timeout=7200, check=False,
        )
        logs = (cap.stdout + "\n" + cap.stderr).strip()
        return cap.returncode == 0 and any(frames_dir.glob("frame_*.jpg")), logs
    except subprocess.TimeoutExpired:
        return False, "Playwright frame capture timed out after 7200s."


def synthesize_script_audio(project_name: str, duration_sec: float | None = None) -> dict[str, Any]:
    """Generate synced multi-voice neural narration (edge-tts) + audible ducked score (-14 LUFS) from scene-spec.json."""
    slug = _safe_slug(project_name)
    proj_dir = (RENDERS_DIR / slug).resolve()
    spec_path = proj_dir / "scene-spec.json"
    if not spec_path.exists():
        raise FileNotFoundError(f"scene-spec.json not found in {proj_dir}")
    if not shutil.which("ffmpeg"):
        return {"status": "blocked_missing_ffmpeg"}

    edge_check = subprocess.run([sys.executable, "-m", "edge_tts", "--version"], capture_output=True, text=True, check=False)
    if edge_check.returncode != 0:
        return {"status": "missing_edge_tts", "note": "Install edge-tts (pip3 install --user --break-system-packages edge-tts) for spoken narration."}

    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    scenes = spec.get("scenes") or []
    full_dur = float(duration_sec or spec.get("format", {}).get("full_duration_sec", 10.0))
    vo_dir = proj_dir / "vo_tracks"
    vo_dir.mkdir(parents=True, exist_ok=True)
    custom_cues_path = vo_dir / "cues.json"
    if (proj_dir / "build_voiceover.py").exists() and custom_cues_path.exists():
        try:
            existing_cues = json.loads(custom_cues_path.read_text(encoding="utf-8"))
            if isinstance(existing_cues, list) and len(existing_cues) > len(scenes):
                vo_src = proj_dir / "vo_120s.wav"
                master_out = proj_dir / "audio_master.wav"
                return {
                    "preserved_custom_cues": True,
                    "cue_count": len(existing_cues),
                    "audio_master": str(vo_src if vo_src.exists() else master_out),
                    "cues_json": str(custom_cues_path),
                }
        except Exception:
            pass

    hindi_markers = ("chahiye", "kisliye", "kya", "bhai", "arey", "rupee", "paisa")
    speakers_seen: list[str] = []
    alt_voices = ["en-US-GuyNeural", "en-US-AndrewNeural", "en-US-EricNeural"]
    is_essay = full_dur >= 120.0
    rate_flag = "+2%" if is_essay else "+8%"
    pitch_flag = "-3Hz" if is_essay else "+0Hz"

    raw_recs: list[dict[str, Any]] = []
    for idx, sc in enumerate(scenes):
        txt = re.sub(r"[*_`]+", "", str(sc.get("vo_text") or sc.get("overlay_text") or "")).strip()
        if not txt:
            continue
        spk = str(sc.get("speaker") or "NARRATOR").strip()
        if spk not in speakers_seen:
            speakers_seen.append(spk)
        a0 = float(sc.get("act_start", sc.get("start_sec", 0.0)))
        a1 = float(sc.get("act_end", sc.get("end_sec", max(a0 + 2.0, full_dur))))
        if any(tok in txt.lower() for tok in hindi_markers):
            voice = "hi-IN-MadhurNeural"
        elif spk.upper() in ("NARRATOR", "SYSTEM", "VOICE"):
            voice = "en-US-AndrewMultilingualNeural" if is_essay else "en-US-ChristopherNeural"
        else:
            voice = alt_voices[(speakers_seen.index(spk)) % len(alt_voices)]

        cid = f"cue_{idx+1:03d}"
        mp3 = vo_dir / f"{cid}.mp3"
        wav = vo_dir / f"{cid}.wav"
        if not (mp3.exists() and mp3.stat().st_size > 1000):
            for _attempt in range(3):
                tts_run = subprocess.run(
                    [sys.executable, "-m", "edge_tts", "--voice", voice, f"--rate={rate_flag}", f"--pitch={pitch_flag}", "--text", txt, "--write-media", str(mp3)],
                    capture_output=True, text=True, check=False,
                )
                if tts_run.returncode == 0 and mp3.exists() and mp3.stat().st_size > 1000:
                    break
        if not mp3.exists() or mp3.stat().st_size == 0:
            continue
        af = "silenceremove=start_periods=1:start_threshold=-45dB:detection=peak,areverse,silenceremove=start_periods=1:start_threshold=-45dB:detection=peak,areverse"
        subprocess.run(["ffmpeg", "-y", "-i", str(mp3), "-af", af, "-ar", "48000", "-ac", "2", str(wav)], capture_output=True, check=False)
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(wav)], text=True).strip())
        words = txt.split()
        raw_recs.append({
            "id": cid, "speaker": spk, "voice": voice, "act_start": a0, "act_end": a1,
            "wav": str(wav), "dur": dur, "caption": txt, "highlight": words[-1] if words else "",
            "tag": str(sc.get("act_title") or sc.get("chapter_label") or spk).upper()[:34], "accent": "#F59E0B" if is_essay else "#38BDF8",
        })

    if not raw_recs:
        return {"status": "no_spoken_cues"}

    # Pack cues sequentially inside each act [act_start, act_end] so voices never overlap
    cues_out: list[dict[str, Any]] = []
    act_keys = []
    for r in raw_recs:
        k = (r["act_start"], r["act_end"])
        if k not in act_keys:
            act_keys.append(k)
    for a0, a1 in act_keys:
        grp = [r for r in raw_recs if (r["act_start"], r["act_end"]) == (a0, a1)]
        budget = max(1.0, a1 - a0 - 0.5)
        sum_d = sum(r["dur"] for r in grp)
        gap = 0.25 if len(grp) > 1 else 0.0
        if sum_d + gap * max(0, len(grp) - 1) > budget:
            tempo = min(1.38, sum_d / max(0.8, budget - 0.2 * max(0, len(grp) - 1)))
            for r in grp:
                fit_wav = Path(r["wav"]).with_name(Path(r["wav"]).stem + "_fit.wav")
                subprocess.run(["ffmpeg", "-y", "-i", r["wav"], "-af", f"atempo={tempo:.3f}", "-ar", "48000", "-ac", "2", str(fit_wav)], capture_output=True, check=False)
                r["wav"] = str(fit_wav)
                r["dur"] = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(fit_wav)], text=True).strip())
        cur = a0 + 0.3
        spare = max(0.12, (budget - sum(r["dur"] for r in grp)) / max(1, len(grp)))
        for idx_g, r in enumerate(grp):
            if idx_g > 0:
                cur += min(0.55, spare * 0.85)
            r["start_s"] = round(cur, 3)
            cur += r["dur"]
            r["end_s"] = round(cur, 3)
            cues_out.append(r)

    (vo_dir / "cues.json").write_text(json.dumps(cues_out, indent=2), encoding="utf-8")

    vo_wav = proj_dir / "vo_master.wav"
    inputs = ["-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo:d={full_dur}"]
    filters, labels = [], ["[0:a]"]
    for i, c in enumerate(cues_out, start=1):
        inputs.extend(["-i", c["wav"]])
        ms = int(round(c["start_s"] * 1000))
        filters.append(f"[{i}:a]adelay={ms}|{ms},apad=whole_dur={full_dur}[v{i}]")
        labels.append(f"[v{i}]")
    filters.append(f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0:duration=first,alimiter=limit=0.95[vo]")
    subprocess.run(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(filters), "-map", "[vo]", "-ar", "48000", "-ac", "2", str(vo_wav)], capture_output=True, check=True)

    # Audible warm tanpura/harmonic drone (146.83Hz D3 + 220Hz A3 + 293.66Hz D4) ducked -9dB under VO at -14 LUFS
    out_master = proj_dir / "audio_master.wav"
    fc = (
        f"sine=f=146.83:r=48000:d={full_dur}[s1];"
        f"sine=f=220.0:r=48000:d={full_dur}[s2];"
        f"sine=f=293.66:r=48000:d={full_dur}[s3];"
        f"[s1][s2][s3]amix=inputs=3:normalize=0,volume=0.14[bg];"
        f"[1:a]volume=1.35,asplit=2[vosc][vomix];"
        f"[bg][vosc]sidechaincompress=threshold=0.025:ratio=6:attack=35:release=320:makeup=1[bgd];"
        f"[bgd][vomix]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[out]"
    )
    subprocess.run(["ffmpeg", "-y", "-i", str(vo_wav), "-i", str(vo_wav), "-filter_complex", fc, "-map", "[out]", "-ar", "48000", "-ac", "2", str(out_master)], capture_output=True, check=True)
    return {"status": "ok", "cues_count": len(cues_out), "cues_path": str(vo_dir / "cues.json"), "audio_master": str(out_master)}


def render_10s_test(project_name: str, duration_sec: int = 10) -> dict[str, Any]:
    """
    Render a 10s test (or 5s Blender test) for a scaffolded project.

    Priority:
    1. Project's own `render.sh` (runs headless Chromium/Three.js, HyperFrames, or Blender).
    2. Shared Playwright capture + automatic edge-tts synced audio (`audio_master.wav`).
    3. FFmpeg safe-zone wireframe preview fallback when Chromium/Blender isn't wired.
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

    audio_master = proj_dir / "audio_master.wav"
    if not audio_master.exists() and spec_path.exists() and not render_sh.exists():
        try:
            synthesize_script_audio(slug)
        except Exception:
            pass

    engine_used = "unknown"
    logs = ""
    if out_mp4.exists():
        out_mp4.unlink()

    if render_sh.exists() and os.name != "nt":
        proc = subprocess.run(
            ["bash", str(render_sh), str(duration_sec)],
            cwd=str(proj_dir), capture_output=True, text=True, timeout=180, check=False,
        )
        logs = (proc.stdout + "\n" + proc.stderr).strip()
        if proc.returncode == 0 and out_mp4.exists():
            engine_used = "project_render_sh"

    index_html = proj_dir / "index.html"
    node_env = {**os.environ, "NODE_PATH": str(REPO_ROOT / "node_modules")}
    if not out_mp4.exists() and index_html.exists() and shutil.which("node"):
        pw_check = subprocess.run(["node", "-e", "require('playwright')"], cwd=str(REPO_ROOT), env=node_env, capture_output=True, check=False)
        if pw_check.returncode == 0:
            frames_dir = proj_dir / "frames"
            ok_cap, cap_log = _capture_html_frames(proj_dir, frames_dir, width, height, float(duration_sec), fps=fps, workers=2)
            logs = (logs + "\n" + cap_log).strip()
            if ok_cap:
                ok_enc, enc_log = _encode_frames_with_audio(frames_dir, out_mp4, fps, audio_master if audio_master.exists() else None, float(duration_sec))
                logs = (logs + "\n" + enc_log).strip()
                if ok_enc:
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


def _parse_ts_sec(raw: str) -> float:
    parts = [float(p) for p in raw.strip().split(":")]
    if len(parts) == 2:
        return parts[0] * 60.0 + parts[1]
    if len(parts) == 3:
        return parts[0] * 3600.0 + parts[1] * 60.0 + parts[2]
    return float(parts[0])


def _parse_script_markdown(text: str) -> dict[str, Any]:
    """Parse both timestamped speaker scripts AND [0:00 - 0:12] ACT + Visual/SFX/VO narrative scripts."""
    meta: dict[str, str] = {}
    scenes: list[dict[str, Any]] = []
    speakers: list[str] = []
    cursor_sec = 0.0

    act_re = re.compile(r"^\[(\d+:\d+(?:\.\d+)?)\s*[-–—]\s*(\d+:\d+(?:\.\d+)?)\]\s*(.+)$")
    ts_range_re = re.compile(r"^(\d+:\d+(?:\.\d+)?)\s*[-–— ]\s*(\d+:\d+(?:\.\d+)?)\s*\|\s*(.+)$")
    ts_single_re = re.compile(r"^(\d+:\d+(?:\.\d+)?)\s*\|\s*(.+)$")
    speaker_re = re.compile(r"^([A-Za-z0-9 _.-]{1,24}):\s*(.+)$")

    current_act: dict[str, Any] | None = None

    def _flush_act() -> None:
        nonlocal cursor_sec, current_act
        if not current_act:
            return
        a0, a1 = current_act["start_sec"], current_act["end_sec"]
        vo_raw = re.sub(r"[*_]+", "", current_act.get("vo", "")).strip()
        vis = re.sub(r"[*_]+", "", current_act.get("visual", "")).strip()
        title_act = re.sub(r"[*_]+", "", current_act["title"]).strip()
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z\"'])", vo_raw) if s.strip()] if vo_raw else []
        if not sentences:
            sentences = [title_act]
        step = max(1.5, (a1 - a0) / max(1, len(sentences)))
        for idx_s, sent in enumerate(sentences):
            s0 = round(a0 + idx_s * step, 2)
            s1 = round(a1 if idx_s == len(sentences) - 1 else min(a1, a0 + (idx_s + 1) * step), 2)
            scenes.append({
                "id": f"beat_{len(scenes)+1:02d}",
                "chapter_label": title_act[:40] if idx_s == 0 else sent[:40],
                "start_sec": s0,
                "end_sec": s1,
                "act_start": a0,
                "act_end": a1,
                "act_title": title_act,
                "speaker": "NARRATOR",
                "overlay_text": sent,
                "vo_text": sent,
                "visual": vis,
                "sfx": current_act.get("sfx", ""),
            })
        cursor_sec = max(cursor_sec, a1)
        current_act = None

    in_vo_block = False
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("```") or line == "---" or line.startswith(">") or line.startswith("<!--"):
            in_vo_block = False
            continue
        # Strip markdown headings & bold/bullet markers cleanly so nested markdown templates parse uniformly
        md_clean = re.sub(r"^#{1,6}\s+", "", line)
        md_clean = re.sub(r"^(?:[-*]|\d+\.)\s+", "", md_clean)
        md_clean = md_clean.replace("**", "").strip()

        if line.startswith("# ") and "title" not in meta:
            meta["title"] = md_clean
            continue

        m_act = act_re.match(md_clean)
        if m_act:
            in_vo_block = False
            _flush_act()
            current_act = {
                "start_sec": _parse_ts_sec(m_act.group(1)),
                "end_sec": _parse_ts_sec(m_act.group(2)),
                "title": m_act.group(3).strip(),
                "visual": "", "sfx": "", "vo": "",
            }
            continue

        if line.startswith("#") and current_act is None:
            continue

        if current_act is not None:
            low = md_clean.lower()
            if low.startswith(("visual prompt:", "visual:")):
                in_vo_block = False
                current_act["visual"] = (current_act["visual"] + " " + md_clean.split(":", 1)[1].strip()).strip()
                continue
            if low.startswith(("ambient audio:", "sfx:")):
                in_vo_block = False
                current_act["sfx"] = (current_act["sfx"] + " " + md_clean.split(":", 1)[1].strip()).strip()
                continue
            if re.match(r"^(?:vo|narrator(?:\s*\([^)]*\))?)\s*:", low):
                in_vo_block = True
                rest = md_clean.split(":", 1)[1].strip().strip('"').strip("'")
                if rest:
                    current_act["vo"] = (current_act["vo"] + " " + rest).strip()
                continue
            if in_vo_block:
                current_act["vo"] = (current_act["vo"] + " " + md_clean.strip('"').strip("'")).strip()
                continue

        if re.match(r"^(title|keyword|target_keyword|aspect_ratio|style|characters|tone|duration|visual style)\s*:", md_clean, re.I) and "|" not in md_clean:
            k, v = md_clean.split(":", 1)
            meta[k.strip().lower()] = re.sub(r"[*_]+", "", v).strip().strip('"').strip("'")
            continue

        clean = re.sub(r"^(?:[-*]|\d+\.)\s+", "", line)
        start_s: float | None = None
        end_s: float | None = None
        body = clean

        m_range = ts_range_re.match(clean)
        m_single = ts_single_re.match(clean)
        if m_range:
            start_s = _parse_ts_sec(m_range.group(1))
            end_s = _parse_ts_sec(m_range.group(2))
            body = m_range.group(3).strip()
        elif m_single:
            start_s = _parse_ts_sec(m_single.group(1))
            body = m_single.group(2).strip()

        speaker = ""
        dialogue = body
        m_spk = speaker_re.match(body)
        if m_spk:
            speaker = m_spk.group(1).strip()
            dialogue = m_spk.group(2).strip().strip('"').strip("'")
            if speaker and speaker not in speakers:
                speakers.append(speaker)
        else:
            dialogue = body.strip().strip('"').strip("'")

        if not dialogue:
            continue

        word_count = max(1, len(dialogue.split()))
        dur = max(2.2, round(word_count / 2.3 + 0.6, 1))
        if start_s is None:
            start_s = round(cursor_sec, 2)
        if end_s is None:
            end_s = round(start_s + dur, 2)
        cursor_sec = max(cursor_sec, end_s)

        idx = len(scenes) + 1
        label = f"{speaker}: {dialogue[:32]}" if speaker else dialogue[:36]
        scenes.append({
            "id": f"beat_{idx:02d}",
            "chapter_label": label,
            "start_sec": start_s,
            "end_sec": end_s,
            "speaker": speaker or "NARRATOR",
            "overlay_text": dialogue,
            "vo_text": dialogue,
        })

    _flush_act()
    if not scenes:
        raise ValueError("No dialogue or beat lines found in script.md.")

    return {"meta": meta, "speakers": speakers, "scenes": scenes, "total_sec": round(cursor_sec, 2)}


def _build_threejs_script_html(spec: dict[str, Any]) -> str:
    """Build a Three.js 3D Conversation Stage HTML renderer driven by local node_modules/three & vo_tracks/cues.json."""
    w = int(spec["format"]["width"])
    h = int(spec["format"]["height"])
    dur = float(spec["format"]["full_duration_sec"])
    scenes_json = json.dumps(spec["scenes"])
    speakers = spec.get("speakers") or []
    s0 = json.dumps(speakers[0] if len(speakers) > 0 else "HERO")
    s1 = json.dumps(speakers[1] if len(speakers) > 1 else "COUNTERPART")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>{spec["title"]}</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{ width: {w}px; height: {h}px; overflow: hidden; background: #0B0F17; font-family: system-ui, sans-serif; }}
    canvas {{ position: fixed; inset: 0; width: {w}px; height: {h}px; display: block; }}
  </style>
</head>
<body>
  <canvas id="stage" width="{w}" height="{h}"></canvas>
  <script type="module">
    import * as THREE from '/node_modules/three/build/three.module.js';
    const W = {w}, H = {h}, DURATION = {dur};
    const SCENES = {scenes_json};
    const SPEAKER_A = {s0}, SPEAKER_B = {s1};
    let AUDIO_CUES = [];
    window.__SCENE_READY = false;
    fetch('vo_tracks/cues.json').then((r) => (r.ok ? r.json() : [])).then((d) => {{ if (Array.isArray(d)) AUDIO_CUES = d; }}).catch(() => {{}}).finally(() => {{ window.__SCENE_READY = true; }});

    const stageCanvas = document.getElementById('stage');
    const ctx2d = stageCanvas.getContext('2d');
    const glCanvas = document.createElement('canvas');
    glCanvas.width = W; glCanvas.height = H;
    const renderer = new THREE.WebGLRenderer({{ canvas: glCanvas, antialias: true, preserveDrawingBuffer: true }});
    renderer.setSize(W, H, false);
    renderer.shadowMap.enabled = true;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.18;

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x0b101b);
    scene.fog = new THREE.FogExp2(0x0b101b, 0.055);
    const camera = new THREE.PerspectiveCamera(40, W / H, 0.1, 100);

    const hemi = new THREE.HemisphereLight(0xffe7c2, 0x162238, 0.75);
    scene.add(hemi);
    const keyLight = new THREE.SpotLight(0xffb454, 48, 22, 0.72, 0.5, 1.4);
    keyLight.position.set(1.8, 4.6, 3.2);
    keyLight.castShadow = true;
    scene.add(keyLight);
    const rimLight = new THREE.PointLight(0x38bdf8, 18, 16);
    rimLight.position.set(-2.5, 2.8, -1.6);
    scene.add(rimLight);

    const floor = new THREE.Mesh(new THREE.PlaneGeometry(24, 24), new THREE.MeshStandardMaterial({{ color: 0x151c2c, roughness: 0.75 }}));
    floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true;
    scene.add(floor);
    const table = new THREE.Mesh(new THREE.BoxGeometry(1.8, 0.1, 1.1), new THREE.MeshStandardMaterial({{ color: 0x6b3e26, roughness: 0.4 }}));
    table.position.set(0, 0.85, 0); table.castShadow = true; table.receiveShadow = true;
    scene.add(table);

    function makePuppet(shirtHex, skinHex, apron) {{
      const g = new THREE.Group();
      const body = new THREE.Mesh(new THREE.CapsuleGeometry(0.24, 0.62, 10, 20), new THREE.MeshStandardMaterial({{ color: shirtHex, roughness: 0.6 }}));
      body.position.y = 0.72; body.castShadow = true; g.add(body);
      const headGroup = new THREE.Group();
      headGroup.position.set(0, 1.38, 0);
      const head = new THREE.Mesh(new THREE.SphereGeometry(0.22, 24, 24), new THREE.MeshStandardMaterial({{ color: skinHex, roughness: 0.5 }}));
      head.castShadow = true; headGroup.add(head);
      const eyeM = new THREE.MeshBasicMaterial({{ color: 0x0f172a }});
      const eyeL = new THREE.Mesh(new THREE.SphereGeometry(0.028, 12, 12), eyeM); eyeL.position.set(-0.075, 0.03, 0.195);
      const eyeR = eyeL.clone(); eyeR.position.x = 0.075;
      const jaw = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.03, 0.05), new THREE.MeshStandardMaterial({{ color: 0x991b1b }}));
      jaw.position.set(0, -0.075, 0.195);
      headGroup.add(eyeL, eyeR, jaw);
      g.add(headGroup);
      const armR = new THREE.Mesh(new THREE.CapsuleGeometry(0.06, 0.42, 8, 12), new THREE.MeshStandardMaterial({{ color: shirtHex, roughness: 0.6 }}));
      armR.position.set(0.32, 0.88, 0.08); g.add(armR);
      if (apron) {{
        const bow = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.05, 0.04), new THREE.MeshStandardMaterial({{ color: 0xef4444 }}));
        bow.position.set(0, 1.12, 0.22); g.add(bow);
      }}
      return {{ root: g, headGroup, eyeL, eyeR, jaw, armR }};
    }}

    const actorA = makePuppet(0x2563eb, 0xf2c29b, false);
    actorA.root.position.set(-0.78, 0.18, 0.15); actorA.root.rotation.y = 0.55;
    scene.add(actorA.root);
    const actorB = makePuppet(0xf8fafc, 0xebba94, true);
    actorB.root.position.set(0.85, 0.18, -0.2); actorB.root.rotation.y = -0.62;
    scene.add(actorB.root);

    window.__renderAtTime = function (tSec) {{
      const t = Math.max(0, Math.min(DURATION, tSec));
      const idx = Math.max(0, SCENES.findIndex(s => t >= s.start_sec && t <= s.end_sec));
      const sc = SCENES[idx] || SCENES[0];
      const cue = AUDIO_CUES.find(c => t >= (c.start_s || 0) - 0.1 && t <= (c.end_s || 0) + 0.35) || AUDIO_CUES.filter(c => (c.start_s || 0) <= t).pop();
      const spk = (cue && cue.speaker) || sc.speaker || SPEAKER_A;
      const talk = Boolean(cue && t >= (cue.start_s || 0) && t <= (cue.end_s || 0));
      const isB = spk === SPEAKER_B;

      actorA.jaw.scale.y = (talk && !isB) ? (1.0 + Math.abs(Math.sin(t * 22)) * 2.2) : 0.6;
      actorB.jaw.scale.y = (talk && isB) ? (1.0 + Math.abs(Math.sin(t * 22)) * 2.2) : 0.6;
      actorA.headGroup.rotation.y = isB ? 0.18 : Math.sin(t * 2.5) * 0.1;
      actorB.headGroup.rotation.y = isB ? Math.sin(t * 3.1) * 0.12 : -0.18;
      actorA.armR.rotation.x = (!isB && talk) ? -0.9 + Math.sin(t * 7) * 0.3 : -0.25;
      actorB.armR.rotation.x = (isB && talk) ? -1.1 + Math.sin(t * 6) * 0.25 : -0.2;

      const shot = (idx % 3);
      if (shot === 0) {{ camera.position.set(Math.sin(t * 0.4) * 0.35, 1.95, 4.1); camera.lookAt(0, 1.25, 0); }}
      else if (isB) {{ camera.position.set(-0.25, 1.65, 2.35); camera.lookAt(0.75, 1.45, -0.15); }}
      else {{ camera.position.set(0.25, 1.65, 2.45); camera.lookAt(-0.72, 1.45, 0.1); }}

      renderer.render(scene, camera);
      ctx2d.clearRect(0, 0, W, H);
      ctx2d.drawImage(glCanvas, 0, 0);

      const safeLeft = 64, safeTop = H > W ? 210 : 54, maxW = W > H ? 1200 : 840;
      const tag = (cue && cue.tag) || sc.chapter_label || 'SCENE';
      ctx2d.fillStyle = isB ? '#F59E0B' : '#38BDF8';
      ctx2d.font = '800 26px system-ui, sans-serif';
      ctx2d.fillText(String(tag).toUpperCase(), safeLeft, safeTop);

      const cap = (cue && (cue.caption || cue.text)) || sc.overlay_text || '';
      ctx2d.font = '800 40px system-ui, sans-serif';
      ctx2d.textAlign = 'center';
      const capX = H > W ? 490 : W * 0.5;
      const capY = H > W ? 1420 : H - 96;
      ctx2d.lineWidth = 8; ctx2d.strokeStyle = 'rgba(2,6,23,0.92)';
      ctx2d.strokeText(cap.slice(0, 64), capX, capY, maxW);
      ctx2d.fillStyle = '#F8FAFC';
      ctx2d.fillText(cap.slice(0, 64), capX, capY, maxW);
      ctx2d.textAlign = 'left';
    }};
    const t0 = performance.now();
    (function tick(now) {{ if (!window.__manualMode) {{ window.__renderAtTime(((now - t0) / 1000) % DURATION); requestAnimationFrame(tick); }} }})(performance.now());
  </script>
</body>
</html>
"""


def _build_script_html(spec: dict[str, Any], style_mode: str) -> str:
    """Build a deterministic HTML5 Canvas/CSS/Three.js renderer driven by scene-spec.json."""
    w = int(spec["format"]["width"])
    h = int(spec["format"]["height"])
    dur = float(spec["format"]["full_duration_sec"])
    scenes_json = json.dumps(spec["scenes"])
    speakers = spec.get("speakers") or []
    s0 = speakers[0] if len(speakers) > 0 else "CHAR A"
    s1 = speakers[1] if len(speakers) > 1 else "CHAR B"

    if style_mode == "3d":
        return _build_threejs_script_html(spec)

    if style_mode in ("2char-comedy", "stickman"):
        two_chars = "true" if (style_mode == "2char-comedy" or len(speakers) >= 2) else "false"
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>{spec["title"]}</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{ width: {w}px; height: {h}px; overflow: hidden; background: #FDFDFC; font-family: system-ui, -apple-system, sans-serif; }}
    canvas {{ display: block; width: {w}px; height: {h}px; }}
  </style>
</head>
<body>
  <canvas id="stage" width="{w}" height="{h}"></canvas>
  <script>
    const W = {w}, H = {h}, DURATION = {dur};
    const SCENES = {scenes_json};
    const TWO_CHARS = {two_chars};
    const SPEAKER_A = {json.dumps(s0)}, SPEAKER_B = {json.dumps(s1)};
    const canvas = document.getElementById('stage');
    const ctx = canvas.getContext('2d');

    function drawPaper() {{
      ctx.fillStyle = '#FDFDFC';
      ctx.fillRect(0, 0, W, H);
      ctx.strokeStyle = 'rgba(76,90,105,0.045)';
      ctx.lineWidth = 1;
      const limitY = H > W ? 1420 : 860;
      for (let x = 0; x <= W; x += 64) {{ ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, limitY); ctx.stroke(); }}
      for (let y = 0; y <= limitY; y += 64) {{ ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }}
      ctx.strokeStyle = '#CBD5E1'; ctx.lineWidth = 4;
      const floorY = H > W ? 1180 : 820;
      ctx.beginPath(); ctx.moveTo(80, floorY); ctx.lineTo(W - 140, floorY); ctx.stroke();
      return floorY;
    }}

    function drawActor(x, groundY, opts) {{
      const {{ lean = 0, armR = 0.6, armL = 2.4, accent = '#2563EB', mood = 'calm', facing = 1, badge = 'a' }} = opts;
      ctx.save();
      ctx.translate(x, groundY);
      // Ground shadow
      ctx.fillStyle = 'rgba(15,23,42,0.12)';
      ctx.beginPath(); ctx.ellipse(0, 4, 62, 12, 0, 0, Math.PI * 2); ctx.fill();

      ctx.strokeStyle = '#1E293B'; ctx.fillStyle = '#FDFDFC'; ctx.lineWidth = 7; ctx.lineCap = 'round';
      // Legs
      ctx.beginPath(); ctx.moveTo(-32, 0); ctx.lineTo(lean * 8 - 10, -135); ctx.moveTo(32, 0); ctx.lineTo(lean * 8 + 10, -135); ctx.stroke();
      const sx = lean * 22, sy = -275;
      // Clothed torso silhouette (hoodie/jacket fill instead of bare 1-line stick)
      ctx.fillStyle = accent;
      ctx.beginPath();
      ctx.moveTo(lean * 8 - 28, -135); ctx.lineTo(sx - 34, sy + 6);
      ctx.quadraticCurveTo(sx, sy - 6, sx + 34, sy + 6);
      ctx.lineTo(lean * 8 + 28, -135); ctx.closePath();
      ctx.fill(); ctx.stroke();
      // Sleeves/arms
      ctx.beginPath();
      ctx.moveTo(sx - 28, sy + 16); ctx.lineTo(sx + Math.cos(armL) * 95, sy + 16 + Math.sin(armL) * 95);
      ctx.moveTo(sx + 28, sy + 16); ctx.lineTo(sx + Math.cos(armR) * 105, sy + 16 + Math.sin(armR) * 105);
      ctx.stroke();
      // Head
      const hx = sx + lean * 6, hy = sy - 54;
      ctx.fillStyle = '#FDFDFC';
      ctx.beginPath(); ctx.arc(hx, hy, 48, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.strokeStyle = accent; ctx.lineWidth = 7;
      ctx.beginPath();
      if (badge === 'a') {{ ctx.moveTo(hx - 40, hy - 28); ctx.lineTo(hx + 52 * facing, hy - 28); }}
      else {{ ctx.moveTo(hx - 10, hy - 46); ctx.lineTo(hx - 20, hy - 74); ctx.moveTo(hx + 8, hy - 46); ctx.lineTo(hx + 22, hy - 76); }}
      ctx.stroke();
      ctx.fillStyle = '#1E293B'; ctx.strokeStyle = '#1E293B'; ctx.lineWidth = 5;
      const eo = 10 * facing;
      if (mood === 'shock') {{
        ctx.beginPath(); ctx.arc(hx - 12 + eo, hy - 6, 11, 0, Math.PI * 2); ctx.stroke();
        ctx.beginPath(); ctx.arc(hx + 16 + eo, hy - 6, 11, 0, Math.PI * 2); ctx.stroke();
        ctx.beginPath(); ctx.ellipse(hx + eo, hy + 20, 10, 14, 0, 0, Math.PI * 2); ctx.stroke();
      }} else if (mood === 'proud') {{
        ctx.beginPath(); ctx.ellipse(hx - 12 + eo, hy - 6, 4.5, 8, 0, 0, Math.PI * 2); ctx.fill();
        ctx.beginPath(); ctx.ellipse(hx + 14 + eo, hy - 6, 4.5, 8, 0, 0, Math.PI * 2); ctx.fill();
        ctx.beginPath(); ctx.arc(hx + eo, hy + 10, 16, 0.1 * Math.PI, 0.9 * Math.PI); ctx.stroke();
      }} else {{
        ctx.beginPath(); ctx.ellipse(hx - 12 + eo, hy - 6, 4.5, 8, 0, 0, Math.PI * 2); ctx.fill();
        ctx.beginPath(); ctx.ellipse(hx + 14 + eo, hy - 6, 4.5, 8, 0, 0, Math.PI * 2); ctx.fill();
        ctx.beginPath(); ctx.moveTo(hx - 10 + eo, hy + 16); ctx.lineTo(hx + 14 + eo, hy + 16); ctx.stroke();
      }}
      ctx.restore();
    }}

    function drawBubble(speaker, text, accent, isB) {{
      const bw = Math.min(840, W - 220), bh = 220;
      const x = isB ? Math.max(80, W - bw - 160) : 80;
      const y = H > W ? 230 : 80;
      ctx.save();
      ctx.fillStyle = '#FFFFFF'; ctx.strokeStyle = accent; ctx.lineWidth = 6;
      ctx.beginPath(); ctx.roundRect(x, y, bw, bh, 26); ctx.fill(); ctx.stroke();
      ctx.fillStyle = accent; ctx.font = '800 30px system-ui, sans-serif';
      ctx.fillText(speaker, x + 32, y + 54);
      ctx.fillStyle = '#0F172A'; ctx.font = '800 40px system-ui, sans-serif';
      const words = text.split(' ');
      let line1 = '', line2 = '';
      for (const word of words) {{
        if ((line1 + ' ' + word).trim().length <= 28) line1 = (line1 + ' ' + word).trim();
        else line2 = (line2 + ' ' + word).trim();
      }}
      ctx.fillText(line1, x + 32, y + 122);
      if (line2) ctx.fillText(line2.slice(0, 32), x + 32, y + 176);
      ctx.restore();
    }}

    let AUDIO_CUES = [];
    window.__SCENE_READY = false;
    fetch('vo_tracks/cues.json').then((r) => (r.ok ? r.json() : [])).then((d) => {{ if (Array.isArray(d)) AUDIO_CUES = d; }}).catch(() => {{}}).finally(() => {{ window.__SCENE_READY = true; }});

    window.__renderAtTime = function (tSec) {{
      const t = Math.max(0, Math.min(DURATION, tSec));
      const floorY = drawPaper();
      const idx = Math.max(0, SCENES.findIndex(s => t >= s.start_sec && t <= s.end_sec));
      const sc = SCENES[idx] || SCENES[0];
      const cue = AUDIO_CUES.find(c => t >= (c.start_s || 0) - 0.1 && t <= (c.end_s || 0) + 0.35);
      const spkText = (cue && cue.speaker) || sc.speaker || 'NARRATOR';
      const lineText = (cue && cue.caption) || sc.overlay_text || '';
      const isB = TWO_CHARS && (spkText === SPEAKER_B || (spkText !== SPEAKER_A && idx % 2 === 1));
      const accent = isB ? '#EF4444' : '#2563EB';
      drawBubble(spkText, lineText, accent, isB);
      if (TWO_CHARS) {{
        drawActor(W * 0.28, floorY, {{ lean: isB ? -0.25 : 0.28, armR: isB ? -0.9 : -0.2, accent: '#2563EB', mood: isB ? 'shock' : 'calm', facing: 1, badge: 'a' }});
        drawActor(W * 0.68, floorY, {{ lean: isB ? 0.12 : -0.15, armL: isB ? -2.4 : 2.3, accent: '#EF4444', mood: isB ? 'proud' : 'calm', facing: -1, badge: 'b' }});
      }} else {{
        drawActor(W * 0.45, floorY, {{ lean: Math.sin(t * 2) * 0.2, armR: -0.4 + Math.sin(t * 3) * 0.3, accent: '#2563EB', mood: 'proud', facing: 1, badge: 'a' }});
      }}
    }};

    const start = performance.now();
    function tick(now) {{
      if (!window.__manualMode) {{ window.__renderAtTime(((now - start) / 1000) % DURATION); requestAnimationFrame(tick); }}
    }}
    requestAnimationFrame(tick);
  </script>
</body>
</html>
"""

    # Atmospheric layered canvas stage for cinematic / essay / motion scripts (loads vo_tracks/cues.json)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>{spec["title"]}</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{ width: {w}px; height: {h}px; overflow: hidden; background: #0B101B; font-family: Georgia, serif; }}
    canvas {{ display: block; width: {w}px; height: {h}px; }}
  </style>
</head>
<body>
  <canvas id="stage" width="{w}" height="{h}"></canvas>
  <script>
    const W = {w}, H = {h}, DURATION = {dur};
    const SCENES = {scenes_json};
    let AUDIO_CUES = [];
    window.__SCENE_READY = false;
    fetch('vo_tracks/cues.json').then((r) => (r.ok ? r.json() : [])).then((d) => {{ if (Array.isArray(d)) AUDIO_CUES = d; }}).catch(() => {{}}).finally(() => {{ window.__SCENE_READY = true; }});
    const canvas = document.getElementById('stage');
    const ctx = canvas.getContext('2d');

    window.__renderAtTime = function (tSec) {{
      const t = Math.max(0, Math.min(DURATION, tSec));
      const idx = Math.max(0, SCENES.findIndex(s => t >= s.start_sec && t <= s.end_sec));
      const sc = SCENES[idx] || SCENES[0];
      const cue = AUDIO_CUES.find(c => t >= (c.start_s || 0) - 0.15 && t <= (c.end_s || 0) + 0.45) || AUDIO_CUES.filter(c => (c.start_s || 0) <= t).pop();
      const vis = ((sc.visual || '') + ' ' + (sc.act_title || '')).toLowerCase();
      const isCosmic = /cosmic|nebula|galax|tat tvam|starlight/.test(vis);
      const isSeed = /seed|banyan|fig|micro/.test(vis);
      const isWater = /salt|water|bowl|twilight/.test(vis);

      // Sky / atmosphere gradient
      const bg = ctx.createLinearGradient(0, 0, 0, H);
      if (isCosmic) {{ bg.addColorStop(0, '#040615'); bg.addColorStop(0.55, '#13163B'); bg.addColorStop(1, '#050814'); }}
      else if (isWater) {{ bg.addColorStop(0, '#1C1427'); bg.addColorStop(0.5, '#6B3423'); bg.addColorStop(1, '#120C14'); }}
      else {{ bg.addColorStop(0, '#1A2639'); bg.addColorStop(0.45, '#B4692E'); bg.addColorStop(1, '#121814'); }}
      ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);

      // Warm golden aura / sun or cosmic nebula core
      const sunY = H * (isCosmic ? 0.42 : 0.48);
      const glow = ctx.createRadialGradient(W * 0.5, sunY, 20, W * 0.5, sunY, W * 0.45);
      glow.addColorStop(0, isCosmic ? 'rgba(251,191,36,0.55)' : 'rgba(253,224,71,0.48)');
      glow.addColorStop(0.45, isCosmic ? 'rgba(56,189,248,0.22)' : 'rgba(245,158,11,0.18)');
      glow.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = glow; ctx.fillRect(0, 0, W, H);

      // Drifting golden dust motes / stars
      ctx.fillStyle = 'rgba(254,240,138,0.55)';
      for (let i = 0; i < 42; i++) {{
        const px = ((i * 197 + t * (9 + (i % 5) * 3)) % W);
        const py = ((i * 283 - t * (11 + (i % 4) * 3)) % (H * 0.78) + H * 0.78) % (H * 0.78);
        ctx.beginPath(); ctx.arc(px, py, 1.5 + (i % 3), 0, Math.PI * 2); ctx.fill();
      }}

      // Symbolic center visual (cosmic lattice / water bowl / tree canopy)
      ctx.save(); ctx.translate(W * 0.5, H * 0.48);
      if (isCosmic) {{
        for (let k = 0; k < 12; k++) {{
          const a = (k / 12) * Math.PI * 2 + t * 0.08;
          ctx.strokeStyle = 'rgba(251,191,36,0.42)'; ctx.lineWidth = 2.5;
          ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(Math.cos(a) * W * 0.32, Math.sin(a) * H * 0.32); ctx.stroke();
        }}
      }} else if (isWater) {{
        ctx.strokeStyle = 'rgba(251,191,36,0.45)'; ctx.lineWidth = 4;
        for (let r = 0; r < 4; r++) {{
          const rad = ((t * 45 + r * 65) % 260) + 40;
          ctx.beginPath(); ctx.ellipse(0, 40, rad, rad * 0.32, 0, 0, Math.PI * 2); ctx.stroke();
        }}
      }} else {{
        ctx.fillStyle = 'rgba(15,23,20,0.86)';
        ctx.fillRect(-18, -20, 36, H * 0.32);
        for (let b = 0; b < 5; b++) {{
          const bx = (b - 2) * 95 + Math.sin(t * 0.6 + b) * 6;
          ctx.beginPath(); ctx.arc(bx, -70 - (b % 2) * 35, 115, 0, Math.PI * 2); ctx.fill();
        }}
        if (isSeed) {{
          ctx.fillStyle = '#FBBF24'; ctx.beginPath(); ctx.arc(0, -10, 12 + Math.sin(t * 3) * 3, 0, Math.PI * 2); ctx.fill();
        }}
      }}
      ctx.restore();

      // Safe-zone bottom gradient + synchronized narration captions
      const vg = ctx.createLinearGradient(0, H * 0.66, 0, H);
      vg.addColorStop(0, 'rgba(5,8,15,0)'); vg.addColorStop(1, 'rgba(5,8,15,0.92)');
      ctx.fillStyle = vg; ctx.fillRect(0, H * 0.66, W, H * 0.34);

      const tag = ((cue && cue.tag) || sc.act_title || sc.speaker || '').toUpperCase();
      const cap = (cue && cue.caption) || sc.overlay_text || '';
      const marginX = W > H ? 120 : 70;
      const maxW = W - (W > H ? 240 : 210);
      ctx.fillStyle = '#F59E0B'; ctx.font = '700 24px system-ui, sans-serif';
      ctx.fillText(tag, marginX, H > W ? 210 : 78);

      ctx.font = `700 ${{W > H ? 40 : 38}}px Georgia, serif`;
      ctx.textAlign = 'center';
      const words = cap.split(' '), lines = [];
      let cur = '';
      for (const word of words) {{
        const test = (cur + ' ' + word).trim();
        if (ctx.measureText(test).width <= maxW) cur = test;
        else {{ lines.push(cur); cur = word; }}
      }}
      if (cur) lines.push(cur);
      const baseY = H - (H > W ? 440 : 120) - (lines.length - 1) * 48;
      lines.slice(0, 3).forEach((ln, li) => {{
        const y = baseY + li * 48;
        ctx.lineWidth = 8; ctx.strokeStyle = 'rgba(2,6,23,0.95)';
        ctx.strokeText(ln, W > H ? W * 0.5 : 490, y);
        ctx.fillStyle = '#F8FAFC';
        ctx.fillText(ln, W > H ? W * 0.5 : 490, y);
      }});
      ctx.textAlign = 'left';
    }};
    const start = performance.now();
    function tick(now) {{ if (!window.__manualMode) {{ window.__renderAtTime(((now - start) / 1000) % DURATION); requestAnimationFrame(tick); }} }}
    requestAnimationFrame(tick);
  </script>
</body>
</html>
"""


def inspect_raw_media(subdir: str = "raw") -> dict[str, Any]:
    """Inspect local raw video/audio assets inside raw/ or assets/b-roll/ with ffprobe."""
    target = _resolve_repo_path(subdir)
    if not target.exists():
        return {"dir": subdir, "exists": False, "clips": [], "note": f"Create {subdir}/ and drop clips inside to edit."}
    exts = {".mp4", ".mov", ".mkv", ".webm", ".wav", ".mp3", ".m4a", ".png", ".jpg"}
    clips = []
    for p in sorted(target.rglob("*")):
        if p.is_file() and p.suffix.lower() in exts:
            info = _probe_media(p) if p.suffix.lower() not in (".png", ".jpg") else {"type": "image", "size_bytes": p.stat().st_size}
            clips.append({"rel_path": p.relative_to(REPO_ROOT).as_posix(), "probe": info})
    return {"dir": subdir, "exists": True, "count": len(clips), "clips": clips}


def trim_silence_cut(
    input_rel_path: str,
    project_name: str,
    silence_db: str = "-35dB",
    min_silence_sec: float = 0.45,
) -> dict[str, Any]:
    """Trim dead air / silence from a local clip in raw/ and normalize to -14 LUFS."""
    if not shutil.which("ffmpeg"):
        return {"status": "blocked_missing_ffmpeg", "message": "FFmpeg is required to trim raw clips."}
    src = _resolve_repo_path(input_rel_path)
    if not src.exists() or not src.is_file():
        raise FileNotFoundError(f"Input clip not found: {input_rel_path}")
    slug = _safe_slug(project_name)
    proj_dir = (RENDERS_DIR / slug).resolve()
    proj_dir.mkdir(parents=True, exist_ok=True)
    out_mp4 = proj_dir / "trimmed-v1.mp4"
    af = (
        f"silenceremove=start_periods=1:start_silence=0.15:start_threshold={silence_db}:"
        f"stop_periods=-1:stop_duration={min_silence_sec}:stop_threshold={silence_db},"
        f"loudnorm=I=-14:TP=-1.5:LRA=11"
    )
    proc = subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(src), "-af", af,
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(out_mp4),
        ],
        capture_output=True, text=True, timeout=300, check=False,
    )
    if proc.returncode != 0 or not out_mp4.exists():
        raise RuntimeError(f"FFmpeg silence trim failed: {proc.stderr[-600:]}")
    return {"project": slug, "output_path": str(out_mp4), "probe": _probe_media(out_mp4)}


def render_full_video(project_name: str, video_filename: str = "final.mp4") -> dict[str, Any]:
    """Render full script duration with synced multi-voice VO + ducked underscore (-14 LUFS) and universal yuv420p."""
    slug = _safe_slug(project_name)
    proj_dir = (RENDERS_DIR / slug).resolve()
    spec_path = proj_dir / "scene-spec.json"
    if not spec_path.exists():
        raise FileNotFoundError(f"scene-spec.json not found in {proj_dir}")
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    fmt = spec.get("format", {})
    width = int(fmt.get("width", 1080))
    height = int(fmt.get("height", 1920))
    fps = int(fmt.get("fps", 30))
    full_dur = float(fmt.get("full_duration_sec", 10.0))

    audio_info = synthesize_script_audio(slug, full_dur)
    audio_master = proj_dir / "audio_master.wav"
    frames_dir = proj_dir / "frames_full"
    out_mp4 = proj_dir / video_filename
    if out_mp4.exists():
        out_mp4.unlink()

    hw = detect_hardware_profile()
    safe_workers = hw["recommended_playwright_workers"] if hw["low_ram_host"] else 3
    ok_cap, logs = _capture_html_frames(proj_dir, frames_dir, width, height, full_dur, fps=fps, workers=safe_workers, resume=True)
    if not ok_cap:
        return {"status": "render_failed", "logs": logs[-1200:]}
    ok_enc, enc_logs = _encode_frames_with_audio(frames_dir, out_mp4, fps, audio_master if audio_master.exists() else None, full_dur)
    logs = (logs + "\n" + enc_logs).strip()
    if not ok_enc:
        return {"status": "encode_failed", "logs": logs[-1200:]}
    qa = inspect_render_qa(slug, video_filename)
    return {"project": slug, "video_path": str(out_mp4), "audio": audio_info, "qa": qa}


def benchmark_hardware_render() -> dict[str, Any]:
    """Return hardware CPU/RAM/GPU telemetry and optimal engine routing (Three.js vs Blender)."""
    hw = detect_hardware_profile()
    return {
        "hardware": hw,
        "engine_allocation": {
            "longform_3d_animated_video": "threejs (local node_modules/three + Playwright SwiftShader + FFmpeg yuv420p)" if hw["local_threejs_ready"] else "install node_modules/three first",
            "blender_role": "hero stills, YouTube thumbnails, <=3s title stingers (--still-only / --start-frame N --end-frame M)" if not hw["has_cuda_gpu"] else "full 3D + stills",
            "ffmpeg_audio_video_workers": hw["recommended_playwright_workers"],
        },
        "measured_speed_guide": {
            "blender_eevee_cpu_headless": "~11.6s to 27.1s per single frame on CPU/llvmpipe (stills/thumbnails/stingers)",
            "threejs_local_swiftshader": "~0.25s to 0.45s per frame over local HTTP (10s test in seconds, 2m-10m full animated 3D feasible)",
        },
    }


def fetch_youtube_transcript(video_url_or_id: str, lang: str = "en", fmt: str = "segments") -> dict[str, Any]:
    """Fetch a YouTube video's captions/transcript using the YouTube skill script."""
    script_py = REPO_ROOT / ".claude" / "skills" / "youtube" / "execution" / "fetch_transcript.py"
    if not script_py.exists():
        raise FileNotFoundError(f"Transcript fetcher not found: {script_py}")
    proc = subprocess.run(
        [sys.executable, str(script_py), video_url_or_id, "--lang", lang, "--format", fmt],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        timeout=45,
        check=False,
    )
    out = proc.stdout.strip()
    if proc.returncode != 0:
        return {"ok": False, "returncode": proc.returncode, "stderr": proc.stderr.strip(), "stdout": out}
    try:
        return {"ok": True, "transcript": json.loads(out)}
    except json.JSONDecodeError:
        return {"ok": True, "transcript_text": out}


def compile_script_to_scene(
    project_name: str,
    script_markdown: str | None = None,
    script_path: str | None = None,
    style: str = "auto",
    aspect_ratio: str = "auto",
) -> dict[str, Any]:
    """Compile a script.md (pasted/attached or repo path) into scene-spec.json and runnable index.html."""
    if not script_markdown and script_path:
        src = _resolve_repo_path(script_path)
        if not src.exists():
            raise FileNotFoundError(f"Script file not found: {script_path}")
        script_markdown = src.read_text(encoding="utf-8")
    if not script_markdown:
        raise ValueError("Provide either script_markdown (attached/pasted script.md) or script_path.")

    parsed = _parse_script_markdown(script_markdown)
    meta = parsed["meta"]
    speakers = parsed["speakers"]

    default_aspect = "16:9" if (parsed["total_sec"] >= 150.0 or re.search(r"wide\s+sweeping|16:9|landscape|drone\s+shot", script_markdown, re.I)) else "9:16"
    resolved_aspect = aspect_ratio if aspect_ratio in ("9:16", "16:9") else meta.get("aspect_ratio", default_aspect)
    if resolved_aspect not in ("9:16", "16:9"):
        resolved_aspect = default_aspect
    width, height = (1080, 1920) if resolved_aspect == "9:16" else (1920, 1080)

    resolved_style = style if style != "auto" else meta.get("style", "auto")
    if resolved_style == "auto":
        if len(speakers) >= 2:
            resolved_style = "2char-comedy"
        elif parsed["total_sec"] >= 150.0 or re.search(r"painterly|cinematic|philosophy|cosmic|upanishad", script_markdown, re.I):
            resolved_style = "motion"
        else:
            resolved_style = "stickman"

    slug = _safe_slug(project_name)
    proj_dir = (RENDERS_DIR / slug).resolve()
    RENDERS_DIR.mkdir(parents=True, exist_ok=True)
    if proj_dir.parent != RENDERS_DIR.resolve():
        raise ValueError("Invalid project_name.")
    proj_dir.mkdir(parents=True, exist_ok=True)

    total_sec = parsed["total_sec"]
    spec = {
        "project": slug,
        "title": meta.get("title", slug.replace("-", " ").title()),
        "target_keyword": meta.get("keyword") or meta.get("target_keyword") or "ai animated short",
        "toolset": ["html-canvas", "ffmpeg"],
        "speakers": speakers,
        "format": {
            "aspect_ratio": resolved_aspect,
            "width": width,
            "height": height,
            "fps": 24 if total_sec >= 180.0 else 30,
            "test_duration_sec": min(10, max(3, int(round(total_sec)))),
            "full_duration_sec": max(3, int(round(total_sec))),
        },
        "scenes": parsed["scenes"],
    }

    (proj_dir / "script.md").write_text(script_markdown, encoding="utf-8")
    (proj_dir / "scene-spec.json").write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
    (proj_dir / "index.html").write_text(_build_script_html(spec, resolved_style), encoding="utf-8")

    return {
        "project": slug,
        "project_dir": str(proj_dir),
        "style_selected": resolved_style,
        "aspect_ratio": resolved_aspect,
        "speakers_detected": speakers,
        "scene_count": len(parsed["scenes"]),
        "total_duration_sec": total_sec,
        "files_written": ["script.md", "scene-spec.json", "index.html"],
        "next_step": f"Run render_10s_test(project_name='{slug}', duration_sec={spec['format']['test_duration_sec']}) then inspect_render_qa and generate_youtube_package.",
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
    {
        "name": "compile_script_to_scene",
        "description": "Compile an attached or repo script.md into renders/<project_name>/scene-spec.json and a runnable index.html (supports 2-character comedy dialogue, stickman, or motion cards).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_name": {"type": "string", "description": "Target project slug under renders/"},
                "script_markdown": {"type": "string", "description": "Raw markdown contents of script.md (use when user attaches or pastes script.md)"},
                "script_path": {"type": "string", "description": "Optional repo-relative path to script.md"},
                "style": {"type": "string", "enum": ["auto", "3d", "2char-comedy", "stickman", "motion"], "default": "auto"},
                "aspect_ratio": {"type": "string", "enum": ["auto", "9:16", "16:9"], "default": "auto"},
            },
            "required": ["project_name"],
        },
    },
    {
        "name": "synthesize_script_audio",
        "description": "Synthesize voice-synced neural narration & ducked dark score (-14 LUFS audio_master.wav + vo_tracks/cues.json) from renders/<project>/scene-spec.json.",
        "inputSchema": {
            "type": "object",
            "properties": {"project_name": {"type": "string"}},
            "required": ["project_name"],
        },
    },
    {
        "name": "render_full_video",
        "description": "Render full script runtime (final.mp4) with synced neural narration, ducked audio (-14 LUFS), and TV-range yuv420p QA.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_name": {"type": "string"},
                "video_filename": {"type": "string", "default": "final.mp4"},
            },
            "required": ["project_name"],
        },
    },
    {
        "name": "inspect_raw_media",
        "description": "Probe raw clips/voiceovers/images in raw/ or assets/b-roll/ with ffprobe before editing.",
        "inputSchema": {
            "type": "object",
            "properties": {"subdir": {"type": "string", "default": "raw"}},
        },
    },
    {
        "name": "trim_silence_cut",
        "description": "Remove dead air / pauses from a local raw clip using FFmpeg silenceremove and normalize audio to -14 LUFS.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "input_rel_path": {"type": "string", "description": "Repo-relative path to raw clip (e.g. raw/take1.mp4)"},
                "project_name": {"type": "string", "description": "Output project folder under renders/"},
                "silence_db": {"type": "string", "default": "-35dB"},
                "min_silence_sec": {"type": "number", "default": 0.45},
            },
            "required": ["input_rel_path", "project_name"],
        },
    },
    {
        "name": "benchmark_hardware_render",
        "description": "Inspect CPU, RAM, CUDA/GPU availability, local node_modules/three, and Blender 5.x to return optimal Three.js vs Blender engine routing and safe worker counts.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "fetch_youtube_transcript",
        "description": "Fetch a YouTube video transcript/captions (via YouTube execution tool / yt-dlp) for hook & pacing teardown.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "video_url_or_id": {"type": "string", "description": "11-char YouTube video ID or URL"},
                "lang": {"type": "string", "default": "en"},
                "fmt": {"type": "string", "enum": ["json", "text", "segments"], "default": "segments"},
            },
            "required": ["video_url_or_id"],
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
        "name": "video_from_script",
        "description": "Compile an attached script.md into a runnable 10s test video, QA contact sheet, and YouTube upload package.",
        "arguments": [
            {"name": "project_name", "description": "Output folder name under renders/", "required": True},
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
    if name == "compile_script_to_scene":
        return compile_script_to_scene(
            project_name=str(args["project_name"]),
            script_markdown=args.get("script_markdown"),
            script_path=args.get("script_path"),
            style=str(args.get("style", "auto")),
            aspect_ratio=str(args.get("aspect_ratio", "auto")),
        )
    if name == "synthesize_script_audio":
        return synthesize_script_audio(project_name=str(args["project_name"]))
    if name == "render_full_video":
        return render_full_video(
            project_name=str(args["project_name"]),
            video_filename=str(args.get("video_filename", "final.mp4")),
        )
    if name == "inspect_raw_media":
        return inspect_raw_media(str(args.get("subdir", "raw")))
    if name == "trim_silence_cut":
        return trim_silence_cut(
            input_rel_path=str(args["input_rel_path"]),
            project_name=str(args["project_name"]),
            silence_db=str(args.get("silence_db", "-35dB")),
            min_silence_sec=float(args.get("min_silence_sec", 0.45)),
        )
    if name == "benchmark_hardware_render":
        return benchmark_hardware_render()
    if name == "fetch_youtube_transcript":
        return fetch_youtube_transcript(
            video_url_or_id=str(args["video_url_or_id"]),
            lang=str(args.get("lang", "en")),
            fmt=str(args.get("fmt", "segments")),
        )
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
        elif pname == "video_from_script":
            proj = pargs.get("project_name", "my-script-video")
            text = (
                f"Read the attached script.md (or repo script path), call compile_script_to_scene(project_name='{proj}', script_markdown=...), "
                "then call render_10s_test, inspect_render_qa, and generate_youtube_package."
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
