# Task AB2: the About window's Design tab

- `render_draw.py`: renders every splash / start screen drawing of rounds 1 to 4 from the pick pages' own code (tools/design-lab/ws) and the four round 1 layouts, into `out/draw/`.
- `build_design.py`: gathers every app icon design of rounds 1 to 9 (tools/icon-lab/*, the round 1 picker and W7), the picks and the family tree, packs `icons.webp` and `draws.webp`, writes `design.json`.
- `ab2d_edit.py index.html`: puts `ab2d_css.txt`, `ab2d_block.js` (AB2D) and the data (`<script type="text/plain" id="ab2dData">`) into index.html, plus `AB1.hold`.
- `check.py`: screenshots Dark, Light, narrow; counters; ids; console errors (a quick look, not a gate test).
