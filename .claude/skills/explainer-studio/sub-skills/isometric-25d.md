# Sub-Skill: Isometric 2.5D Animation

Build dimensional tech stacks, extruded blocks, isometric grids, and Z-exploded architecture diagrams without perspective distortion.

## Projection Rules (Never Mix Conventions)

1. **True Isometric (`±30°` ground axes)**:
   - CSS 3D: `.scene { transform-style: preserve-3d; }` and `.iso-plane { transform: rotateX(60deg) rotateZ(45deg); }` with `perspective: none`.
   - Three.js: `OrthographicCamera` positioned along `[d, d, d]` looking at `[0, 0, 0]`.
2. **2:1 Dimetric (pixel/tile grids)**:
   - `screenX = (col - row) * (TILE / 2)`, `screenY = (col + row) * (TILE / 4)`.

## Lighting & Depth Grammar

- **3-Face Value Hierarchy**: Top face = lightest, Left face = midtone, Right face = darkest. Keep one fixed light angle across the entire film.
- **Lift Along Z, Never Scale**: To stack layers or explode a diagram, animate `translateZ` (or `y` in Three.js iso), never CSS `scale()`.
- **Physical Build Order**: Stagger bottom-to-top (`back.out(1.4)`), never DOM order. Keep camera drift subtle (`2°–4°`).
