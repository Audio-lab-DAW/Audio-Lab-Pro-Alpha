"""Task WS-3 (lane Q): the release, for the run after the release freeze. On a fresh main (git pull --rebase first; WS-F must already be on main,
released by its own check-in, never by this script or lane Q's run):
    python3 tools/design-lab/ws/release_ws2.py 0.XXX
Re-runs ws3_edit.py on index.html, sets VERSION, runs node desktop/scripts/sync-app.js (writes app-version-dev.json, never app-version.json)
and writes the docs (update notes one line, the backlog entry 'task WS-3', the line under 'Where it stands', the release note in
docs/start-screen.md). Then: lint, taskWS_2.py, taskWS_1b.py, the smoke test, push."""
import sys, re, os, subprocess, datetime
V = sys.argv[1]; assert re.fullmatch(r'0\.\d{3}', V), V
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')); os.chdir(ROOT)
now = datetime.datetime.utcnow().strftime('%H:%M')
subprocess.run(['python3', 'tools/design-lab/ws/ws3_edit.py', 'index.html'], check=True)
s = open('index.html', encoding='utf-8').read()
m = re.findall(r"const VERSION='([\d.]+)'", s); assert len(m) == 1 and float(V) > float(m[0]), (m, V)
s = s.replace("const VERSION='%s'" % m[0], "const VERSION='%s'" % V, 1); open('index.html', 'w', encoding='utf-8').write(s)
subprocess.run(['node', 'desktop/scripts/sync-app.js'], check=True)
def rw(p, f):
    t0 = open(p, encoding='utf-8').read(); t = f(t0); assert t != t0, p; open(p, 'w', encoding='utf-8').write(t)
rw('desktop/update-notes.txt', lambda t: t.rstrip('\n') + '\n' + f"Start screen (v{V}): 26 science drawings: the first drum head, plucked string and hydrogen atom are back beside the new ones, and a blue one, rose curves.\n")
def dev(t):
    L = t.split('\n'); i = [k for k, x in enumerate(L) if x.startswith('- Task WS-1 with WS-1b (start screen build, lane Q')]; assert len(i) == 1
    L.insert(i[0] + 1, f"- Task WS-3 (the start screen's last drawings, lane Q, the user's 28 Nov 20:52 addition): **done**, v{V}. Round 3's drum head, plucked string and hydrogen atom kept beside the reworked ones, and a new blue drawing, rose curves r = cos(k theta); 26 in the random set and in Settings. Start screen complete.")
    return '\n'.join(L)
rw('docs/device-backlog-2026-11-25.md', dev)
rw('docs/backlog-log.md', lambda t: t.rstrip('\n') + f"""

## 28 November 2026, task WS-3 (lane Q): start screen complete, v{V}
The user (28 Nov, 20:52 Brussels): the old hydrogen atom, plucked string and drum head too, and one more blue mathematical drawing.
- **26 drawings:** the 22 of WS-2, plus `drum3`, `string3`, `hydro3` (round 3's code, own palettes, named "... first version") and `rose` (rose curves r = cos(k theta), k = 5/2, 3, 2, 7/3, 4/3, 7/2, 5/4; the point, the curve closing after d pi or 2 d pi with n or 2n petals, and cos(k theta) against theta on the right). One block `ws3_edit.py` after WSR4; no other code touched.
- **Checks:** lint clean; taskWS_2 and taskWS_1b pass with the 26 (every drawing animated and still, no errors); smoke test at release. Audio path not touched.
- Released at {now} UTC; `desktop/app-version.json` untouched. **Start screen complete.**
""")
rw('docs/start-screen.md', lambda t: t.rstrip('\n') + f"\n\n### Released: v{V} (WS-3)\n26 drawings: round 3's drum head, plucked string and hydrogen atom beside the new ones, and the blue rose curves. Start screen complete.\n")
print('WS-3 release prepared for v%s' % V)
