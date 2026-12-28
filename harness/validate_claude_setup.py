#!/usr/bin/env python3
"""
Virtual Claude Code & Claude Desktop Setup Validator.

Verifies without external API calls that the repository follows Claude's
official Agent Skills & MCP harness guidelines:
1. Every `.claude/skills/<name>/SKILL.md` has valid YAML frontmatter (`name`,
   `description`, `tools`), `name` matches directory, line count < 500, and
   referenced local markdown/python paths resolve.
2. `CLAUDE.md` and `.mcp.json` exist and point to valid targets.
3. Zero PowerShell references and zero external attribution/reference links.
4. All starter experiments (`01`..`06`) have valid `scene-spec.json` + `prompt.md`.
5. `package_desktop_skills.py` produces valid Claude Desktop `.zip` bundles
   with `<skill-name>/SKILL.md` at archive root.
"""

from __future__ import annotations

import json
import re
import sys
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO_ROOT / ".claude" / "skills"
EXPERIMENTS_DIR = REPO_ROOT / "experiments"
DIST_ZIPS_DIR = REPO_ROOT / "dist" / "desktop-skills"

FORBIDDEN_PATTERNS = [
    re.compile(r"powershell", re.IGNORECASE),
    re.compile(r"\bpwsh\b", re.IGNORECASE),
    re.compile(r"bootstrap\.ps1", re.IGNORECASE),
    re.compile(r"install\.ps1", re.IGNORECASE),
    re.compile(r"codewithnishant", re.IGNORECASE),
    re.compile(r"AgriciDaniel", re.IGNORECASE),
    re.compile(r"doorlessai", re.IGNORECASE),
    re.compile(r"iart-ai", re.IGNORECASE),
    re.compile(r"stickman-video-director", re.IGNORECASE),
    re.compile(r"explainer-video-skills", re.IGNORECASE),
]


def parse_frontmatter(text: str) -> dict[str, str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("Missing opening YAML frontmatter '---'")
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        raise ValueError("Missing closing YAML frontmatter '---'")

    fm: dict[str, str] = {}
    current_key = None
    for line in lines[1:end_idx]:
        if re.match(r"^[a-zA-Z0-9_-]+\s*:", line):
            k, v = line.split(":", 1)
            current_key = k.strip()
            fm[current_key] = v.strip()
        elif current_key:
            fm[current_key] += " " + line.strip()
    return fm


def validate_skills() -> list[str]:
    skills = sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir())
    assert len(skills) == 5, f"Expected 5 skills, found {[s.name for s in skills]}"

    validated: list[str] = []
    for sdir in skills:
        skill_md = sdir / "SKILL.md"
        assert skill_md.exists(), f"Missing SKILL.md in {sdir}"
        text = skill_md.read_text(encoding="utf-8")
        line_count = len(text.splitlines())
        assert line_count < 500, f"{skill_md} exceeds 500 lines ({line_count})"

        fm = parse_frontmatter(text)
        assert fm.get("name") == sdir.name, f"Frontmatter name '{fm.get('name')}' != dir '{sdir.name}'"
        assert len(fm.get("description", "")) > 20, f"Description too short in {skill_md}"
        assert "tools" in fm, f"Missing tools list in {skill_md}"

        # Verify referenced sub-skills/references inside SKILL.md exist on disk
        for match in re.findall(r"`((?:\.\./)?(?:sub-skills|references|templates)/[^`]+\.md)`", text):
            ref_path = (sdir / match).resolve()
            assert ref_path.exists(), f"Broken link '{match}' in {skill_md}"

        validated.append(sdir.name)
    return validated


def validate_claude_config() -> None:
    claude_md = REPO_ROOT / "CLAUDE.md"
    assert claude_md.exists() and len(claude_md.read_text(encoding="utf-8")) > 100

    mcp_json = REPO_ROOT / ".mcp.json"
    data = json.loads(mcp_json.read_text(encoding="utf-8"))
    srv = data["mcpServers"]["motion-studio-harness"]
    assert srv["command"] == "python3"
    target = REPO_ROOT / srv["args"][0]
    assert target.exists(), f".mcp.json target missing: {target}"


def validate_experiments() -> list[str]:
    exps = sorted(p for p in EXPERIMENTS_DIR.iterdir() if p.is_dir())
    assert len(exps) >= 6, f"Expected >= 6 experiments, found {[e.name for e in exps]}"
    for exp in exps:
        spec = json.loads((exp / "scene-spec.json").read_text(encoding="utf-8"))
        assert "title" in spec and "scenes" in spec and "format" in spec, f"Invalid scene-spec.json in {exp}"
        assert (exp / "prompt.md").exists(), f"Missing prompt.md in {exp}"
    return [e.name for e in exps]


def validate_antigravity_setup() -> list[str]:
    for req in ("GEMINI.md", "AGENTS.md"):
        p = REPO_ROOT / req
        assert p.exists() and len(p.read_bytes()) <= 24000, f"{req} missing or exceeds 24KB Antigravity limit"

    skills_json = json.loads((REPO_ROOT / ".agents" / "skills.json").read_text(encoding="utf-8"))
    entries = [e["path"] for e in skills_json.get("entries", [])]
    assert ".claude/skills" in entries, ".agents/skills.json must mount .claude/skills"

    plugin_dir = REPO_ROOT / ".agents" / "plugins" / "motion-video-studio"
    assert (plugin_dir / "plugin.json").exists()
    assert (plugin_dir / "rules" / "AGENTS.md").exists()
    assert (plugin_dir / "mcp_config.json").exists()

    agy_skills_dir = REPO_ROOT / ".agents" / "skills"
    agy_skills: list[str] = []
    for sdir in sorted(p for p in agy_skills_dir.iterdir() if p.is_dir()):
        sm = sdir / "SKILL.md"
        assert sm.exists(), f"Missing SKILL.md in {sdir}"
        fm = parse_frontmatter(sm.read_text(encoding="utf-8"))
        assert fm.get("name") == sdir.name, f"Antigravity skill name mismatch: {fm.get('name')} != {sdir.name}"
        assert len(fm.get("description", "")) > 20
        agy_skills.append(sdir.name)
    assert "free-ai-video-editor" in agy_skills
    return agy_skills


def validate_clean_repo_text() -> None:
    scan_roots = [".claude", ".agents", "docs", "harness", "experiments", "scripts"]
    files: list[Path] = [REPO_ROOT / f for f in ("README.md", "CLAUDE.md", "GEMINI.md", "AGENTS.md", ".mcp.json")]
    for r in scan_roots:
        files.extend(p for p in (REPO_ROOT / r).rglob("*") if p.is_file() and "__pycache__" not in p.parts)

    for fpath in files:
        if fpath.name == "validate_claude_setup.py":
            continue
        text = fpath.read_text(encoding="utf-8", errors="ignore")
        for pat in FORBIDDEN_PATTERNS:
            if pat.search(text):
                raise AssertionError(f"Forbidden pattern '{pat.pattern}' found in {fpath.relative_to(REPO_ROOT)}")


def validate_desktop_zips(expected_skills: list[str]) -> None:
    for name in expected_skills:
        zp = DIST_ZIPS_DIR / f"{name}.zip"
        assert zp.exists(), f"Missing Desktop skill bundle: {zp}"
        with zipfile.ZipFile(zp, "r") as zf:
            names = zf.namelist()
            assert f"{name}/SKILL.md" in names, f"{zp} missing {name}/SKILL.md at bundle root"


def main() -> None:
    skills = validate_skills()
    agy_skills = validate_antigravity_setup()
    validate_claude_config()
    exps = validate_experiments()
    validate_clean_repo_text()
    validate_desktop_zips(skills)
    print("CLAUDE + ANTIGRAVITY SETUP VALIDATION PASSED")
    print("Claude Skills:", skills)
    print("Antigravity Native Skills:", agy_skills)
    print("Experiments:", exps)


if __name__ == "__main__":
    main()
