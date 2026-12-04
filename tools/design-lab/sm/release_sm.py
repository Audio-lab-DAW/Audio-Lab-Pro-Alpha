"""Task SM: the release. On a fresh main (git pull --rebase first):
    python3 tools/design-lab/sm/release_sm.py 0.XXX
Re-runs sm_edit.py on index.html, sets VERSION, runs node desktop/scripts/sync-app.js (writes app-version-dev.json, never app-version.json),
adds one line to desktop/update-notes.txt and the 'task SM' entry to docs/backlog-log.md (appended, never replaced). Then: lint, taskSM.py, smoke, push."""
import sys, re, os, subprocess, datetime
V = sys.argv[1]; assert re.fullmatch(r'0\.\d{3}', V), V
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')); os.chdir(ROOT)
now = datetime.datetime.utcnow().strftime('%d %b %Y, %H:%M UTC')
subprocess.run(['python3', 'tools/design-lab/sm/sm_edit.py', 'index.html'], check=True)
s = open('index.html', encoding='utf-8').read()
m = re.findall(r"const VERSION='([\d.]+)'", s); assert len(m) == 1 and float(V) > float(m[0]), (m, V)
s = s.replace("const VERSION='%s'" % m[0], "const VERSION='%s'" % V, 1); open('index.html', 'w', encoding='utf-8').write(s)
subprocess.run(['node', 'desktop/scripts/sync-app.js'], check=True)
def rw(p, f):
    t0 = open(p, encoding='utf-8').read(); t = f(t0); assert t != t0, p; open(p, 'w', encoding='utf-8').write(t)
rw('desktop/update-notes.txt', lambda t: t.rstrip('\n') + '\n' + f"v{V}: task SM: the Settings mark: the 4:2:1 logo orbits slowly at the left of the transport bar, tilts and spins on hover, lights up and zooms when Settings opens; Cmd+, / Ctrl+, opens and closes Settings\n")
rw('docs/backlog-log.md', lambda t: t.rstrip('\n') + f"""

## task SM: the animated 4:2:1 Settings mark, v{V} ({now})
The user's B9 design (4 Dec, "yes mark"), with the snappier SM brief. The logo at the left end of the transport bar is no longer a tile: the mark sits loose on the bar (still a real button, aria-label Settings, aria-expanded follows Settings, focus ring for keyboard focus only).
- Drawing (one canvas, slot-wide and bar-high, device pixels): orbits 3u/5u/7u, sun 0.9u, moons 0.5u/0.56u/0.72u; clock phi with inner 4 phi, middle 240 + 2 phi, outer 120 + phi; tilt S7 (c 1 -> 0.42, turn 18 degrees together). Small size: 1 px orbits, moons x2 and sun x1.5, back to the locked radii as it zooms.
- States: idle orbit (one outer lap per 24 s, at most 30 redraws a second, paused when hidden or unfocused, still in Light mode); hover tilt 140 ms plus one quick lap 450 ms; press 0.94 in 60 ms, spring 1.03 back in 160 ms; open: light 90 ms, zoom 180 ms until the tilted outer orbit is 1.6 x the bar height, cut at the bar edges, soft fade at the slot's right edge (slot width unchanged); close: light off 90 ms, zoom out 160 ms, quick lap, untilt unless hovered. Reduced motion: still at the logo, 100 ms fades.
- Light: terminators (cos a = s.v) on every moon, dark side close to the ground; extended-sun umbra and penumbra on every outer orbit (yP = -Rs + (rm + Rs) Ro/Rm, yU = Rs + (rm - Rs) Ro/Rm) and faint wedges on the ground, every frame.
- Keys: Mod+, was already the Settings command (open only) and had no clash (no other command, key preset or desktop menu uses it); it now opens and closes Settings from anywhere (also in text fields) unless the user rebinds it. Escape closes Settings and returns focus to where it was. Palette: "Settings (open or close)".
- Theme tokens (optional): --tm-mark-gold, --tm-mark-ice, --tm-mark-ring; defaults #F5C542, #8FD0F5, #6E7FC0 (darker on light themes); ground from LOOK.tm.
- Code: `tools/design-lab/sm/sm_block.js` + `sm_block.css` via `sm_edit.py` (inside the app's block, before its end); `SM`, `sm*`, `SM_HOOKS`; renderLogo now mounts the mark (the old atom button and its glow are gone). Test `tools/ui-tests/taskSM.py` (# for: task SM). Stills: `tools/design-lab/sm/stills/` (dark and Light, idle, hover, press, open, closing, closed).
- Test:
  1. Look at the left end of the transport bar: the 4:2:1 mark orbits slowly, no tile around it.
  2. Hover it: it tilts and makes one quick turn; move away: it lies flat again.
  3. Click it: the sun lights up and the mark zooms to fill the bar's height while Settings opens; click again: it zooms out, makes a quick turn and lies flat.
  4. Press Cmd+, (Ctrl+, on Windows) anywhere: Settings opens; press it again or Escape: Settings closes and the focus goes back.
  5. Turn on Reduce motion in macOS: the mark stands still; hover and click only fade.
- Summary: task SM released v{V}: the animated 4:2:1 Settings mark in the transport bar (orbit, hover tilt and lap, press spring, light and zoom on open, Cmd+, / Ctrl+, toggle); stills in tools/design-lab/sm/stills/.
""")
print('SM release prepared for v%s' % V)
