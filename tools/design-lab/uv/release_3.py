#!/usr/bin/env python3
"""Task UV-3a release docs: python3 tools/design-lab/uv/release_3.py 0.342 (after uv_3.py and the VERSION bump)."""
import sys, re
V = sys.argv[1]

def edit(p, fn):
    s = open(p, encoding='utf-8').read(); t = fn(s); assert t != s, p; open(p, 'w', encoding='utf-8').write(t)

LINE = ("- Task UV (view engine, lane O, the user's UX1 picks S9 S13 S14 S10 S11, one step per run): **step UV-3a done**, v%s: "
        "S10 grab and fling: the middle mouse button grabs the arrangement and the song overview anywhere; let go while moving and the view glides on "
        "(0.998 per ms), as it now also does after the background drag and the overview drag; a click, wheel or key stops it; none with reduced motion or while Follow holds the view. "
        "UV-2b closed without code: the glass engine reads the arrangement as rectangles (scene), not as a canvas copy, except over the overview, where the tiles are off. "
        "Next: UV-3b (S11 coalesced and predicted points), then 'view engine complete'.\n") % V
def _ws(s):
    m = re.search(r"- Task UV \(view engine, lane O[^\n]*\n", s)
    assert m, 'claim line'; return s[:m.start()] + LINE + s[m.end():]
edit('docs/device-backlog-2026-11-25.md', _ws)
def _notes(s):
    s = s.replace("The arrangement redraws less:", "Arrangement (v0.341): redraws less:", 1)
    return ("Grab and fling (v%s): drag the arrangement or the overview with the middle mouse button; let go while moving and it glides on, a click stops it.\n" % V) + s
edit('desktop/update-notes.txt', _notes)
def _vb(s):
    s = re.sub(r"\| UV-3 \| S10, S11 \|([^\n]*)\| \|\n", lambda m: "| UV-3 | S10, S11 |" + m.group(1) + "| **part a done** (v%s: S10 fling, no rubber band); part b (S11) next |\n" % V, s, count=1)
    s = s.replace("## UV-2 part b (next)\n\nThe glass engine (`upload()` in the engine) reduces the whole arrangement canvas to its first pyramid level every time the arrangement changed. With `UV_HOOKS.tiles()` it can move its small copy by dx/dy and reduce only the painted rectangles.",
        "## UV-2 part b: closed without code (28 Nov)\n\nThe plan assumed the glass engine reduces the whole arrangement canvas (`upload()`) after every change. It does not: over the track rows it reads the arrangement as a scene (`GLF.src==='scene'`: rectangles sent to the GPU, `setScene`), and takes a canvas copy (`setBackdrop(arr)`) only over the song overview (and the full piano roll), where the tiles are off anyway. Nothing to read from `UV_HOOKS.tiles()`; the hook stays for later.\n\n"
        "## UV-3 part a: what changed in the code (v%s)\n\n- One block before `askChoice`, capture-phase listeners only (no other lane's code edited). Middle button on `arr` or `#ovwL`: grab (`UVF.g`), the view follows the pointer as the background drag does; `mousedown` default prevented (no autoscroll).\n"
        "- On release: the pointer's points of the last 100 ms give the velocity; still for 60 ms = no fling; under 0.25 px/ms = no fling. `uvFling` glides with 0.998 per ms (exact distance per frame dt), stops below 0.02 px/ms; an axis that cannot move any more stops (song start and end, last track).\n"
        "- The existing left drags fling too: `ad.k==='pan'` (empty space) and the overview drag (`OVW.d.moved`).\n- Stops: any pointerdown, wheel, key; reduced motion (`uvStill`) and `FLOCK()` never fling.\n"
        "- Left out: the rubber band at the ends (`clampV` already allows 40 %% of a view before the start; an overshoot past `clampV` would need lane A's drawing of negative time).\n- Hooks: `UV_HOOKS.flinging()`, `UV_HOOKS.stopFling()`. Test `tools/ui-tests/taskUV_3.py` (13 checks, real mouse input).\n" % V)
    return s
edit('docs/view-build.md', _vb)
ENTRY = ("## 28 November 2026, v%s: task UV-3a, grab and fling (lane O, pick S10); UV-2b closed\n\n"
         "- Middle mouse button grabs the arrangement and the overview; letting go while moving glides on at 0.998 per ms; the background drag and the overview drag fling too. A click, wheel or key stops it; none with reduced motion or while Follow holds the view; stops at the song start and end. No rubber band (see docs/view-build.md).\n"
         "- UV-2b needs no code: the glass engine reads the track rows as a scene, not as a canvas copy.\n"
         "- Edit script `tools/design-lab/uv/uv_3.py`, test `taskUV_3.py` 13/13, lint clean, quick smoke clean. Hooks `UV_HOOKS.flinging()`, `UV_HOOKS.stopFling()`.\n"
         "- To try on the Mac: middle-drag the arrangement and flick; a Magic Mouse or trackpad has no middle button, so there the left drag on empty space flings.\n") % V
edit('docs/backlog-log.md', lambda s: s.rstrip('\n') + '\n\n' + ENTRY)
print('UV-3a docs for v' + V)
