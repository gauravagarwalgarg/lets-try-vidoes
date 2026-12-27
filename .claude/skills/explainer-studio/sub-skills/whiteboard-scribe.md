# Sub-Skill: Whiteboard Stroke Draw-On

Create hand-drawn whiteboard explainers where open SVG paths draw stroke by stroke with a tracked pen nib synchronized to narration.

## Core Mechanics

1. **Open Single-Stroke Paths**: Author paths in natural drawing order (`pathLength="1"`). Animate `stroke-dashoffset` linearly from `1` → `0` so the pen moves at steady physical speed.
2. **Pen Nib Tracking**: At progress `k` (`0..1`), sample `p = path.getPointAtLength(k * path.getTotalLength())` and position the pen/cursor nib at `(p.x - nibOffsetX, p.y - nibOffsetY)`. Lift/fade pen between disjoint strokes.
3. **Narration Synchronization**: Draw one element per VO beat (`~2.3 words/sec`). A key label finishes drawing right as the narrator speaks it.
4. **Board Transitions**: Clear cluttered sections consistently using left-to-right clip wipes or reverse draw-on (`0 -> 1`), never chaotic jump cuts.
