# Sub-Skill: Progressive Diagram & Data Animation

Reveal architecture, flowcharts, and quantitative charts step by step so every beat maps 1:1 to a spoken concept.

## Core Principles

1. **Disclosure Order**: Reveal **Nodes → Edges → Labels**; never render a finished spiderweb on frame 0.
2. **Focus + Context**: Keep the active node/path at `opacity: 1.0` and dim inactive context to `opacity: 0.35`.
3. **Color = Meaning**: Lock semantic colors upfront (e.g., request vs response vs error) and never reassign mid-video.

## Deterministic Techniques

- **Normalized Edge Draw-On**: Set `pathLength="1"` on SVG `<path>` elements and animate `stroke-dashoffset` from `1` → `0` (`easeInOut`).
- **Traveling Packets**: Sample `path.getPointAtLength(progress * totalLen)` inside `window.__renderAtTime(t)` for frame-accurate packet flow (avoid unpaused CSS animations).
- **Bar & Line Charts**: Grow bars via `scaleY` (`0 -> 1`, `transform-origin: bottom`, staggered `60ms`); draw line charts via `stroke-dashoffset`; interpolate KPI counters with `easeOutCubic(u)`.
