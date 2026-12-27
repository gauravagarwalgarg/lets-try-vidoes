#!/usr/bin/env bash
set -euo pipefail

# Portable bootstrap for macOS, Linux, and Windows WSL2 Ubuntu.
# Usage: bash scripts/bootstrap.sh [--link-global] [--write-desktop] [--with-blender]

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LINK_GLOBAL=false
WRITE_DESKTOP=false
WITH_BLENDER=false

for arg in "$@"; do
  case "$arg" in
    --link-global) LINK_GLOBAL=true ;;
    --write-desktop) WRITE_DESKTOP=true ;;
    --with-blender) WITH_BLENDER=true ;;
  esac
done

echo "=== Motion Studio + YouTube Harness Bootstrap ==="
echo "Repo: ${REPO_ROOT}"

mkdir -p "${REPO_ROOT}/renders" "${REPO_ROOT}/dist"

echo ""
echo "1) Running environment doctor..."
python3 "${REPO_ROOT}/harness/mcp_motion_harness.py" --doctor || true

echo ""
echo "2) Packaging Claude Desktop skill zip bundles..."
python3 "${REPO_ROOT}/harness/package_desktop_skills.py"

echo ""
echo "3) Generating Claude Desktop MCP config..."
CFG_ARGS=(--target auto)
if [ "${WITH_BLENDER}" = true ]; then
  CFG_ARGS+=(--include-blender)
fi
if [ "${WRITE_DESKTOP}" = true ]; then
  CFG_ARGS+=(--write-desktop)
fi
python3 "${REPO_ROOT}/harness/config_generator.py" "${CFG_ARGS[@]}"

if [ "${LINK_GLOBAL}" = true ]; then
  echo ""
  echo "4) Symlinking skills into ~/.claude/skills/ for global Claude Code access..."
  mkdir -p "${HOME}/.claude/skills"
  for skill in motion-youtube-harness motion-3d-studio explainer-studio stickman-studio youtube; do
    ln -sfn "${REPO_ROOT}/.claude/skills/${skill}" "${HOME}/.claude/skills/${skill}"
    echo "   Linked ~/.claude/skills/${skill}"
  done
fi

echo ""
echo "Bootstrap complete!"
echo "  Claude Code:    cd ${REPO_ROOT} && claude --model opus"
echo "  Claude Desktop: Upload dist/desktop-skills/*.zip in Settings -> Capabilities -> Skills"
echo "                  and use dist/claude_desktop_config.generated.json"
