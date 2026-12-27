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
    if smoke_dir.exists():
        shutil.rmtree(smoke_dir)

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
    assert len(responses) == 10, f"Expected 10 responses, got {len(responses)}"

    by_id = {r["id"]: r for r in responses}
    tools = [t["name"] for t in by_id[2]["result"]["tools"]]
    prompts = [p["name"] for p in by_id[3]["result"]["prompts"]]
    assert "harness_doctor" in tools and "generate_youtube_package" in tools and "list_workspace_files" in tools
    assert "make_3d_short" in prompts

    doc = json.loads(by_id[4]["result"]["content"][0]["text"])
    assert doc["tools"]["python_playwright"]["installed"] is False or Path(doc["tools"]["python_playwright"]["detail"]).exists()

    ts = json.loads(by_id[5]["result"]["content"][0]["text"])
    assert [x["name"] for x in ts["minimal_stack"]] == ["three.js", "FFmpeg", "Rapier", "Tone.js"]

    exps = json.loads(by_id[6]["result"]["content"][0]["text"])
    assert len(exps["experiments"]) == 6

    scaf = json.loads(by_id[7]["result"]["content"][0]["text"])
    assert scaf["project"] == "smoke-test"

    rend = json.loads(by_id[8]["result"]["content"][0]["text"])
    pkg = json.loads(by_id[9]["result"]["content"][0]["text"])
    assert Path(pkg["package_path"]).exists()

    print("SMOKE TEST PASSED")
    print("Tools:", tools)
    print("Prompts:", prompts)
    print("Toolset:", [x["name"] for x in ts["minimal_stack"]])
    print("Experiments:", [e["id"] for e in exps["experiments"]])
    print("Render result:", rend.get("status", rend.get("engine_used")))
    print("YouTube Package:", pkg["package_path"], "| Chapters:", pkg["chapters"])

    # Clean up temporary smoke-test render directory
    if smoke_dir.exists():
        shutil.rmtree(smoke_dir)


if __name__ == "__main__":
    main()
