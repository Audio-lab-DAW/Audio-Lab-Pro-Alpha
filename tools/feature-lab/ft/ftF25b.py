#!/usr/bin/env python3
"""Task FT-F25b (Reference A/B part 2). Anchored edit; re-run on a fresh index.html after a rebase.
   python3 tools/feature-lab/ft/ftF25b.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F25b)' in s: sys.exit('already applied')
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)
blk = open(os.path.join(H, 'ftF25b_block.js'), encoding='utf-8').read().rstrip('\n')
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.500 (task FT-F25b)', '/* v%s (task FT-F25b)' % VER, 1)
rep("const VERSION='%s'" % cur, "const VERSION='%s'" % VER)
# the wiring: both paths meet in one sum that feeds the monitor stage
rep("MON.out.connect(m);m.connect(ctx.destination);r.connect(ctx.destination);FTR.ctx=ctx;",
    "const sm=ctx.createGain();MON.out.connect(m);m.connect(sm);r.connect(sm);FTR.stage=ftr2Stage(ctx,sm,ctx.destination);FTR.stage.set(FTR.mode||'stereo',0);FTR.ctx=ctx;")
rep("function ftrSync(force){if(FTR.act<0", "function ftrSync(force){ftr2Kick();if(FTR.act<0")
rep("FTR.el=el;\n  el.addEventListener('click'", "FTR.el=el;ftr2Build(el);\n  el.addEventListener('click'")
rep("q('msg').textContent=FTR.msg}", "q('msg').textContent=FTR.msg;ftr2Paint()}")
rep("function ftrOpen(){ftrBuild().hidden=false;ftrPaint();return true}", "function ftrOpen(){ftrBuild().hidden=false;ftrPaint();ftr2Kick();return true}")
a = "/* v0.346 (task FT-F18b)"
rep(a, blk + "\n" + a)
a = " {id:'ref.panel',"
i = s.index(a); assert s.count(a) == 1; j = s.index("\n", i) + 1
s = s[:j] + " {id:'ref.mode',g:'transport',l:'Next listening mode (stereo, mono, side, sub, small speaker)',d:'',ic:'M3 10h3l2-5 3 10 2-5h4',run:()=>{const k=FT2_MODES.findIndex(x=>x[0]===(FTR.mode||'stereo'));const n=FT2_MODES[(k+1)%FT2_MODES.length];ftrMode(n[0]);toast('Listening as: '+n[1])}},\n" + s[j:]
open(F, 'w', encoding='utf-8').write(s); print('FT-F25b applied', VER)
