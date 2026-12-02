#!/usr/bin/env python3
"""Task UV H28 part 2 release docs: python3 tools/design-lab/uv/release_h28b.py 0.474"""
import sys
V = sys.argv[1]
def edit(p, fn):
    s = open(p, encoding='utf-8').read(); t = fn(s); assert t != s, p; open(p, 'w', encoding='utf-8').write(t)
edit('desktop/update-notes.txt', lambda s: s.rstrip('\n') + "\nv%s: the ruler, section names, loop, Master lane and the Map's analyser strip show through glass windows (task UV)\n" % V)
ENTRY = ("## 2 December 2026, v%s: task UV H28 part 2 (lane O): ruler, section names, loop range, Master lane and the Map strip show through floating glass; glass shows what is behind it complete\n"
 "- Ruler strip (ruler numbers, section names, tempo lane, the loop band on the ruler): a small copy of that strip of the arrangement canvas (`UVR`, flat 'p:rul'), made only while a floating glass face covers it, again only when the view, loop or song changed (at most every 120 ms; 4 times a second while playing). Loop range (tint and its two lines) and the Master lane (row, loudness or waveform columns from the Master analysis, one per beat) go into the glass scene (`uvXTop`), rebuilt only when the loop, the Master view or the analysis changed (the analysis not while playing). The Map footer (analyser strip, automation history, controls, Settings button) is a painted copy ('mp', canvases twice a second while playing); the Map canvas now takes a live display place only after the device displays, so it never pushes a device display out. Painted copies now sit under the faces of lower windows (a window under another window hides what is behind it). Block 'task UV H28 part 2', hook `UV_HOOKS.glassRuler()`.\n"
 "- Audit, every floating glass surface (Settings, Mixer, other windows, menus, notifications) at Glass level Glass, transparency 100 %%, Fractals, screenshots 2194x1139 at 1.75x (tools/design-lab/uv/uv_h28b_shots.py, uv_h28_shots.py). Before -> after: ruler numbers, section names, loop band on the ruler no -> yes; loop lines and tint over the tracks no -> yes; Master lane (row, loudness map) no -> yes; Map footer strip (colour waveform, meters, history) no -> yes; Map canvas yes -> yes (live, after the device displays); playhead, clips, notes, waveforms, automation lanes and hairlines, grid yes -> yes (H19, H28 part 1); device displays, dials, values, text, tabs, transport, track headers yes -> yes (H23 part 1). Docked glass over the piano roll: unchanged by design (solid there, `gleCovered`); the piano roll under floating windows shows (live display). Not checked here: Hide mode's darker glass and real glass on the Mac.\n"
 "- Measured in the cloud (software WebGL), not on the Mac: tools/design-lab/uv/uv_h23_bench.py playing, 2 runs, main-thread script before -> after: no window 13.2/11.6 -> 13.8/11.7 %%; window over devices, headers and transport 7.8/9.2 -> 8.7/10.9 %%; window over the ruler 8.5/8.0 -> 9.6/7.9 %% (frame times dominated by software WebGL, within noise). Ruler copy 0.1 ms each; Map footer copy about 2.4 ms each in the cloud. gv_bench, no window, 2 runs, frame median and app work before -> after: scrolling 133/128 ms (4.8/4.7 ms) -> 113/135 ms (3.9/4.5 ms); time zoom 117/131 ms (4.0/3.8 ms) -> 123/139 ms (4.9/5.4 ms); pinch 140/148 ms (12.5/9.3 ms) -> 140/139 ms (12.8/9.7 ms): within the cloud noise; nothing of part 2 runs while no window covers something (the scene adds one rectangle per beat for the Master lane). Lint clean, start-up smoke clean.\n"
 "### Test: task UV H28\n"
 "1. Settings > Appearance: Glass level Glass, Glass transparency 100 %%. Open Fractals, switch the loop on over a few bars.\n"
 "2. Drag Settings up over the ruler and the section names: the coloured sections, the ruler and the blue loop band show blurred through the window; the loop's two lines carry on through the window over the tracks.\n"
 "3. Scroll down to the Master lane and drag Settings over it: the loudness map shows through the window.\n"
 "4. Drag Settings over the Map footer (the analyser strip on the left of the Map) and play: the strip and the Map show through, the strip updating about twice a second.\n"
 "5. Open the Mixer and drag Settings partly over the Mixer and the ruler: under the Mixer part you see the Mixer, not the ruler.\n"
 "6. Close the window: scrolling, zooming and playing feel as before.\n") % V
edit('docs/backlog-log.md', lambda s: s.rstrip('\n') + '\n\n' + ENTRY)
def cheat(s):
    a = s.index('- Next (H28 part 2)')
    b = s.index('\n', a)
    new = ("- H28.2 v%s: ruler strip copy `UVR` (`uvRRect`, `uvRPaint`, flat 'p:rul'), scene loop and Master lane `uvXTop`, Map footer copy 'mp', Map after device displays in glfSlow, p: flats under w: flats. Shots tools/design-lab/uv/uv_h28b_shots.py; bench uv_h23_bench.py --scen none,cover,top. Hook `UV_HOOKS.glassRuler()`.\n"
           "- ALL DONE: H8, H16, H19, H23 and H28 released ('glass shows what is behind it complete', 2 Dec). Nothing left for this task.") % V
    return s[:a] + new + s[b:]
edit('docs/lanes/uv-next.md', cheat)
print('docs for v' + V)
