---
name: pixelfont-constellation
description: Convert a pixel-art / bitmap-style TrueType font (e.g. GNU Unifont-derived fonts made of unit-square glyphs) into a "constellation" style, where each glyph is redrawn as dots (stars) connected by lines instead of solid fill. Use this whenever the user wants a font, glyph, or icon set turned into a "star/constellation/dot-and-line" aesthetic, especially for blocky/pixel-grid fonts. Provides a tuned algorithm (distance-transform-based diamond clustering) that scales dot size to local pixel density while keeping dots correctly centered, avoiding both "too abstract" (skeleton) and "too dense" (per-pixel or per-corner) failure modes discovered through iteration.
---

# Pixel Font → Constellation Style Converter

Turns solid pixel-art glyphs into a dot-and-line "star map" look. Built and
tuned interactively against a GNU Unifont-derived TrueType font (16px cell
grid, unitsPerEm=64, 1px = 4 font units), but the core algorithm only assumes:
a glyph outline that can be rasterized to a boolean pixel grid.

## Why this approach (lessons from iteration — don't redo this trial and error)

Several naive approaches were tried and rejected before landing on the current
one. If asked to improve or re-derive this, start from the working algorithm
below rather than re-trying these:

- **Morphological skeleton (medial axis)** of the filled glyph: looks great for
  thin line-art glyphs (Latin letters, kana) but collapses solid/blocky glyphs
  (kanji, filled icons) into an unrecognizable thin cross — loses too much
  shape.
- **One dot per outline corner vertex**: because pixel-art outlines are made
  of many small staircase steps, this produces an extremely dense, noisy dot
  texture (not a sparse constellation look) for anything but the simplest
  shapes.
- **One dot per "on" pixel, connected to orthogonal neighbors only**: works
  reasonably but diagonal strokes look disconnected (no diagonal edges) and
  filled areas feel too dense (too many same-size dots).
- **Fixed-size square-block detection (e.g. 2x2, 3x3 blocks → one bigger dot)**:
  representing a square block with a circle causes visible "ズレ" (misalignment)
  — either the circle clips the block's corners (radius too small) or massively
  overshoots into neighboring cells (radius = circumscribing the square, i.e.
  `s*sqrt(2)/2`, is too big). Also, greedy top-left-first scanning during block
  detection biases the dot center toward the corner of the block instead of
  its true center.

## The working algorithm

1. **Rasterize each glyph** to a boolean pixel grid at its native pixel
   resolution (for Unifont-style fonts: divide font units by the px-unit
   scale, e.g. 4 units/px, height 16px). Use even-odd fill via
   `matplotlib.path.Path.contains_points` sampled at pixel centers.
2. **Distance transform**: compute the taxicab/Manhattan distance transform
   of the "on" region (`scipy.ndimage.distance_transform_cdt(grid,
   metric='taxicab')`). This tells you, per on-pixel, the Manhattan radius of
   the largest diamond (plus-shape) centered there that still fits entirely
   inside the shape.
3. **Greedily place dots largest-first**: sort on-pixels by descending
   distance value. For each not-yet-used pixel, take `r = min(distance-1,
   max_r)` (cap `max_r`, e.g. 2, so very solid areas don't become one giant
   blob — instead they tile into several capped-size dots). If the diamond of
   that radius overlaps already-used cells, shrink `r` until it fits (or
   falls back to a single-pixel dot). Mark all covered cells used.
   - Using the *distance-transform maximum* as the pick order (rather than
     top-left raster scan) is what fixes the corner-vs-true-center "ズレ"
     problem — dots land on the true geometric center of local blobs.
   - Using a **diamond** (Manhattan ball) rather than a **square** (Chebyshev/
     Moore) as the growth shape is what makes a **circle** the natural,
     well-fitting representation — a Euclidean circle of radius `r` always
     fully contains a Manhattan-radius-`r` diamond, with much less overshoot
     than circumscribing a square needs.
4. **Draw dots**: circle radius in screen units = `(base_r + step_r * r) *
   scale`, tuned defaults `base_r=0.30, step_r=0.30` (i.e. an isolated pixel
   is a small dot of "radius level 0", a filled plus-shape is "level 1", a
   filled 5x5 diamond is "level 2", etc. — capped at `max_r`).
5. **Draw connecting lines**: for every on-pixel, connect to its neighbors in
   the 8-directions `[(0,1),(1,0),(1,1),(1,-1)]` (avoids double-drawing),
   mapped through to whichever dot-node now owns that pixel, skipping
   self-edges when both pixels belong to the same dot. This is what gives
   diagonal strokes connected diagonal lines instead of only
   horizontal/vertical.

## One more refinement: the 2x2-square bump

The diamond/distance-transform approach (step 2-3 above) only ever recognizes
**diamond-shaped** (Manhattan-ball) clusters, because a diamond's distance
transform has an integer-radius peak exactly at its center pixel. A plain 2x2
filled square (`oo / oo`) is *not* a diamond — its "center" sits at the
half-integer point between the 4 pixels — so the base algorithm scores all 4
cells as isolated radius-0 (single-pixel) dots, even though visually they
read as one small clump that deserves to be slightly bigger than a lone
pixel. Fix: **after** the main greedy diamond pass, do a second pass that
scans for any still-separate 2x2 block of four radius-0 nodes and merges them
into one node, positioned at the block's true center `(y+0.5, x+0.5)`, with a
radius level between 0 and 1 (implemented as the string tag `'2x2'`, mapped
to `lvl_num = 0.5` when computing screen radius). This is the kind of pattern
worth generalizing if asked for other odd/half-integer-centered shapes later
(e.g. a 2x4 rectangle) — same idea: run the main diamond pass first, then a
targeted merge pass for the specific non-diamond shape, using leftover
still-radius-0 nodes only so it never re-carves an already-sized region.

## Usage

See `scripts/constellation_lib.py`. The final, user-approved entry point is
`render_diamond_v5` / `preview_pair_diamond_v5` (earlier `_v2`/`_v3`/`_v4`
functions in the same file are the rejected/superseded iterations, kept only
as a paper trail — see the rejected-approaches list above for why each was
dropped; don't build on them):

```python
from constellation_lib import load_font, glyph_bitmap, render_diamond_v5, preview_pair_diamond_v5

font = load_font()  # edit FONT_PATH at top of the file, or pass a TTFont directly
cmap = font.getBestCmap()
gname = cmap[ord('中')]

# Quick before/after preview image (PIL Image):
img = preview_pair_diamond_v5(font, gname, scale=40, max_r=3)
img.save('preview.png')

# Or just get the constellation-style render alone:
grid, w_px, h_px = glyph_bitmap(font, gname)
star_img = render_diamond_v5(grid, w_px, h_px, scale=40, base_r=0.30, step_r=0.30, max_r=3)
```

Tunable parameters (ask the user before assuming defaults if this is a new
font/use case — these were tuned by eye for one specific font):
- `max_r`: caps how large a single dot can get for very solid/filled glyphs.
  **3** (dots up to a 7x7-diamond-equivalent) is the final setting the user
  landed on — they explicitly tried 4 (9x9) and said it wasn't needed.
- `base_r`, `step_r`: circle radius scaling. `0.30`/`0.30` was preferred over
  literal cell-radius mapping (`0.5, 1, 2` for levels `0,1,2`) — the user
  explicitly tried the literal mapping and asked to revert to the ratio-based
  one, so **do not** switch to literal radius-per-level without being asked.
  The 2x2-square bump uses `lvl_num = 0.5` in this same formula.
- `line_w`: line stroke width ratio, default `0.10`.

## Next steps not yet built

At the point this skill was captured, the algorithm had only been validated
on single-glyph preview renders (never applied to build a full output font
file). Turning this into an actual `.ttf` requires, per glyph: run this
algorithm to get dot/line geometry, then rebuild a TrueType `glyf` outline
from circles (as polygon approximations) and line segments (as thin
rectangles/quads), replacing the original outline via `fontTools`. This has
not been implemented/tested yet — treat it as the logical next step, and
check with the user on scope (full font vs. a practical subset) before
running it across all glyphs, since a 60k+ glyph font will take real
processing time.
