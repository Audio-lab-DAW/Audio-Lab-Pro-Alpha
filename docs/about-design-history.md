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

## AB2b: released, v0.326 (28 Nov 2026)
- Design tab, third section **Interface and splash, build by build** (8 rows, 27 views, `ab2dUi`): real builds of the whole window (v0.115, 0.130, 0.140, 0.158, 0.270, 0.320) screenshot from the git version tags, the real splash of five builds (AudioLab Studio with the particle logo to AudioLab Pro with the science drawings), then rows Look, Arrange, Browser, Mixer, Menus, Settings: the screenshot each pick page started from (v0.228) next to today's, today's circled, the picks line under each row. The splash drawings section is now titled "Splash and start screen drawings" and stays as it was (rounds 1 to 4).
- Tools: `shoot_old.py`, `shoot_splash.py`, `shoot_now.py` (screenshots into `shots/`), `build_ui.py` (ui.webp, 95 KB, and `ui` in design.json), `ab2b_edit.py index.html` (replaces AB2's block, css and data). Data stays lazy: three sprites decoded only when Design opens.
- Not included: older versions than v0.115 (no tag), themes (TM1 is not in the app yet), the science look drawings other than those already in the drawings section.

## AB2c: released, v0.331 (28 Nov 2026): the Sound engine tab
- Third About tab "Sound engine" (`ab2dTabE`, panel `ab2eP`, built on first open, no images, no per-frame work, Dark / Light shared with Design). 25 cards in 5 groups: AudioLab Pro Technology (8), How it is built, Sound quality, Timing and mixing, On your own computer; numbers only those already measured in AB1's list.
- **Tag "AudioLab Pro Technology"** (small grey, atom mark, tooltip "In our research no other DAW has this; not found means our searches did not turn it up") only on: Dual Path Latency (docs/research-mixing.md, X7: Logic, Cubase, Studio One and Ableton all turn slow devices off; none found keeps them; card says it is not released yet, MX-5), and the released NI views whose prior-art line in docs/research-features-new.md says "not found" (frequency map I1, Why is this clipping I3, masking cables I12, level journey I13, mono-loss map I4, kick and bass lab I2, energy arc and draw the arc I6/I7). NOT tagged, because other DAWs or plug-ins have it: sidechain from anything, spectral ducking (Trackspacer, soothe2), Hi-Fi/quality modes, 64-bit summing (not built).
- Edit script `tools/about-lab/ab2d/ab2c_edit.py` (swaps block and CSS; data untouched). AB1's "Under the hood" list is kept as it was.
- Update the cards when MX-2 to MX-5 release (sidechain from anything, Dual Path Latency "coming" line).
