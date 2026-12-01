#!/usr/bin/env python3
"""Task UV H23 part 1 release docs: python3 tools/design-lab/uv/release_h23a.py 0.448"""
import sys
V = sys.argv[1]
def edit(p, fn):
    s = open(p, encoding='utf-8').read(); t = fn(s); assert t != s, p; open(p, 'w', encoding='utf-8').write(t)
edit('desktop/update-notes.txt', lambda s: s.rstrip('\n') + "\nv%s: glass windows show the transport buttons, device dials and values, the device tab row and the track headers behind them, blurred (task UV)\n" % V)
ENTRY = ("## 1 December 2026, v%s: task UV H23 part 1 (lane O): glass windows show the page elements behind them\n"
 "- What was missing: a glass window (Settings, floating windows, sheets) showed the clips and the device display boxes behind it, but the transport bar, the device dials and values, the tab row on top of the device chain and the track headers came out as a flat dark colour: they are page elements, and the floating glass (GLF) only sampled the arrangement scene and canvases.\n"
 "- Painted copies (`UVP`, `uvPPaint`): those four areas (#tr, #fxTitle, #fxin, #hdrcol) are painted onto small 2D canvases (box colours, borders, text, input values, SVG icons and dials, meter canvases) and given to the floating glass as flats. The device displays keep their own live copies.\n"
 "- Cost: nothing while no window covers them (no observer, no painting). While covered, a copy is painted again only when its content changes (MutationObserver and scroll; values written again unchanged are ignored), after the frame so it never forces an extra layout, at most twice a second while playing (meter canvases once a second), and only the small parts that changed (a clock digit, a meter) when it can. Moving a window does not repaint anything.\n"
 "- Under a window the docked panels' colour follows Glass transparency (track header column almost clear, transport and devices half clear at 100 %%), and window faces use H19's `clear` (0.55 x Glass transparency; menus stay frosted). glfSlow, glfFlats and glfTick (floating glass) got one hook each (`uvPDockA`, `uvPSlow`, `uvPFlats`, `uvPClr`, `uvPAfter`).\n"
 "- Measured in the cloud, not on the Mac (software WebGL, Fractals song playing, tools/design-lab/uv/uv_h23_bench.py; Settings over the headers, devices and transport): painting the copies took about 15 to 25 ms of script per second (in the cloud; about 4 paints a second, mostly partial); main-thread script time while covered 7.8 and 9.2 %% after against 6.3 and 9.7 %% before (within the cloud's noise); no window: no painting. gv_bench (no window): pinch frame time median 162 ms before and after, app work 4.8 to 10.0 ms before, 5.3 to 11.6 ms after. Lint clean, start-up smoke clean.\n"
 "- Next (H23 part 2): the boxes inside Settings and the device panels follow the transparency slider, the themes gate and text readability at 100 %% in every theme, screenshots dark and Light.\n"
 "### Test: task UV H23\n"
 "1. Settings > Appearance: Glass level Glass, Glass transparency 100 %%. Play the song. Drag the Settings window down and left so it covers the track headers, the device chain and the transport bar.\n"
 "2. Behind the window you now see, blurred: the track headers (names, M and S, volume, meters), the device dials and values, the tab row above the devices, and the transport buttons and clock. Before, those parts were plain dark.\n"
 "3. While it plays, the meters and the clock behind the window change about once or twice a second (on purpose, to save CPU).\n"
 "4. Move the window around: it stays smooth. Glass transparency 50 %% and 0 %%: what is behind gets more frosted and darker.\n"
 "5. Open the Performance panel (CPU read-out) with and without the window over those parts while playing: the Interface figure should be about the same. Send the numbers.\n"
 "6. Glass level Light and Solid: as before (Solid shows no glass).\n") % V
edit('docs/backlog-log.md', lambda s: s.rstrip('\n') + '\n\n' + ENTRY)
def cheat(s):
    a = s.index('- Next run: H23 (every glass element')
    b = s.index('\n', a)
    new = ("- H23.1 v%s: painted copies `UVP` (#tr, #fxTitle, #fxin, #hdrcol) as GLF flats 'p:<k>' (`uvPPaint` walk, `uvPSvg`, partial `regs`, `uvPRun` after the frame, `uvPWatch` MutationObserver only while covered, `uvPAfter`); dock alpha `uvPDockA`, window faces clear `uvPClr`. Hook `UV_HOOKS.paintStats()`. Bench tools/design-lab/uv/uv_h23_bench.py (none/cover/move while playing).\n"
           "- Next run: H23 part 2: boxes inside Settings and the device panels follow the transparency slider (they are near opaque at 100 %%); themes gate (tools/release-gate/themes_gate.py) and text readability at 100 %% in every theme, fix what fails; screenshots dark and Light at 2194x1139 at 1.75 (glass level Glass). Then log 'glass shows what is behind it complete' and stop.") % V
    return s[:a] + new + s[b:]
edit('docs/lanes/uv-next.md', cheat)
print('docs for v' + V)
