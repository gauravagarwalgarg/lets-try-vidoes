#!/usr/bin/env python3
"""
Package .claude/skills/* into Claude Desktop-uploadable .zip skill bundles.

Output: dist/desktop-skills/<skill-name>.zip
Upload each zip in Claude Desktop -> Settings -> Capabilities -> Skills.
"""

from __future__ import annotations

import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_ROOTS = [
    REPO_ROOT / ".claude" / "skills",
    REPO_ROOT / ".agents" / "skills",
]
OUT_DIR = REPO_ROOT / "dist" / "desktop-skills"


def package_skills() -> list[Path]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    created: list[Path] = []

    for root_dir in SKILL_ROOTS:
        if not root_dir.exists():
            continue
        for skill_dir in sorted(root_dir.iterdir()):
            if not skill_dir.is_dir():
                continue
            skill_md = skill_dir / "SKILL.md"
            if not skill_md.exists():
                continue

            zip_path = OUT_DIR / f"{skill_dir.name}.zip"
            with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                for file_path in sorted(skill_dir.rglob("*")):
                    if file_path.is_file() and "__pycache__" not in file_path.parts:
                        arcname = Path(skill_dir.name) / file_path.relative_to(skill_dir)
                        zf.write(file_path, arcname.as_posix())
            created.append(zip_path)
    return created


def main() -> None:
    zips = package_skills()
    for p in zips:
        print(f"Packaged Claude Desktop skill: {p}")
    print(f"Total skill bundles: {len(zips)}")


if __name__ == "__main__":
    main()
