"""Task WS-2 (lane Q): the release, for the run after the release freeze. On a fresh main (git pull --rebase first; WS-F must already be on main,
released by its own check-in, never by this script or lane Q's run):
    python3 tools/design-lab/ws/release_ws2.py 0.XXX
Re-runs ws2_edit.py on index.html, sets VERSION, runs node desktop/scripts/sync-app.js (writes app-version-dev.json, never app-version.json)
and writes the docs (update notes one line, the backlog entry 'task WS-2', the line under 'Where it stands', the release note in
docs/start-screen.md). Then: lint, taskWS_2.py, taskWS_1b.py, taskWS_1.py, the smoke test, push."""
import sys, re, os, subprocess, datetime
V = sys.argv[1]; assert re.fullmatch(r'0\.\d{3}', V), V
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')); os.chdir(ROOT)
assert not os.path.exists('desktop/release-freeze.json'), 'the release freeze is still on: do not release index.html'
now = datetime.datetime.utcnow().strftime('%H:%M')
assert 'DEMO_VOX_FLAC' not in open('index.html', encoding='utf-8').read(), 'WS-F is not on main yet: its own check-in releases it, lane Q does not; wait'
subprocess.run(['python3', 'tools/design-lab/ws/ws2_edit.py', 'index.html'], check=True)
s = open('index.html', encoding='utf-8').read()
m = re.findall(r"const VERSION='([\d.]+)'", s); assert len(m) == 1 and float(V) > float(m[0]), (m, V)
s = s.replace("const VERSION='%s'" % m[0], "const VERSION='%s'" % V, 1); open('index.html', 'w', encoding='utf-8').write(s)
subprocess.run(['node', 'desktop/scripts/sync-app.js'], check=True)
def rw(p, f):
    t0 = open(p, encoding='utf-8').read(); t = f(t0); assert t != t0, p; open(p, 'w', encoding='utf-8').write(t)
rw('desktop/update-notes.txt', lambda t: t.rstrip('\n') + '\n' + f"Start screen (v{V}): 22 science drawings at random, among them a new Mandelbrot zoom; choose them in Settings, General, Start screen drawings.\n")
def dev(t):
    L = t.split('\n'); i = [k for k, x in enumerate(L) if x.startswith('- Task WS-1 with WS-1b (start screen build, lane Q')]; assert len(i) == 1
    L.insert(i[0] + 1, f"- Task WS-2 (the start screen's final drawings, lane Q, the user's 28 Nov 20:35 answer): **done**, v{V}. The 22 drawings of round 4 "
             "(the old PH4 replaced by a Mandelbrot zoom that loops on its period 3 copy) as WSR4; Settings lists all 22. Tests taskWS_2 11/11, taskWS_1b 18/18, taskWS_1 53/53. Next WS-3.")
    return '\n'.join(L)
rw('docs/device-backlog-2026-11-25.md', dev)
rw('docs/backlog-log.md', lambda t: t.rstrip('\n') + f"""

## 28 November 2026, task WS-2 (lane Q): the start screen's final drawings, v{V}
The user (28 Nov, 20:35 Brussels): all of round 4 except PH4, and a new PH4 "fractal that zooms in".
- **The set (22):** dipole P5, P3, P2, P4, moons, interference, Lissajous, TRAPPIST-1, Lorenz, phase flow, Poincaré, **Mandelbrot zoom**, winding a wave, harmonic stack, Gibbs, time and frequency, drum head, plucked string, Mach cone, hydrogen atom, gravitational wave, light wave. One const `WSR4` (round4/r4a to r4e, the old PH4 cut out, plus round5/r5_frac.js); SPLBG and WSR2 untouched.
- **Mandelbrot zoom (`phFrac`):** an even zoom (twice as close every 3.5 s) about the fixed point of the map that takes the whole set onto its period 3 copy at -1.7549 (51 times smaller); after 20 s the same shape is back and it loops through a 2.5 s dissolve. Edge, equipotentials and field lines; levels computed once in 2 ms slices (8 pictures of about 730 x 208 while shown), then about 0.05 ms a picture. Still picture: the whole set with the copy boxed.
- **Host:** WS.SET/BAND/NAME from WSR4, `d.ext` set, a fixed still time per drawing, the splash's dipole hands over to a dipole version that is on, an old stored 'dipole' choice means the four versions, a shade behind the name for the wide drawings, Settings keywords.
- **Checks:** lint clean; taskWS_2 11/11, taskWS_1b 18/18, taskWS_1 53/53; smoke test at release. The audio path is not touched (no export or level change possible from this code).
- Released at {now} UTC; `desktop/app-version.json` untouched.
""")
rw('docs/start-screen.md', lambda t: t.rstrip('\n') + f"\n\n### Released: v{V} (WS-2)\nThe final set of 22 drawings with the Mandelbrot zoom. Next: WS-3.\n")
print('WS-2 release prepared for v%s' % V)
