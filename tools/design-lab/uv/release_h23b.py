#!/usr/bin/env python3
"""Task UV H23 part 2 release docs: python3 tools/design-lab/uv/release_h23b.py 0.457"""
import sys
V = sys.argv[1]
def edit(p, fn):
    s = open(p, encoding='utf-8').read(); t = fn(s); assert t != s, p; open(p, 'w', encoding='utf-8').write(t)
edit('desktop/update-notes.txt', lambda s: s.rstrip('\n') + "\nv%s: Settings, windows and the device panels follow Glass transparency; track names stay readable in light themes (task UV)\n" % V)
ENTRY = ("## 1 December 2026, v%s: task UV H23 part 2 (lane O): the boxes in Settings and the device panels follow Glass transparency; glass shows what is behind it complete\n"
 "- Why they did not follow: the studio look's thGlass holds `--ga` at 0.9 or more, so Settings' boxes, windows, sheets and the device panels stayed nearly solid at 100 %%. New `--uvga` (1 minus Glass transparency while the glass engine runs, 1 in Solid, set by `uvInk` after applyTrans and gleApply). Settings boxes 0.74 at 0 %% to 0.5 at 100 %%; windows and sheets use the live fix's faint tint for real (0.14 in dark themes, at least 0.7 in light themes so grey text stays readable over light lanes; the live fix's line was edited in place, no second override); the device rail and picture face about 0.9 at 0 %% to 0.36 and 0.42 at 100 %% (were fixed 0.5 and 0.55).\n"
 "- Readability at 100 %% in every theme (new tools/design-lab/uv/uv_h23_read.py: text contrast against what is really behind it, Settings over the headers, devices and transport): in light themes the see-through track headers put white names on light lanes (contrast 1.2 to 1.5). `uvInk` now gives the names the theme's ink where the row behind is light (worked out from the lane colour, the header tint and the slider; only when the theme or slider changes). After: every theme's Settings, header, device and transport texts at 4.5 or more, except a group name on a yellow group lane in Blueprint light (4.3) and the LUFS value at the transport's right end, which is cut off by the transport's own width at 2194 px (layout, not glass; for lane A). The two small grey transport labels (max peak, the T- line) are a little lighter (were 4.15). Themes gate (tools/release-gate/themes_gate.py): pass, 10 colour sets. Screenshots at 2194x1139 at 1.75, Orbit dark and Chart light, Glass level Glass, checked.\n"
 "- Measured in the cloud, not on the Mac (uv_h23_bench, playing, 6 s): main-thread script 14.0 / 10.1 %% before (no window / Settings covering) and 13.4 / 9.8 %% after; CSS only, no new per-frame work. Lint clean, start-up smoke clean.\n"
 "- H19 and H23 are released: **glass shows what is behind it complete**.\n"
 "### Test: task UV H23\n"
 "1. Settings > Appearance: Glass level Glass, Glass transparency 100 %%. The Settings window is now see-through glass (blurred clips behind it); the dark boxes inside it are lighter. Move the slider to 0 %%: window and boxes become solid as before.\n"
 "2. The same with the device panels: at 100 %% the panel behind each device's knobs is more see-through; at 0 %% it is solid.\n"
 "3. Pick a light theme (Chart, Patent drawing light): the track names in the see-through headers are now dark and readable; the Settings window keeps more tint so its grey text stays readable.\n"
 "4. Glass level Solid: everything as before.\n") % V
edit('docs/backlog-log.md', lambda s: s.rstrip('\n') + '\n\n' + ENTRY)
def cheat(s):
    a = s.index('- Next run: H23 part 2')
    b = s.index('\n', a)
    new = ("- H23.2 v%s: `--uvga` (true slider, not thGlass's held --ga) for Settings boxes, .fwin/.sheet (in the live fix line), dvrail/dvface; `--uvwmin` window tint floor (0.7 in tm-light); `uvInk` (html.uvink/uvinks: header names in the theme ink on light rows). Check tools/design-lab/uv/uv_h23_read.py. Hook `UV_HOOKS.ink()`.\n"
           "- H8, H16, H19 and H23 all released: this task stops (nothing left to build).") % V
    return s[:a] + new + s[b:]
edit('docs/lanes/uv-next.md', cheat)
print('docs for v' + V)
