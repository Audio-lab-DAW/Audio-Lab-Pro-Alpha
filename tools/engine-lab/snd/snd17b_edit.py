"""Task SND-17b (lane L, N3): FM6, a six-operator FM instrument (worklet al-fm6, 8 algorithms, 17 presets, Hi-Fi 2x).
Re-runnable on a fresh index.html:  python3 tools/engine-lab/snd/snd17b_edit.py [index.html] [version]"""
import sys, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
P = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', '..', 'index.html')
ver = sys.argv[2] if len(sys.argv) > 2 else None
s = open(P, encoding='utf-8').read()
SRC = open(os.path.join(HERE, 'snd17b_src.js'), encoding='utf-8').read()
def sub(a, b, cnt=1):
    global s
    if b in s and a not in s: return
    assert s.count(a) == cnt, (s.count(a), a[:90]); s = s.replace(a, b)
if '==SND17b-js==' in s:
    a = s.index('/* ==SND17b-js=='); b = s.index('/* ==/SND17b-js== */') + len('/* ==/SND17b-js== */\n'); s = s[:a] + SRC + s[b:]
else:
    A = "{const _w=sndWL;sndWL=function(){return _w()+sndSatWL()}}\n"
    assert s.count(A) == 1; s = s.replace(A, A + SRC)
sub("||vfmOK(I)||orbOK(I)||(typeof sbsOK", "||vfmOK(I)||fm6OK(I)||orbOK(I)||(typeof sbsOK")
sub("['al-vfm',()=>VFMS,I=>vfmOK(I)],['al-orb',()=>ORBS,I=>orbOK(I)]", "['al-vfm',()=>VFMS,I=>vfmOK(I)],['al-fm6',()=>FM6S,I=>fm6OK(I)],['al-orb',()=>ORBS,I=>orbOK(I)]")
sub("const BGFOK=new Set(['vgrain','vfm',", "const BGFOK=new Set(['vgrain','vfm','fm6',")
sub("const LTS_OK=new Set(['plant','acid','wtab','sampler','drums','kick','venom','sbass','psyb','vfm',", "const LTS_OK=new Set(['plant','acid','wtab','sampler','drums','kick','venom','sbass','psyb','vfm','fm6',")
sub("const LTRA_OK=new Set(['plant','acid','wtab','sbass','kick','vfm',", "const LTRA_OK=new Set(['plant','acid','wtab','sbass','kick','vfm','fm6',")
sub("'al-vfm','al-orb','al-sbs','al-psb','al-crki']);", "'al-vfm','al-fm6','al-orb','al-sbs','al-psb','al-crki']);")
sub("[I=>vfmOK(I),'al-vfm',()=>VFMS,(...a)=>vfmPlay(...a)],", "[I=>vfmOK(I),'al-vfm',()=>VFMS,(...a)=>vfmPlay(...a)],[I=>fm6OK(I),'al-fm6',()=>FM6S,(...a)=>fm6Play(...a)],")
sub("typeof VFMS!=='undefined'?VFMS:null].filter(W=>W&&W.get)", "typeof VFMS!=='undefined'?VFMS:null,typeof FM6S!=='undefined'?FM6S:null].filter(W=>W&&W.get)")
sub("vfm:{open:true},bball:{open:true}", "vfm:{open:true},fm6:{open:true},bball:{open:true}")
sub("PS_VENOM(h);PS_GROWL(h);PS_PARTICLE(h);", "PS_VENOM(h);PS_GROWL(h);PS_PARTICLE(h);PS_FM6(h);")
sub("vfmInit();/* Vector FM instrument (defined before askChoice) */", "vfmInit();/* Vector FM instrument (defined before askChoice) */\nfm6Init();/* FM6 instrument (SND-17b) */")
if ver:
    assert len(re.findall(r"const VERSION='[0-9.]+'", s)) == 1
    s = re.sub(r"const VERSION='[0-9.]+'", "const VERSION='%s'" % ver, s)
open(P, 'w', encoding='utf-8').write(s)
print('SND-17b edit done', P)
