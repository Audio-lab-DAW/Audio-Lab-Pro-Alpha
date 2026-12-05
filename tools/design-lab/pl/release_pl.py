"""Task PL: the release. On a fresh main (git checkout index.html; git pull --rebase first):   python3 tools/design-lab/pl/release_pl.py 0.XXX
Re-runs pl_edit.py on index.html, sets VERSION, runs desktop/scripts/sync-app.js (app-version-dev.json, never app-version.json), adds one line to
desktop/update-notes.txt and the 'task PL' entry to docs/backlog-log.md (appended, never replaced)."""
import sys, re, os, subprocess, datetime
V = sys.argv[1]; assert re.fullmatch(r'0\.\d{3}', V), V
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')); os.chdir(ROOT)
now = datetime.datetime.utcnow().strftime('%d %b %Y, %H:%M UTC')
subprocess.run(['python3', 'tools/design-lab/pl/pl_edit.py', 'index.html'], check=True)
s = open('index.html', encoding='utf-8').read()
m = re.findall(r"const VERSION='([\d.]+)'", s); assert len(m) == 1 and float(V) > float(m[0]), (m, V)
s = s.replace("const VERSION='%s'" % m[0], "const VERSION='%s'" % V, 1); open('index.html', 'w', encoding='utf-8').write(s)
subprocess.run(['node', 'desktop/scripts/sync-app.js'], check=True)
def rw(p, f):
    t0 = open(p, encoding='utf-8').read(); t = f(t0); assert t != t0, p; open(p, 'w', encoding='utf-8').write(t)
rw('desktop/update-notes.txt', lambda t: t.rstrip('\n') + '\n' + f"v{V}: task PL: the planets cast shadows on each other (Settings button, splash, About); the Settings button zooms less and moves slower; About tilted further; the splash stays 2 s\n")
rw('docs/backlog-log.md', lambda t: t.rstrip('\n') + f"""

## task PL: planet animation changes, v{V} ({now})
The user (4 Dec 15:23, yes 5 Dec 03:55): the Settings button zooms in less and moves slower, the sun's light glows up slowly, the planets cast shadows on each other (button, splash, About), About tilted further down, the splash stays 2 s.
- Settings mark (sm_block.js, SM.K): open zoom 0.85 x the bar height (was 1.6; cut by the bar only where it reaches it); hover tilt 250 ms (was 140), quick lap 800 ms (was 450); light on 400 ms ease-in-out (was 90), zoom in 450 ms with a gentle cubic ease-out (was 180); close: light off 300 ms, zoom out 350 ms; press unchanged.
- Shadows of planets on planets: one helper `plEclDraw` (with `plEclLit`, `plEclLens`, `plEclSub`, `plEclNear`; source tools/design-lab/pl/pl_ecl.js, in the splash's early script so the splash, About and the Settings mark share it). The sun is an extended light source: from each point of a moon's visible disc the share of the sun's disc not hidden by the other moons (lens overlap of the two angular discs) is the light; umbra 0, penumbra a soft fade, laid on in the moon's own night colour (close to the ground), on top of the terminator and the orbit shadows. Sampled on a small grid only when a moon is near alignment (quick angle test), so it costs nothing most frames. Transit and occultation: the sun is drawn between the far and near moons, so a moon in front hides the sun's disc where the projection overlaps (seen in About's flatter view).
- Splash (SPLBG fdraw): only the eclipses were added (fecl after each moon); the drawing is otherwise unchanged. A place may pass its own tilt (d.q); the splash keeps cos i 0.42.
- About: the planets seen 10 degrees more obliquely (cos i 0.42 -> 0.256, `PL_ABQ`; fb_block.js has the same line).
- Splash: stays 2000 ms after loading is done (SP1.hold, set in the PL block after lane Q's 1000 ms live fix), then fades as before.
- Code: tools/design-lab/pl/pl_edit.py (re-runnable; it also writes the SM block from sm_block.js where it stands), release_pl.py; `PL_HOOKS`. Test tools/ui-tests/taskPL.py (# for: task PL) 21/21; taskSM.py updated to the new timings 27/27; taskFB 26/26; lint clean. Stills: tools/design-lab/pl/stills/ (dark and Light at 2194x1139 at 1.75x: open mark, an eclipse in the mark, the splash and About). The Electron start-up smoke could not start in this cloud session (it times out the same way on unchanged main); the Chromium start-up in the tests showed no console errors.
Test:
  1. Click the 4:2:1 button at the left of the transport bar: the sun glows up slowly and the mark grows a little (not past the bar); hover it: it tilts and turns more slowly.
  2. Watch the splash or About until two moons line up with the sun: the outer one darkens where the inner one's shadow falls (dark core, soft edge).
  3. Open About: the orbits are seen flatter than before; the inner moon passes over the sun's disc.
  4. Start the app: after loading the splash stays about 2 seconds, then fades.
- Summary: task PL released v{V}: planets shade each other (shared plEclDraw in the Settings mark, splash and About), Settings mark zoom 0.85 and slower timings, About tilted 10 degrees further, splash holds 2 s; stills in tools/design-lab/pl/stills/.
""")
print('PL release prepared for v%s' % V)
