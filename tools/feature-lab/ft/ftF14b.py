#!/usr/bin/env python3
"""Task FT-F14b: MPE input and MIDI export of note slides. Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/ft/ftF14b.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F14b)' in s: sys.exit('already applied')
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)
blk = open(os.path.join(H, 'ftF14b_block.js'), encoding='utf-8').read().rstrip('\n')
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = blk.replace('/* v0.585 (task FT-F14b)', '/* v%s (task FT-F14b)' % VER, 1)
rep("const VERSION='%s'" % cur, "const VERSION='%s'" % VER)
a = "FT_HOOKS.noteExpr={open:ftxOpen,close:ftxClose,set:ftxSet,slide:ftxSlide,pressure:ftxPress,at:ftxAt,has:ftxHas,apply:ftxApply};\n"
rep(a, a + blk + "\n")
# recording keeps the gesture
rep("notes:ns.map(n=>({id:rid(),p:n.p,s:Math.max(0,n.s-a-((UI.recOff||0)/1000+ltRecSec(t))*S.bpm/60),l:n.l,v:n.v}))});t.clips.push(c)",
    "notes:ns.map(n=>({id:rid(),p:n.p,s:Math.max(0,n.s-a-((UI.recOff||0)/1000+ltRecSec(t))*S.bpm/60),l:n.l,v:n.v,...(n.nex?{nex:n.nex}:{})}))});t.clips.push(c)")
# export
rep("notes:c.notes.filter(inW).map(n=>({p:n.p,v:n.v,s:n.s+s0,l:Math.min(n.l,c.off+c.len-n.s)}))",
    "notes:c.notes.filter(inW).map(n=>({p:n.p,v:n.v,s:n.s+s0,l:Math.min(n.l,c.off+c.len-n.s),...(n.nex?{nex:n.nex}:{})}))")
rep("const ch=T.drum?9:ti%16===9?10:ti%16,ev=[];for(const n of T.notes){const a=Math.round(n.s*PPQ),z=Math.max(a+1,Math.round((n.s+n.l)*PPQ));ev.push([a,1,[0x90|ch,n.p&127,clamp(Math.round(n.v*127),1,127)]],[z,0,[0x80|ch,n.p&127,0]])}",
    "const ch=T.drum?9:ti%16===9?10:ti%16,ev=[],mp=!T.drum&&T.notes.some(n=>n.nex&&ftxHas(n)),mc=[0];if(mp)ftmpHead(ev);for(const n of T.notes){const a=Math.round(n.s*PPQ),z=Math.max(a+1,Math.round((n.s+n.l)*PPQ));if(mp)ftmpNote(ev,n,a,z,mc,PPQ);else ev.push([a,1,[0x90|ch,n.p&127,clamp(Math.round(n.v*127),1,127)]],[z,0,[0x80|ch,n.p&127,0]])}")
a = " {id:'note.expr',"
i = s.index(a); j = s.index("\n", i) + 1
s = s[:j] + " {id:'midi.mpe',g:'edit',l:'MPE input on or off',d:'',ic:'M3 14c4 0 6-9 12-9',run:()=>ftmpSet(!ftmpOn())},\n" + s[j:]
open(F, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
