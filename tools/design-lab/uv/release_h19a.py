#!/usr/bin/env python3
"""Task UV H19 release docs: python3 tools/design-lab/uv/release_h19a.py 0.437  (bench numbers from UVBENCH env, one line)"""
import sys, os
V = sys.argv[1]
BENCH = os.environ.get('UVBENCH', '').strip()
def edit(p, fn):
    s = open(p, encoding='utf-8').read(); t = fn(s); assert t != s, p; open(p, 'w', encoding='utf-8').write(t)
edit('desktop/update-notes.txt', lambda s: s.rstrip('\n') + "\nv%s: the clips and the bar lines show through the glass track headers, only lightly frosted at Glass transparency 100 %%; ruler numbers and section names start at the grid edge (task UV)\n" % V)
ENTRY = ("## 1 December 2026, v%s: task UV H19 (lane O): clips and the grid behind the glass track headers\n"
         "- What v0.415 left: the header glass showed the clips only as a heavy colour wash (the glass engine's picture had the clip rectangles but no grid, and the headers used the fully blurred picture), and the ruler numbers ran on under the header column.\n"
         "- Glass engine: panel option `clear` mixes the picture from before the blur into a panel (the Gaussian of GV H4 now writes into a third quarter-size target, so the sharp one stays; one more lookup per pixel of that panel, no new pass); scene lines of mode 5 (placed in beats, 1 px wide). The headers get clear = 0.72 x Glass transparency (`UVG`, `uvHgClr`): at 100 %% clip edges and colours are clear, at lower settings more frosted.\n"
         "- The glass picture carries the grid: bar lines, phrases stronger, beats when zoomed in (`uvGlLines`), sent to the graphics card again only when the grid step changes (gleSig). The arrangement canvas stays cut away under the headers, so nothing more is painted per frame.\n"
         "- Ruler numbers, the loop label and the section bar are clipped to the grid area (`uvGridClip`), headers left or right. Header looks (black tint, selected row 30 %%) unchanged.\n"
         "- Not in the glass picture (cheap version): notes and waveforms inside clips, group tracks' summary strips.\n"
         "- Measured in the cloud, not on the Mac (tools/design-lab/gv/gv_bench.py, the app's Measure scrolling and zooming, software WebGL, alternating runs before/after): %s. Lint clean, start-up smoke clean.\n"
         "### Test: task UV H19\n"
         "1. Settings > Glass: Glass transparency 100 %%, glass level Glass. Scroll the arrangement sideways so clips pass under the track headers: the clips show through the headers with their edges and colours, lightly frosted, and faint bar lines move with the grid. Unselected rows are very see-through; the selected row is darker, without a blue-grey fill.\n"
         "2. Set Glass transparency to 50 %% and then 0 %%: what shows behind the headers gets more frosted and darker.\n"
         "3. Scroll right: the bar numbers in the ruler and the section names start at the grid edge, never under Tracks, Controls or the headers. Put the track headers on the right: the same on that side.\n"
         "4. Zoom in and out: the bar lines behind the headers stay on the grid (beat lines appear when zoomed far in).\n"
         "5. Settings > General > Developer > Measure scrolling and zooming: Copy the result and send it with your notes.\n"
         "6. Light mode (glass level Light) and Lightest: the headers look as before (Lightest solid).\n") % (V, BENCH or 'see the run')
edit('docs/backlog-log.md', lambda s: s.rstrip('\n') + '\n\n' + ENTRY)
def cheat(s):
    a = s.index('- Next run: H19 then H23')
    b = s.index('\n', a)
    new = ("- H19 v%s: glass engine panel option `clear` (sharp level kept: `L.t3` in makePyr, `P.sharp`; unit 1 sampler t0, uniform clr) and scene mode 5 lines; `UVG` {clr .72, gk 2.2, minPx 22}, `uvHgClr`, `uvGlStep`, `uvGlLines` (wrap gleBuild, gleSig, gleFeed, gleSync); `uvGridClip` around sections and ruler numbers in drawArr. Hook `UV_HOOKS.hgClear()`. Shots: scratch shot script (openDemoFractals, pmSetOn(false), UI.trans=100, V.x=128, glassChecked:1 in the init UI).\n"
           "- Next run: H23 (every glass element shows what is behind it; the stored prompt has the user's words). Ideas: the floating glass (GLF: glfSrc, glfCands, glfFlats) gets cheap painted copies (flats) of the transport buttons, device dials, the device tab row and the track headers, redrawn only when their content changes and only while a window covers them; panel `clear` from H19 for 'quite clear at 100 %%'. Then themes gate (tools/release-gate/themes_gate.py), boxes in Settings and device panels follow the transparency slider, screenshots dark and Light at 2194x1139 at 1.75. When H23 is released log 'glass shows what is behind it complete' and stop.") % V
    return s[:a] + new + s[b:]
edit('docs/lanes/uv-next.md', cheat)
print('docs for v' + V)
