# About: the Design history tab (tasks AB2 and AB2b)

The user (28 Nov 2026, 21:09 and 21:13 Brussels): a Design tab in About to show off how much design work went in, as a mix of a contact sheet and a family tree. Then: "Let's implement also all the older UI elements and how it evolved as well, in the same tab, split up in a way that makes sense. And the same for the whole splash screen design: a whole design evolution, family tree and contact sheet."

Sections of the one Design tab (each a contact sheet with the picks circled in amber pencil and a family-tree line through the picked lineage, round labels in L2 amber units, a quiet stats line on top):
1. **App icon** (rounds 1 to 9; AB2).
2. **Start screen and splash** (splash SP1, start screen rounds 1 to 4 and the final set; AB2 and AB2b).
3. **Interface** (AB2b): how the older UI evolved, grouped so it makes sense: look and glass (glass engine steps, LK look tokens, design languages), arrangement and piano roll (design round 2), devices (display-first rounds), meters and instruments (design round 4), menus and dialogs (round 5), Settings (settings round 1), themes (rounds 1 and 2), science look. Use the pick pages' and tools' renders (tools/design-lab/*, the artifacts' sources) and the release history; screenshots of old versions only where they already exist in tools/.
Light: lazy-loaded when the tab opens, images small, no per-frame work, Dark and Light, stable ids.

## AB2c: a separate About tab "Sound engine" (the user, 21:15 Brussels)

The user: "Maybe in About we can also add a section, not in Design, a bit more separate, about how the sound engine was designed and the main important features. Also the ones we developed ourselves, with a very simple short explanation. Very simple and straightforward so people can understand what these DAW features are. And the features that are unique, show in a way that only our DAW has them."
- A separate About tab **Sound engine** (next to, or replacing, AB1's 'Under the hood' list; keep that list's facts): a short plain-language intro of how the engine is built (worklets now, the native C++ engine coming), then cards of the main features, one or two plain sentences each (for example Hi-Fi, resample once, 64-bit plans, delay compensation, sidechain from anything, spectral ducking, the release gate's bit-for-bit exports).
- Features no other DAW has carry the **AudioLab Pro Technology** tag (the same small grey tag with the atom mark as Dual Path Latency; never the word 'original'): first **Dual Path Latency**, then only features the research docs show are not found elsewhere (docs/research-mixing.md, research-features-new.md 'ideas no DAW has yet', research-engine-sound.md). Be honest: tag only what the research supports.
- Built after AB2b by the same task (prefix ab2), same light rules.

## AB2: released, v0.318 (28 Nov 2026, about 20:50 UTC)
- About has a tab row (About, Design; ids `ab2dTabA`, `ab2dTabD`). Design: stats line, Dark / Light switch (`ab2dDark`, `ab2dLight`, remembered), then **App icon** (rounds 1 to 9: 150 designs and 41 small icons, 29 picks circled, the lineage Ocean Yellow → I7 → J3 → K5 / M5 → K5a / M5d → E6e → E6e-1 → G3 in amber, side branches dotted) and **Splash and start screen** (rounds 1 to 4: 59 drawings and layouts, picks circled, the dipole lineage in amber, the final set underlined).
- Pictures: two WebP sprites (255 + 80 KB) from `tools/about-lab/ab2d/` (`render_draw.py`, `build_design.py`, `ab2d_edit.py`), kept as text in `<script type="text/plain" id="ab2dData">`: decoded only when Design first opens. The About picture holds still while Design is shown (`AB1.hold`); the tree is drawn once per layout. Checked: lint clean, smoke (real, none, push1-loop, iac-push) clean, `check.py` no errors, no sideways scroll at 420 px.
- Next: AB2b (Interface section), AB2c (Sound engine tab).
