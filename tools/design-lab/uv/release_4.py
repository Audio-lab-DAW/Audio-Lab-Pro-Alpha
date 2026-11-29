#!/usr/bin/env python3
"""Task UV-3b release docs: python3 tools/design-lab/uv/release_4.py 0.354 (after uv_4.py and the VERSION bump)."""
import sys, re
V = sys.argv[1]

def edit(p, fn):
    s = open(p, encoding='utf-8').read(); t = fn(s); assert t != s, p; open(p, 'w', encoding='utf-8').write(t)

LINE = ("- Task UV (view engine, lane O, the user's UX1 picks S9 S13 S14 S10 S11): **view engine complete**, v%s: "
        "UV-3b S11: a fast stroke in the piano roll (paint, erase, mute, velocity, CC drawing) uses every point the mouse reported, not one per frame; "
        "`UV_HOOKS.ahead(e)` gives the predicted point for drag ghosts (lanes A and F may adopt it; never used for a committed result).\n") % V
def _ws(s):
    m = re.search(r"- Task UV \(view engine, lane O[^\n]*\n", s)
    assert m, 'claim line'; return s[:m.start()] + LINE + s[m.end():]
edit('docs/device-backlog-2026-11-25.md', _ws)
edit('desktop/update-notes.txt', lambda s: ("Smoother freehand drawing (v%s): a fast stroke in the piano roll paints every step and draws the curve you made.\n" % V) + s)
def _vb(s):
    s = re.sub(r"\| UV-3 \| S10, S11 \|([^\n]*)\| \*\*part a done\*\*[^\n]*\|\n",
               lambda m: "| UV-3 | S10, S11 |" + m.group(1) + "| **done** (v0.344 S10 fling; v%s S11 coalesced and predicted points) |\n" % V, s, count=1)
    s = s.replace("\n## Measurements\n",
        "\n## UV-3 part b: what changed in the code (v%s)\n\n"
        "- One capture-phase `pointermove` listener on `prc` (block before `askChoice`; lane A's handler is not edited). While `pd.k` is paint, erase, mute, vel or cc, "
        "the event's `getCoalescedEvents()` points (at most 24, oldest first, the last one skipped because the real event follows) are dispatched to `prc` as non-bubbling pointermoves, so lane A's own handler sees each one. `UVC.rep` guards against re-entry.\n"
        "- The arrangement has no freehand pencil (automation points are placed and dragged one by one), so nothing to do there; lane C's step sequencer lanes are cells, not strokes.\n"
        "- Predicted points: `UV_HOOKS.ahead(e)` returns the last `getPredictedEvents()` point (or the event's own); for drag ghosts only (lanes A, F), never for what is committed. `UV_HOOKS.replaying()`.\n"
        "- Test `tools/ui-tests/taskUV_4.py` (synthetic coalesced points after a real mouse press).\n\n## Measurements\n" % V, 1)
    return s
edit('docs/view-build.md', _vb)
ENTRY = ("## 29 November 2026, v%s: task UV-3b, coalesced and predicted points (lane O, pick S11); view engine complete\n\n"
         "- A fast stroke in the piano roll (paint, erase, mute, velocity, CC) now uses every point the mouse reported between frames, through lane A's own handler (capture listener, no other lane's code edited).\n"
         "- `UV_HOOKS.ahead(e)`: the predicted pointer point for drag ghosts; lanes A and F may adopt it for their ghosts (never for committed results).\n"
         "- Edit script `tools/design-lab/uv/uv_4.py`, test `taskUV_4.py`, lint clean, quick smoke clean.\n"
         "- view engine complete\n") % V
edit('docs/backlog-log.md', lambda s: s.rstrip('\n') + '\n\n' + ENTRY)
print('UV-3b docs for v' + V)
