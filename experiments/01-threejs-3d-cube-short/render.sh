#!/usr/bin/env bash
set -euo pipefail

# Deterministic frame capture + FFmpeg MP4 encode for Experiment 01.
# Requires: node (with playwright) + ffmpeg. If playwright is missing, exits non-zero
# so the MCP harness can trigger its safe-zone preview fallback or guide installation.

DURATION="${1:-10}"
FPS=30
FRAMES_DIR="./frames"

if ! command -v node >/dev/null 2>&1 || ! command -v ffmpeg >/dev/null 2>&1; then
  echo "node or ffmpeg not found" >&2
  exit 1
fi

if ! node -e "require('playwright')" >/dev/null 2>&1; then
  echo "playwright npm package not installed locally (run: npm i -D playwright && npx playwright install chromium)" >&2
  exit 2
fi

mkdir -p "${FRAMES_DIR}"
node - <<'EOF'
const { chromium } = require('playwright');
const path = require('path');

(async () => {
  const duration = Number(process.argv[1] || 10);
  const fps = 30;
  const total = duration * fps;
  const browser = await chromium.launch({
    args: ['--use-gl=angle', '--use-angle=swiftshader'],
  });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.goto('file://' + path.resolve('index.html'));
  await page.evaluate(() => { window.__manualMode = true; });
  for (let i = 0; i < total; i++) {
    const t = i / fps;
    await page.evaluate((ts) => window.__renderAtTime(ts), t);
    await page.screenshot({ path: `frames/frame_${String(i).padStart(4, '0')}.png` });
  }
  await browser.close();
})();
EOF

ffmpeg -y -framerate "${FPS}" -i "${FRAMES_DIR}/frame_%04d.png" \
  -c:v libx264 -pix_fmt yuv420p -crf 18 test-10s.mp4
