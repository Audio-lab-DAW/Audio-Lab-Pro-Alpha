"""task XT-EX2: theme files. Re-runnable: python3 tools/edits/taskXT_EX2.py [index.html]"""
import sys, re, os
P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
BLK = open(os.path.join(os.path.dirname(__file__), 'taskXT_EX2_block.js'), encoding='utf-8').read()
if 'task XT-EX2)' in s:
    print('already applied'); sys.exit(0)
def rep(old, new):
    global s
    assert s.count(old) == 1, ('anchor', old[:60], s.count(old)); s = s.replace(old, new)
A = "SCM.set('mix.snaps',SCA[SCA.length-1])}catch(e){}\n"
rep(A, A + BLK)
CSS = """#xtThRow{margin:8px 0;display:flex;flex-direction:column;gap:6px}#xtThRow .xtthbt,#xtThCard .xtthbt{display:flex;gap:6px;flex-wrap:wrap}
#xtThRow button,#xtThCard button{font:var(--fw6) var(--fs2) var(--ffu);padding:5px 10px;border-radius:8px;border:1px solid var(--tm-hair,rgba(255,255,255,.14));background:var(--tm-chip,rgba(255,255,255,.06));color:var(--ink);cursor:pointer}
#xtThRow button:hover,#xtThCard button:hover{background:var(--tm-chipHi,rgba(255,255,255,.12))}#xtThRow .xtthmy{display:flex;flex-wrap:wrap;gap:6px;align-items:center}#xtThRow .xtthmy small{color:var(--mut)}
#xtThRow .xtthch{display:inline-flex;gap:0}#xtThRow .xtthch button:first-child{border-radius:8px 0 0 8px}#xtThRow .xtthch button:last-child{border-radius:0 8px 8px 0;padding:5px 7px;border-left:0}#xtThRow .xtthch.on button:first-child{outline:2px solid var(--blf,#4c8dff)}
#xtThCard{position:fixed;inset:0;z-index:99999;display:grid;place-items:center;background:rgba(0,0,0,.45)}#xtThCard .xtthb{width:min(460px,92vw);max-height:80vh;overflow:auto;padding:16px 18px;border-radius:14px;background:var(--pn,#17191C);border:1px solid var(--tm-hair,rgba(255,255,255,.14));color:var(--ink);box-shadow:0 12px 40px rgba(0,0,0,.5)}
#xtThCard h4{margin:0 0 2px;font:var(--fw6) var(--fs3,15px) var(--ffu)}#xtThCard .xtths,#xtThCard .xtthn{margin:4px 0;color:var(--mut);font-size:var(--fs2)}#xtThCard .xtthsw{display:flex;gap:4px;margin:8px 0}#xtThCard .xtthsw i{width:26px;height:18px;border-radius:5px;border:1px solid rgba(127,127,127,.4)}
#xtThCard ul{margin:4px 0 8px;padding-left:18px;font-size:var(--fs2)}#xtThCard .xtther{color:#ff8a7a}#xtThCard .xtthbt{margin-top:10px}
"""
rep("html.xtpicking,html.xtpicking *{cursor:crosshair!important}", CSS + "html.xtpicking,html.xtpicking *{cursor:crosshair!important}")
m = re.search(r"const VERSION='(\d+)\.(\d+)'", s); v = int(m.group(2)) + 1
rep(m.group(0), "const VERSION='%s.%d'" % (m.group(1), v))
open(P, 'w', encoding='utf-8').write(s)
ver = "%s.%d" % (m.group(1), v)
d = open('docs/ids.md', encoding='utf-8').read()
if 'settings.theme.saveFile' not in d:
    d = d.replace("- `settings.theme.icon`: Icon follows theme (0.342)", "- `settings.theme.icon`: Icon follows theme (0.342)\n- `settings.theme.saveFile`: Save look as a theme file (%s)\n- `settings.theme.openFile`: Open theme file (%s)" % (ver, ver))
    open('docs/ids.md', 'w', encoding='utf-8').write(d)
c = open('docs/commands.md', encoding='utf-8').read()
if 'theme.saveFile' not in c:
    c = c.replace("| `view.commandsTab` | Workshop: commands, macros and my toolbar |  |  | 0.660 |", "| `view.commandsTab` | Workshop: commands, macros and my toolbar |  |  | 0.660 |\n| `theme.saveFile` | Save my look as a theme file |  |  | %s |\n| `theme.openFile` | Open a theme file |  |  | %s |" % (ver, ver))
    c += "\n## Theme files (task XT-EX2, v%s)\n\n`.audiolabtheme` is plain JSON read as data (`xtThCheck`): numbers clamped, colours moved until they read on the panels, unknown keys listed and ignored, nothing run. Applies background, tint, clip look, glass and track colours; mode, accent, second colour and layout are checked and kept in the file only. My themes: `UI.xtThemes` (12 at most). Hook `XT_HOOKS.themes`.\n" % ver
    open('docs/commands.md', 'w', encoding='utf-8').write(c)
print('ok', ver)
