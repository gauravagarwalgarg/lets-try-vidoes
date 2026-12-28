# Unified Video Production Agent Rules (`AGENTS.md`)

This repository is a portable, subscription-free AI video studio compatible with **Google Antigravity**, **Claude Code**, and **Claude Desktop** on **macOS** and **WSL2 Ubuntu**.

## Core Guardrails

1. **Deterministic Time `f(t)`**: Every generated HTML/Canvas/Three.js scene MUST expose `window.__renderAtTime(tSeconds)` driven purely by `t` — never `Math.random()`, `Date.now()`, or unpaused CSS transitions.
2. **Dual-Aspect Safe Zones**:
   - `9:16` (`1080x1920`): keep focal subjects and text inside `x: 60..920`, `y: 180..1500` (clear of bottom `380px` and right `140px` UI overlays).
   - `16:9` (`1920x1080`): keep `>= 5%` title-safe margin (`>= 14px` minimum edge clearance).
3. **One Continuous Stage**: Maintain visual continuity across beats; never generate disconnected dark-navy slide decks with `Step 01` corner chrome.
4. **Factual Grounding**: For repository launch videos, record every on-screen command and metric in `renders/<project>/facts.md` first; never invent stats.
5. **Picture-Perfect QA**: Every `.mp4` must pass `inspect_render_qa` (`ffprobe` + 6-beat `contact_sheet.png` visual inspection) before marking delivery complete.
