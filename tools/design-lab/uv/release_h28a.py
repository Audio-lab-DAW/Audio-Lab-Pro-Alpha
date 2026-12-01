#!/usr/bin/env python3
"""Task UV H28 part 1 release docs: python3 tools/design-lab/uv/release_h28a.py 0.464"""
import sys
V = sys.argv[1]
def edit(p, fn):
    s = open(p, encoding='utf-8').read(); t = fn(s); assert t != s, p; open(p, 'w', encoding='utf-8').write(t)
edit('desktop/update-notes.txt', lambda s: s.rstrip('\n') + "\nv%s: notes, waveforms and automation show through the glass; device boxes no longer drop out behind glass windows (task UV)\n" % V)
ENTRY = ("## 1 December 2026, v%s: task UV H28 part 1 (lane O): notes, waveforms and automation show through every glass surface; device boxes stay\n"
 "- Cause (b, c): the picture every glass surface blurs (gleBuild: the docked header glass and all floating glass layers share it) held only lanes and clip rectangles. Now it also carries MIDI notes (one rectangle each), audio waveforms (up to 160 bars per clip), automation hairlines over clips (lanes folded, as dsAutoOver) and open automation lanes (row, curve, fill). Scene units (beats, px), so scroll and zoom never rebuild it; cached per clip (`UVX.C`), rebuilt only when the song changed (`changed()`, at most every 150 ms) or a once-a-second check sees recording or automation write. Nothing of it runs while the glass engine is off. Block 'task UV H28 part 1', `uvXBuild`, `uvXClip`, hook `UV_HOOKS.glassContent()`.\n"
 "- Cause (a), from the code (not reproduced on real glass): a painted copy (H23 part 1) left a hole for every canvas that had ever been one of the 12 live displays (`_glfS` stays on a canvas); a display pushed out of the 12 (the large Map, knob canvases) left a hole with nothing under it. Now only canvases that are live right now leave a hole, the others are painted into the copy, and the copies repaint when that set changes (`UVP.live` in `uvPSlow`).\n"
 "- Audit (Fractals, Glass level Glass, transparency 100 %%, Settings over the arrangement and the devices, screenshots 2194x1139 at 1.75x, tools/design-lab/uv/uv_h28_shots.py). Before -> after: clip bodies yes -> yes; grid yes -> yes (H19); notes no -> yes; automation hairlines over clips no -> yes; open automation lanes (row and curve) no -> yes; audio waveforms no -> yes (built, not looked at on a real audio clip); device displays behind a window sometimes missing -> fixed in code; parameters, dials, text, tabs, transport yes -> yes (H23 part 1 copies). Still open: ruler, section names, loop range and Master lane behind a floating window (outside the arrangement picture), the piano roll behind the docked glass, the Map on real glass (live fix v0.455).\n"
 "- Measured in the cloud (software WebGL), not on the Mac: Fractals gives 17,315 extra rectangles, a full build 2.1 ms, then per-clip cache hits. uv_h23_bench playing, Settings covering, 2 runs each: frame median 133-150 ms before, 133 ms after; main-thread script 9.2-9.3 %% before, 8.0-8.8 %% after; no window 12.2 / 12.1 %%. No measurable difference. Lint clean, start-up smoke clean.\n"
 "### Test: task UV H28\n"
 "1. Settings > Appearance: Glass level Glass, Glass transparency 100 %%. Open a song with MIDI clips (Fractals). Drag Settings over the clips: the notes inside the clips now show blurred through the window.\n"
 "2. Draw clip automation (Volume) on a track with its lanes folded: the coloured line over the clips shows through the window and through the track headers when you scroll the clip under them.\n"
 "3. Open that automation lane: the lane row and its curve show through the window too.\n"
 "4. An audio clip under the window: its waveform shows.\n"
 "5. Move Settings over the device chain and play: the black display boxes stay behind the parameters; click 'i' to collapse and expand a device: nothing drops out.\n"
 "6. Edit a note in the piano roll or move a clip: the picture behind the glass follows within a moment. Scrolling and zooming feel as before.\n") % V
edit('docs/backlog-log.md', lambda s: s.rstrip('\n') + '\n\n' + ENTRY)
def cheat(s):
    a = s.index('- H8, H16, H19 and H23 all released')
    b = s.index('\n', a)
    new = ("- H28.1 v%s: scene content `UVX` (`uvXBuild`/`uvXClip`/`uvXLine`/`uvXPoly`, wraps gleSig/gleBuild, changed() bumps `UVX.ver`, `uvXQuick` once a second); live display holes only for `UVP.live`. Shots tools/design-lab/uv/uv_h28_shots.py. Hook `UV_HOOKS.glassContent()`.\n"
           "- Next (H28 part 2): ruler, section names, loop range, Master lane behind floating windows; then log 'glass shows what is behind it complete'. H8 part 3 and H16 were already released (v0.421, v0.422, v0.432): nothing to build.") % V
    return s[:a] + new + s[b:]
edit('docs/lanes/uv-next.md', cheat)
print('docs for v' + V)
