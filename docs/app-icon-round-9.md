# AudioLab app icon, round 9: E6e-1 flatter and with the globe grid (task IC13)

Pick page: **AudioLab app icon, round 9: E6e-1 flatter and with the globe grid**, https://claude.ai/artifact/ApFZCVxMrGS9zRv8m6inE9

Answers the user's round 8 picks (28 November 2026, 20:54 Brussels, end of docs/app-icon-round-8.md): main E6e-1, E6d-1 in the Settings picker, small S3a; "some flatter variations where the magnetic field is more flat", "some variations that look like the centre of E6c-3, where you have the grid over the Earth", research online.

Nothing in the app changed: no edit to `index.html`, `desktop/` or `native/`. Everything is in `tools/icon-lab/round9/` and this doc.

## How to pick
One grid: E6e-1 with its four flatter variations, E6c-3 with the four grid variations, the two that have both, and E6d-1 (the picker icon). Dashed cards are the picks, unchanged. Click a design for 1024, 128, 64 px and the small Dock on dark and light. Stars are the recommendations. Paste the line, for example:

`Round 9 picks: main FG2 | picker E6d-1 | small S3a`

## Rules applied (research)
1. **Fewer, bolder lines; fine detail dies when small.** Apple's guidelines ask for a simple design round one idea and warn that very thin lines lose their detail at small sizes. So the heavier grid (G2, FG2) has 3 parallels and 4 meridians instead of 5 and 6, each about twice as heavy, and below 128 px a short heavy grid (3 and 3) replaces round 6's "no grid at all". No new hairlines were added anywhere.
2. **One object, one clear contour.** An icon should centre on one object whose outline survives scaling down. A flatter field puts the lobes inside the orbit's ellipse, so the Earth with its ring becomes one disc-shaped mark instead of a ring crossed by tall loops (clearest in F3, F4).
3. **Crisp foreground on a soft, coloured ground; no baked glows on shapes.** Kept: every line is a hard-edged tube or hairline, on the navy gradient. The only soft things are the ones E6e-1 already had.
4. **Flatten the way the real field flattens.** In NASA's pictures the field is a dipole near the Earth and is stretched out along the equator further away (the tail's plasma sheet). F4 and FG2 do this: untouched at the Earth, where the lines still leave the poles, and flat outside. F1 to F3 flatten everything by one factor.
5. **A globe reads as a globe by its equator.** The equator is the heaviest grid line, and the grid follows the day and night side of E6c-3.

Where the research pulls against the picked look, said plainly: Apple's 2025 advice prefers a frontal, flat view and few thin lines for its glass material. The user's rule is 3D in feel, so the 3D view stays; the hairlines stay as E6e-1 has them, and the Dock sizes are judged at 100 % on the page.

Sources: [Apple HIG, App icons](https://developer.apple.com/design/human-interface-guidelines/app-icons), [WWDC25 session 220, Say hello to the new look of app icons](https://developer.apple.com/videos/play/wwdc2025/220/), [Smashing Magazine, Eye-catching app icon design](https://www.smashingmagazine.com/2017/01/designing-better-app-icons/), [NASA, The tail of the magnetosphere](https://pwg.gsfc.nasa.gov/Education/wtail.html), [NASA, Earth's magnetosphere and plasmasheet](https://science.nasa.gov/blogs/the-sun-spot/2023/09/26/earths-magnetosphere-and-plasmasheet/).

## Designs
`designs9.py` holds round 8's scene function line for line with five more parameters (defaults paint round 8's pixels; `render9.py` checks E6e-1, E6c-3 and S3a pixel for pixel before rendering). P2 only.

| Code | What changed against E6e-1 |
|---|---|
| E6e-1 | the main pick, unchanged |
| F1 | field lines' height above the orbit plane times 0.8 |
| F2 | times 0.64 |
| F3 | times 0.5 |
| F4 ★ | a dipole at the Earth, flattened to 0.4 beyond about 3 Earth radii and 10 % wider |
| E6c-3 | round 8, shown for its globe |
| G1 | E6c-3's graticule and day and night side on the Earth |
| G2 ★ | the grid heavier with fewer lines; a short grid stays below 128 px |
| G3 | the grid and both axes (rotation dashed, magnetic solid), shortened to 1.85 Earth radii |
| G4 | the Earth 16 % bigger with the grid (the orbit keeps its size) |
| FG1 | F2's field with G1's grid |
| FG2 ★ | F4's field with G2's grid (preselected as main) |
| E6d-1 | the picker icon, unchanged |
| S3a ★ | the small pick, unchanged |
| S3e | S3a with a flatter orbit (short axis 0.30 to 0.22), for F |
| S3f | S3a with the equator and one meridian on the Earth, one point wide on whole pixels, for G |

Seen at 100 %: the flatter steps are clear from F2 on (F1 is subtle); G1's grid is visible from about 256 px and nearly gone at 128, G2's stays readable at 128 and is a hint at 64; in the 32 px Dock no big design shows the grid, which is what the small icon is for; S3e differs little from S3a at 16 px; S3f's cross reads at every size.

## Files (`tools/icon-lab/round9/`)
`designs9.py` (`render(id, pid, px, frame)`), `small9.py` (`small(id, pid, pt, scale, frame)`), `render9.py` (about two minutes, writes `renders/` and `renders/manifest.json`, holds the recommendations), `page.src.html`, `build_page.py`, `pick-page.html` (the published build). Regenerate: `python3 render9.py && python3 build_page.py` (numpy, scipy, Pillow; needs `../round6` to `../round8`).

## What the implementation task does after the pick
As docs/app-icon-round-8.md, "What the implementation task does after the pick", with these sources:
1. **Main**: 1024 from `designs9.render(id, 'P2', 1024)` (full tile for the Icon Composer layer, `frame='mac'` for flat files) through the IC1 pipeline.
2. **Small**: `small9.small(id, 'P2', pt, scale, frame)` at 32 px and below.
3. **Picker**: E6d-1 from `designs8.render('E6d-1', 'P2', 512)` into `desktop/icon-assets/picker/`, group "Earth and Moon".
4. Regenerate on the macOS runner, run the "Mac icon proof" job; one line in `desktop/update-notes.txt`; `index.html` waits while `desktop/release-freeze.json` is on main; installed apps get it through the release gate only.

## The user's picks (28 November 2026, 21:07 Brussels): final

`Round 9 picks: main G3 | picker E6d-1 | small S3a`. "Okay, all this is done." The icon rounds are finished; task IC14 ships them.

- **Added 21:08 Brussels:** the user also wants **E6c-3** (round 8, the globe with two axes) in the Settings icon picker, next to E6d-1 (task IC14 adds it with a matching small version).

- **Changed 21:14 Brussels:** the small icon is **S3e**, not S3a ("I didn't see the difference at first, but S3e is better"). Task IC14 uses S3e for 32 px and below everywhere.
