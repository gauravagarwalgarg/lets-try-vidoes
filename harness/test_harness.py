#!/usr/bin/env python3
"""Smoke test for the Motion Studio + YouTube MCP Harness (JSON-RPC 2.0 stdio)."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
HARNESS = REPO_ROOT / "harness" / "mcp_motion_harness.py"


def main() -> None:
    smoke_dir = REPO_ROOT / "renders" / "smoke-test"
    smoke_script_dir = REPO_ROOT / "renders" / "smoke-script"
    for d in (smoke_dir, smoke_script_dir):
        if d.exists():
            shutil.rmtree(d)

    messages = [
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "smoke-test", "version": "1.0"}},
        },
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        {"jsonrpc": "2.0", "id": 3, "method": "prompts/list"},
        {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "harness_doctor", "arguments": {}}},
        {
            "jsonrpc": "2.0",
            "id": 5,
            "method": "tools/call",
            "params": {"name": "select_toolset", "arguments": {"goal": "3d physics explainer", "aspect_ratio": "9:16", "needs_physics": True, "needs_audio": True}},
        },
        {"jsonrpc": "2.0", "id": 6, "method": "tools/call", "params": {"name": "list_experiments", "arguments": {}}},
        {
            "jsonrpc": "2.0",
            "id": 7,
            "method": "tools/call",
            "params": {"name": "scaffold_experiment", "arguments": {"experiment_id": "01-threejs-3d-cube-short", "project_name": "smoke-test"}},
        },
        {
            "jsonrpc": "2.0",
            "id": 8,
            "method": "tools/call",
            "params": {"name": "render_10s_test", "arguments": {"project_name": "smoke-test", "duration_sec": 10}},
        },
        {
            "jsonrpc": "2.0",
            "id": 9,
            "method": "tools/call",
            "params": {"name": "generate_youtube_package", "arguments": {"project_name": "smoke-test"}},
        },
        {
            "jsonrpc": "2.0",
            "id": 10,
            "method": "tools/call",
            "params": {"name": "list_workspace_files", "arguments": {"rel_dir": "renders/smoke-test"}},
        },
        {
            "jsonrpc": "2.0",
            "id": 11,
            "method": "tools/call",
            "params": {
                "name": "compile_script_to_scene",
                "arguments": {"project_name": "smoke-script", "script_path": "experiments/07-two-character-comedy-short/script.md"},
            },
        },
        {
            "jsonrpc": "2.0",
            "id": 12,
            "method": "tools/call",
            "params": {"name": "generate_youtube_package", "arguments": {"project_name": "smoke-script"}},
        },
        {
            "jsonrpc": "2.0",
            "id": 13,
            "method": "tools/call",
            "params": {"name": "inspect_raw_media", "arguments": {"subdir": "raw"}},
        },
    ]

    payload = "\n".join(json.dumps(m) for m in messages) + "\n"
    proc = subprocess.run(
        [sys.executable, str(HARNESS)],
        input=payload,
        text=True,
        capture_output=True,
        check=True,
    )

    responses = [json.loads(line) for line in proc.stdout.strip().splitlines()]
    assert len(responses) == 13, f"Expected 13 responses, got {len(responses)}"

    by_id = {r["id"]: r for r in responses}
    tools = [t["name"] for t in by_id[2]["result"]["tools"]]
    prompts = [p["name"] for p in by_id[3]["result"]["prompts"]]
    assert "harness_doctor" in tools and "generate_youtube_package" in tools and "compile_script_to_scene" in tools and "trim_silence_cut" in tools
    assert "make_3d_short" in prompts and "video_from_script" in prompts

    doc = json.loads(by_id[4]["result"]["content"][0]["text"])
    assert doc["tools"]["python_playwright"]["installed"] is False or Path(doc["tools"]["python_playwright"]["detail"]).exists()

    ts = json.loads(by_id[5]["result"]["content"][0]["text"])
    assert [x["name"] for x in ts["minimal_stack"]] == ["three.js", "FFmpeg", "Rapier", "Tone.js"]

    exps = json.loads(by_id[6]["result"]["content"][0]["text"])
    assert len(exps["experiments"]) == 7

    scaf = json.loads(by_id[7]["result"]["content"][0]["text"])
    assert scaf["project"] == "smoke-test"

    rend = json.loads(by_id[8]["result"]["content"][0]["text"])
    pkg = json.loads(by_id[9]["result"]["content"][0]["text"])
    assert Path(pkg["package_path"]).exists()

    compiled = json.loads(by_id[11]["result"]["content"][0]["text"])
    assert compiled["style_selected"] == "2char-comedy"
    assert compiled["speakers_detected"] == ["DEV", "AI"]
    assert (smoke_script_dir / "index.html").exists()

    raw_res = json.loads(by_id[13]["result"]["content"][0]["text"])
    assert raw_res["dir"] == "raw"

    print("SMOKE TEST PASSED")
    print("Tools:", tools)
    print("Prompts:", prompts)
    print("Toolset:", [x["name"] for x in ts["minimal_stack"]])
    print("Experiments:", [e["id"] for e in exps["experiments"]])
    print("Compiled script:", compiled["project"], compiled["style_selected"], compiled["speakers_detected"])
    print("Render result:", rend.get("status", rend.get("engine_used")))
    print("YouTube Package:", pkg["package_path"], "| Chapters:", pkg["chapters"])

    # Clean up temporary smoke-test render directories
    for d in (smoke_dir, smoke_script_dir):
        if d.exists():
            shutil.rmtree(d)


if __name__ == "__main__":
    main()
