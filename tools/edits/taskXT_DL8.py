"""task XT-DL8: own toolbar, macros, `when` for keys. Re-runnable: python3 tools/edits/taskXT_DL8.py [index.html]"""
import sys, re, os
P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
BLK = open(os.path.join(os.path.dirname(__file__), 'taskXT_DL8_block.js'), encoding='utf-8').read()
if 'task XT-DL8)' in s:
    print('already applied'); sys.exit(0)
def rep(old, new):
    global s
    assert s.count(old) == 1, ('anchor', old[:60], s.count(old)); s = s.replace(old, new)
A = "XT_HOOKS.rules.move=xtCtlMove;XT_HOOKS.rules.layout=xtLayNow;XT_HOOKS.rules.parse=xtCtlParse;XT_HOOKS.rules.openPicker=xtCtlOpen;\n"
rep(A, A + BLK)
CSS = """#xtWs .xtmc{display:none}#xtWs .xtwb.xtmcon>.xtfirst,#xtWs .xtwb.xtmcon>.xtbar,#xtWs .xtwb.xtmcon>.xtmain,#xtWs .xtwb.xtmcon>.xtchg,#xtWs .xtwb.xtmcon>.xtctl{display:none!important}
#xtWs .xtwb.xtmcon>.xtmc{display:flex;flex:1;min-height:0;flex-direction:column}
#xtWs .xtmcw{flex:0 0 470px}#xtWs .xtmmac{display:flex;flex-direction:column;gap:8px}#xtWs .xtmq{font:var(--fs2) var(--ffu);padding:5px 8px;border-radius:8px;border:1px solid rgba(255,255,255,.14);background:rgba(0,0,0,.25);color:var(--ink)}
#xtWs .xtmcl{display:flex;flex-direction:column;gap:3px}#xtWs .xtmr{display:flex;align-items:center;gap:6px;padding:4px 6px;border-radius:8px;background:rgba(255,255,255,.04)}
#xtWs .xtmn{flex:1;min-width:0;display:flex;flex-direction:column}#xtWs .xtmn b{font:var(--fw6) var(--fs2) var(--ffu);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}#xtWs .xtmn code{font:var(--fs1) var(--ffm,monospace);color:var(--mut)}
#xtWs .xtmk{font:var(--fs1) var(--ffm,monospace);color:var(--mut);min-width:54px;text-align:right}#xtWs .xtmk.own{color:var(--ink)}
#xtWs .xtmr select{font:var(--fs1) var(--ffu);background:rgba(0,0,0,.25);color:var(--ink);border:1px solid rgba(255,255,255,.12);border-radius:6px;padding:2px}
#xtWs .xtmr button,#xtWs .xtmm button,#xtWs .xtmm select{font:var(--fw6) var(--fs1) var(--ffu);padding:3px 8px;border-radius:7px;border:1px solid rgba(255,255,255,.14);background:rgba(255,255,255,.06);color:var(--ink)}
#xtWs .xtmr button.on{outline:2px solid var(--acc,#ffb340)}#xtWs .xtks.bad,#xtWs .xtmst li.bad{color:#ff8a7a}
#xtWs .xtmst{margin:0;padding:0;list-style:none;display:flex;flex-direction:column;gap:3px}#xtWs .xtmst li{display:flex;align-items:center;gap:4px;font-size:var(--fs2)}#xtWs .xtmst li span{flex:1}
#xtWs .xtcbar button[data-xm]{font:var(--fw6) var(--fs2) var(--ffu);padding:5px 10px;border-radius:8px;border:1px solid rgba(255,255,255,.14);background:rgba(255,255,255,.06);color:var(--ink)}
#xtWs .xtkb button[data-xm]{font:var(--fw6) var(--fs2) var(--ffu);padding:5px 10px;border-radius:8px;border:1px solid rgba(255,255,255,.14);background:rgba(255,255,255,.06);color:var(--ink)}
.xtub{display:flex;gap:4px;align-items:center;margin-left:6px}.xtub button{font:var(--fw6) var(--fs1) var(--ffu);padding:4px 9px;border-radius:7px;border:1px solid var(--tm-hair,rgba(255,255,255,.14));background:var(--tm-chip,rgba(255,255,255,.06));color:var(--tm-ink,var(--ink));white-space:nowrap}
.xtub button:hover{background:var(--tm-chipHi,rgba(255,255,255,.12))}
"""
rep("html.xtpicking,html.xtpicking *{cursor:crosshair!important}", CSS + "html.xtpicking,html.xtpicking *{cursor:crosshair!important}")
rep("['transport.tutorial','#bTut','Tutorial mode button'],", "['transport.tutorial','#bTut','Tutorial mode button'],['transport.userBar','#xtBar','My toolbar (only when it has buttons)'],")
m = re.search(r"const VERSION='(\d+)\.(\d+)'", s); v = int(m.group(2)) + 1
rep(m.group(0), "const VERSION='%s.%d'" % (m.group(1), v))
open(P, 'w', encoding='utf-8').write(s)
ver = "%s.%d" % (m.group(1), v)
d = open('docs/ids.md', encoding='utf-8').read()
if 'transport.userBar' not in d:
    d = d.replace("| `transport.tutorial` | Tutorial mode button | `#bTut` | 0.266 |", "| `transport.tutorial` | Tutorial mode button | `#bTut` | 0.266 |\n| `transport.userBar` | My toolbar (only when it has buttons) | `#xtBar` | %s |" % ver)
    d = d.replace("- Ids appear only in some states: `transport.tutorial` (only while the guided tour button is shown).", "- Ids appear only in some states: `transport.tutorial` (only while the guided tour button is shown), `transport.userBar` (only when My toolbar has buttons).")
    open('docs/ids.md', 'w', encoding='utf-8').write(d)
c = open('docs/commands.md', encoding='utf-8').read()
if 'view.commandsTab' not in c:
    c = c.replace("| `view.controlsPicker` | Workshop: pick a control to hide, rename or move |  |  | 0.643 |", "| `view.controlsPicker` | Workshop: pick a control to hide, rename or move |  |  | 0.643 |\n| `view.commandsTab` | Workshop: commands, macros and my toolbar |  |  | %s |" % ver)
    c += "\n## Macros (task XT-DL8, v%s)\n\nA macro is a command with the id `macro.<name>`, made in the Workshop (Commands tab) and kept in `UI.xtCmd` (the format of `commands.json`: `keys`, `when`, `toolbar`, `macros`). It is listed in the registry beside the others and runs as one undo step. `when` is one of `global`, `arrange`, `pianoroll`, `mixer`. Macro ids are made from the name by the user, so they are not listed here.\n" % ver
    open('docs/commands.md', 'w', encoding='utf-8').write(c)
print('ok', ver)
