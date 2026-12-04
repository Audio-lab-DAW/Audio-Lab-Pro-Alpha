#!/usr/bin/env python3
"""Task FT-X10 (group stems with returns). Anchored, re-runnable. python3 tools/feature-lab/ft/ftX10.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-X10)' in s: sys.exit('already applied')
def rep(a, b):
    global s
    assert s.count(a) == 1, a[:70]
    s = s.replace(a, b)
A = "/* v0.346 (task FT-F18b): Kick and bass lab, part 2"
assert s.count(A) == 1
rep('    <p class="hint" id="mdHgEx" hidden></p>', '    <label class="chk"><input type="checkbox" id="exStG"> Stems by group: a group, its tracks and their share of the returns in one file</label>\n    <p class="hint" id="mdHgEx" hidden></p>')
rep("const jobs=stems?S.tracks.filter(t=>t.clips.some(c=>!c.mute)&&!t.mute).map(t=>({t,label:t.name})):[{t:null,label:name}];",
    "const gS=!!stems&&typeof ftx10On==='function'&&ftx10On();const jobs=stems?(gS?ftx10Jobs():S.tracks.filter(t=>t.clips.some(c=>!c.mute)&&!t.mute).map(t=>({t,label:t.name}))):[{t:null,label:name}];")
rep("const buf=await renderMixChunked(sr,R0.b0,R0.b1,R0.tail,typeof sqExLimit==='function'?false:$('#exLim').checked,J.t&&J.t.id,(q,inf)=>{EXR.lastQ=q;EXR.lastT=performance.now();EXR.n=inf?inf.n:EXR.n;EXR.done=inf?inf.done:EXR.done;EXR.conc=inf?inf.conc:EXR.conc;exTick()},fastM);",
    "const buf=await(gS?ftx10With:(j,f)=>f())(J,()=>renderMixChunked(sr,R0.b0,R0.b1,R0.tail,typeof sqExLimit==='function'?false:$('#exLim').checked,J.t&&J.t.id,(q,inf)=>{EXR.lastQ=q;EXR.lastT=performance.now();EXR.n=inf?inf.n:EXR.n;EXR.done=inf?inf.done:EXR.done;EXR.conc=inf?inf.conc:EXR.conc;exTick()},fastM));")
rep("${stems?'Stems: '+files.length+' files':", "${stems?'Stems: '+files.length+' files'+(gS?' (by group: each stem is a group with its tracks and its share of the returns; with linear returns they add up to the mix, a compressor on a return or the master can make the sum differ a little)':''):")
rep("'#exStems':'Stems|", " '#exStG':'Stems by group|With Export stems, makes one file for each group (its tracks and their share of the reverb and delay returns) instead of one file per track.',\n '#exStems':'Stems|")
rep('{"id":"exLim","l":"Safety limiter on the export"', '{"id":"exStG","l":"Stems by group","pg":"export","b":"Format","sc":"app","k":"UI.ftX10","c":"#exStG","t":"check","d":false,"h":"Export stems makes one file for each group, with its tracks and their share of the returns, instead of one per track.","w":"stems group returns export"},\n{"id":"exLim","l":"Safety limiter on the export"')
rep('"exNorm":"export.exNorm",', '"exNorm":"export.exNorm","exStG":"export.exStG",')
s = s.replace(A, open(os.path.join(H, 'ftX10_block.js'), encoding='utf-8').read() + A)
if VER:
    s, n = re.subn(r"const VERSION='[0-9.]+'", "const VERSION='%s'" % VER, s, count=1); assert n == 1
open(F, 'w', encoding='utf-8').write(s); print('X10 applied')
