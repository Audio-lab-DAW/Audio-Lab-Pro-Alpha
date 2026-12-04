#!/usr/bin/env python3
"""Task FT-F33b (lane I2): rack macros and rack presets. Anchored, re-runnable on a fresh index.html.
   python3 tools/feature-lab/ft2/ftF33b.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-F33b, lane I2)' in s: sys.exit('already applied')
assert 'task FT-F33a, lane I2)' in s, 'F33a first'
for nm in ['FTR33B', 'ftF33Mm', 'ftF33MacV', 'ftF33MacName', 'ftF33Spec', 'ftF33Lab', 'ftF33MapVal', 'ftF33Eff', 'ftF33EffDev', 'ftF33Where', 'ftF33Knob', 'ftF33MapAdd', 'ftF33MapDel',
           'ftF33MapMenu', 'ftF33MacHtml', 'ftF33BarB', 'ftF33PreList', 'ftF33PreSub', 'ftF33PreSave', 'ftF33PreDel', 'ftF33Fresh', 'ftF33PreLoad', 'ftF33PreAdd', 'ftF33PreMenu',
           'ftF33PreCmd', 'ftF33DoB', 'ftF33MacDom', 'ftF33NbMacLanes', 'ftF33MapSig']:
    assert not re.search(r'(function|const|let|var) ' + nm + r'\b', s), nm + ' already defined'
def rep(a, b):
    global s
    assert s.count(a) == 1, ('anchor', a[:80], s.count(a))
    s = s.replace(a, b, 1)
# the Rack device: four macro knobs before Output, the mapping list
rep("p:{out:[-24,12,0,'dB']},dial:['out'],lab:{out:'Output'},init:{ch:[]}",
    "p:{m1:[0,100,0,'%'],m2:[0,100,0,'%'],m3:[0,100,0,'%'],m4:[0,100,0,'%'],out:[-24,12,0,'dB']},dial:['m1','m2','m3','m4','out'],lab:{m1:'Macro 1',m2:'Macro 2',m3:'Macro 3',m4:'Macro 4',out:'Output'},init:{ch:[],mm:[]}")
# the audio: chain devices play their mapped values
rep("C.n.get(f.id).set(f.p);l+=", "C.n.get(f.id).set(ftF33Eff(p,f));l+=")
# 421Brain: the chain nodes get the mapped values
rep("fx:nbFx((q.fx||[]).filter(f=>f&&ftF33Ok(f.type)))", "fx:nbFx((q.fx||[]).filter(f=>f&&ftF33Ok(f.type)).map(f=>ftF33EffDev(p,f)))")
# the panel: knobs, Map, Macros and Presets, the macro view
rep("ctl('kn','ftrk:'+d.id+':'+k2,(D.lab&&D.lab[k2])||FTR33.PLB[k2]||(k2[0].toUpperCase()+k2.slice(1)),specD(sp),()=>d.p[k2]??sp[2],v=>{d.p[k2]=v;changed(false)})",
    "ftF33Knob(f,d,k2,sp,D)")
rep('<button data-f33="mo" title="Move out of the rack, onto the track right after it">',
    '<button data-f33="map" title="Map a knob of this device to one of the rack\'s macros">Map</button><button data-f33="mo" title="Move out of the rack, onto the track right after it">')
rep("title=\"Move one of this track's devices into the selected chain\">Move in</button>", "title=\"Move one of this track's devices into the selected chain\">Move in</button>${ftF33BarB(f)}")
rep('+`<div class="ftrk-r">`+(C?', '+`<div class="ftrk-r">`+(FTR33B.mv.has(f.id)?ftF33MacHtml(t,f):C?')
i = s.index('function ftF33Do(t,f,b,e){'); j = s.index("\n  if(a==='sel'&&c)", i)
assert j - i < 400
s = s[:j] + "\n  if(ftF33DoB(t,f,b,e,a,d))return;" + s[j:]
# the rack's CSS only for the rack panel (a reference-track button elsewhere is also called .ftrk)
rep("st.textContent=`.ftrk.ftrk{flex-direction:row!important", "st.textContent=`div.ftrk.ftrk{flex-direction:row!important")
rep("\n.ftrk{display:flex;gap:8px;padding:6px 8px;", "\ndiv.ftrk{display:flex;gap:8px;padding:6px 8px;")
blk = open(os.path.join(H, 'ftF33b_block.js'), encoding='utf-8').read().rstrip('\n')
m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
blk = re.sub(r'/\* v0\.\d{3} \(task FT-F33b', '/* v%s (task FT-F33b' % VER, blk, count=1)
s = s.replace("const VERSION='%s'" % cur, "const VERSION='%s'" % VER, 1)
# right after the F33a block (its hook FT_HOOKS.racks must exist), inside the app's main block
a = "\n}\n\n{const u=document.querySelector('#bUndo')"
assert s.count(a) == 1
i = s.index(a)
assert s.index('FT_HOOKS.racks={') < i
s = s[:i] + '\n' + blk + s[i:]
a = " {id:'fx.rack',"
i = s.index(a); j = s.index("\n", i) + 1
s = s[:j] + " {id:'fx.rackPreset',g:'edit',l:'Add a saved rack',d:'adds one of your saved racks (chains, devices and macros) to the selected track',ic:'M3 10h3M14 10h3M6 10c2 0 2-5 4-5s2 5 4 5M6 10c2 0 2 5 4 5s2-5 4-5M10 2v3',run:()=>ftF33PreCmd()},\n" + s[j:]
open(F, 'w', encoding='utf-8').write(s)
print('ok', cur, '->', VER)
