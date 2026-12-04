#!/usr/bin/env python3
"""Task FT-F23 (Slice audio to pads or the Sampler). Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/ft/ftF23.py [index.html] [version]"""
import sys, os
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F23)' in s: sys.exit('already applied')
def rep(a, b):
    global s
    assert s.count(a) == 1, ('anchor', a[:70], s.count(a))
    s = s.replace(a, b)
rep("const DTYPE={kick:['Kick','#ff6b6b'],", "const DTYPE={smp:['Slice','#8aa0ff'],kick:['Kick','#ff6b6b'],")
rep("function padPlay(c,I,dest,i,w,v){const pd=I.pads[i];if(!pd||pd.type==='off'||pd.mute)return;\n",
    "function padPlay(c,I,dest,i,w,v){const pd=I.pads[i];if(!pd||pd.type==='off'||pd.mute)return;\n  if(pd.type==='smp'){if(c===ctx){let h=PADHIT.get(I);if(!h){h=new Float64Array(16).fill(-9);PADHIT.set(I,h)}h[i]=w}ftSlPad(c,I,dest,i,w,v);return}/* task FT-F23: a slice pad */\n")
rep("function sampPlay(c,I,dest,p,w,dur,v){let B=sampleBuf(I.buf);if(!B)return;",
    "function sampPlay(c,I,dest,p,w,dur,v){if(I.slices&&I.slices.length&&I.mode!=='grain'&&ftSlSamp(c,I,dest,p,w,dur,v))return;/* task FT-F23: slice mode */let B=sampleBuf(I.buf);if(!B)return;")
rep("    {label:'Convert to MIDI…',sub:'melody, chords or drums',dis:!BUFS.has(c.buf),act:()=>openA2M(t,c)},\n",
    "    {label:'Convert to MIDI…',sub:'melody, chords or drums',dis:!BUFS.has(c.buf),act:()=>openA2M(t,c)},\n    {label:'Slice…',sub:'to drum pads or the Sampler',dis:!BUFS.has(c.buf),act:()=>ftSlOpen(t,c)},\n")
a = "/* v0.346 (task FT-F18b)"
assert s.count(a) == 1
i = s.index(a)
blk = open(os.path.join(H, 'ftF23_block.js'), encoding='utf-8').read().rstrip('\n')
if VER: blk = blk.replace('/* v0.606 (task FT-F23)', '/* v%s (task FT-F23)' % VER, 1)
s = s[:i] + blk + "\n" + s[i:]
a = " {id:'smp.panel',g:'transport',"
assert s.count(a) == 1
i = s.index(a); j = s.index("\n", i) + 1
s = s[:j] + " {id:'smp.slice',g:'edit',l:'Slice the selected audio clip…',d:'',ic:'M3 4v12M8 4v12M13 4v12M17 4v12',run:()=>ftSlOpen()},\n" + s[j:]
open(F, 'w', encoding='utf-8').write(s); print('FT-F23 applied')
