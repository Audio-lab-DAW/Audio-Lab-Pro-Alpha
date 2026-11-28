# AudioLab app icon, round 8: close to E6 and S3 (task IC12)

Pick page: **AudioLab app icon, round 8: close to E6 and S3**, https://claude.ai/artifact/CGhSmSF2UaFJ1t4T3THVRd

Answers the user's notes at the end of docs/app-icon-round-7.md (28 November 2026, 20:33 Brussels): only S3 liked from round 7 (a few variations of it); the big icon stays with the round 6 picks E6c, E6d and E6e, with variations much closer to them; no blurred rings.

Nothing in the app changed: no edit to `index.html`, `desktop/` or `native/`. Everything is in `tools/icon-lab/round8/` and this doc.

## How to pick
One grid: each of the three round 6 picks (dashed card, unchanged) with its three variations beside it; one row of small icons with the Finder list and a browser tab; a picks bar. Click a design to see it at 1024, 128 and 64 px and in the small Dock on dark and light. Stars mark the recommendations, which are preselected. Paste the line, for example:

`Round 8 picks: main E6e-1 | other E6d-1 | small S3a`

## Designs
The originals are round 6's and round 7's own code. `designs8.py` imports round 6's renderer, palette, light and compositor and holds round 6's two scene functions copied line for line with a few more parameters (defaults are round 6's numbers); `small8.py` does the same for S3. `render8.py` checks before rendering that E6c, E6d, E6e and S3 come out pixel for pixel as before. Every line is a hard-edged tube or hairline: no belts, no soft or glowing rings. The only soft things are the ones the picks already had (the glow under the Earth, the tile's shadow and sheen; in S3 the two bodies' glow). P2 only (P8 was left out to keep the page short).

| Code | What changed against the original |
|---|---|
| E6c | the pick, unchanged (globe, rotation axis dashed, magnetic axis solid) |
| E6c-1 | graticule 1.7 times heavier and stronger, axes 1.5 times, bold lines 18/16/13 to 20/18/15 px, fine lines 15 % heavier |
| E6c-2 | the Moon on the outer bold line, smaller (36 to 31 px radius) |
| E6c-3 | lit by the Sun from the left: a day and a night side on the globe and the Moon |
| E6d | the pick, unchanged (the magnetosphere) |
| E6d-1 ★ | fine field lines 9 to 4 per hemisphere and 30 % heavier, bold lines 20 % heavier, magnetopause dashes 20 % heavier |
| E6d-2 | closer by 7 % (Earth radius 54 to 58 px), the Moon 27 to 32 px |
| E6d-3 | the magnetopause a solid line, the night side lighter, the Moon 27 to 31 px |
| E6e | the pick, unchanged (the Moon on its orbit) |
| E6e-1 ★ | the orbit seen from 22° above (was 15°), its tube 15 to 19 px, the far side less dim |
| E6e-2 | the Moon 36 to 44 px and further round to the front (38° to 62° along the orbit) |
| E6e-3 | fine lines 5 to 3, no dotted ecliptic, the orbit's taper gentler |
| S3 | the pick, unchanged |
| S3a ★ | near half of the orbit 30 % heavier, far half 15 % |
| S3b | the orbit's ellipse wider (short axis 0.30 to 0.42 of the long one) |
| S3c | less glow (0.45 of the strength, shorter reach) |
| S3d | the Moon one pixel larger (two at 32 px) |

Small icons are drawn per size at 16, 20, 24 and 32, 1x and 2x, on the full tile and the Apple grid, with small7's pixel fitting.

Seen at 100 %: below 128 px E6c's graticule and axes are dropped (as in round 6), so E6c and E6c-1 to E6c-3 differ there only in line weight, Moon and light; E6d's Earth stays small (E6d-2 helps a little); in the 32 px Dock all of the big designs are near their limit, which is what the small icon is for.

## Files (`tools/icon-lab/round8/`)
`designs8.py` (`render(id, pid, px, frame)`), `small8.py` (`small(id, pid, pt, scale, frame)`), `render8.py` (about two minutes, writes `renders/` and `renders/manifest.json`, holds the recommendations), `page.src.html`, `build_page.py`, `pick-page.html` (the published build). Regenerate: `python3 render8.py && python3 build_page.py` (numpy, scipy, Pillow; needs `../round6` and `../round7`).

## What the implementation task does after the pick
As docs/app-icon-round-7.md, "What the implementation task does after the pick", with these sources:
1. **Main**: 1024 from `designs8.render(id, 'P2', 1024)` (full tile for the Icon Composer layer, `frame='mac'` for flat files) through the IC1 pipeline (`desktop/icon-assets/mac-icon/make_icon.py`, `desktop/scripts/build-mac-icon.sh`). Dark stays navy (#132044 as `fill-specializations` only); specular off, the edge is drawn.
2. **Small**: `small8.small(id, 'P2', pt, scale, frame)` replaces S1 of round 3 at 32 px and below (`icon.icns` 16 and 32 pt at 1x and 2x, `icon.ico` 16, 20, 24, 32, doc icons' small tiers, favicons).
3. **Other** goes into the picker (`desktop/icon-assets/picker/`, 512 px, a 128 thumb), group "Earth and Moon"; J3 stays as an option; the 32 removals of round 5 leave the list, the stored choice is never reset.
4. Regenerate on the macOS runner, run the "Mac icon proof" job and `tools/ui-tests/taskAH_electron.js`; one line in `desktop/update-notes.txt`; `index.html` waits while `desktop/release-freeze.json` is on main; installed apps get it through the release gate only.

## The user's round 8 picks (28 November 2026, 20:54 Brussels): round 9 (IC13, Fable)

The user: "Let's pick E6e-1. E6d-1 for maybe in the settings. And for E6e-1, let's have some flatter variations where the magnetic field is more flat. And let's have some variations that look like the centre of E6c-3, where you have the grid over the Earth. And for the small icons, S3a looks good. Come back with some more variations and do everything in Fable. And you can do some research online how to improve this design-wise."
- Main: **E6e-1** (the Moon on its orbit). In the picker (Settings): **E6d-1** (the magnetosphere). Small icon: **S3a**.
- Round 9: variations of E6e-1 with a **flatter magnetic field** (field lines flattened toward the orbit plane, less tall), and variations of E6e-1 whose **Earth has the globe grid of E6c-3** (graticule) at its centre; still crisp, no blurred rings; design research online to improve it.
