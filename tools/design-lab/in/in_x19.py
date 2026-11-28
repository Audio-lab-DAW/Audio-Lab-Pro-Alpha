"""Task IN-X19 (lane E): the low-band correlation in the master's Stereo box. Edit script, unique asserted anchors.
  python3 tools/design-lab/in/in_x19.py [index.html]"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
if '/* ===== lane E (task IN-X19)' in s: print('IN-X19 already applied'); sys.exit(0)
assert '/* ===== lane E (task IN-A)' in s
def rep(s, old, new):
    assert s.count(old) == 1, (old[:90], s.count(old)); return s.replace(old, new)
s = rep(s, "MXCO=c===null?null:MXCO===null?c:MXCO*.8+c*.2;", "MXCO=c===null?null:MXCO===null?c:MXCO*.8+c*.2;try{if(ctx&&typeof anL!=='undefined'&&anL&&anR)INX.show(me,MXCB[0],MXCB[1],Math.min(anL.fftSize,1024))}catch(e){}/* IN-X19 */")
s = rep(s, ".mxme .mxco .mxbar u{position:absolute;", ".mxme .mxco .inlo{margin-left:auto;padding-left:6px;font:600 9px var(--mono,ui-monospace,monospace);color:#3ecf8e;white-space:nowrap}.mxme .mxco .inlo.a{color:#f5b84c}.mxme .mxco .inlo.r{color:#ff6b6b}/* IN-X19 */\n.mxme .mxco .mxbar u{position:absolute;")
s = rep(s, "function askChoice(title,text,btns,icon){", open(os.path.join(HERE, 'in_x19_block.js'), encoding='utf-8').read() + "function askChoice(title,text,btns,icon){")
open(P, 'w', encoding='utf-8').write(s); print('IN-X19 applied')
