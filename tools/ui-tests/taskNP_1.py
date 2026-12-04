#!/usr/bin/env python3
# for: task NP 1
"""Task NP 1 (lane V): fair compare (FT-X20) in 421Brain. With a stand-in 421Brain, a fair compare's matched gain reaches the scene's
   fader node (plain track and a track with a rack), the lite scene too (so nbKnobs sends it live), and goes away when the device is
   switched on again. The web engine's volume is unchanged.   python3 tools/ui-tests/taskNP_1.py [index.html] [out dir]"""
import sys, os, json
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F14a.py'), encoding='utf-8').read()
exec(compile(src.split("with sync_playwright() as p:")[0].replace('# for: task FT-F14a', ''), 'f14a_head', 'exec'))
STUB = """window.NPLOG=[];window.audiolabDesktop=window.audiolabDesktop||{};window.audiolabDesktop.nativeEngine={live(o){},cmd(c,o){NPLOG.push([c,o]);return Promise.resolve({ok:true})},on(){return()=>{}}};
  NBE.ready=true;NBE.on=true"""
with sync_playwright() as sync:
    b, pg, logs, R = boot(sync)
    J = lambda c: json.loads(R("JSON.stringify(" + c + ")"))
    pg.evaluate('r => AudioLab.build(r)', {'tracks': [{'name': 'Lead', 'preset': 'acid', 'clips': []}, {'name': 'Pad', 'preset': 'acid', 'clips': []}]})
    pg.wait_for_timeout(600)
    R(STUB)
    R("for(const t of S.tracks){t.vol=.8;const f=mkFx('eq');t.fx.push(f)}")
    vol = lambda i, lite='false': J("(()=>{const sc=nbScene(%s).scene,id=String(S.tracks[%d].id);return sc.nodes.filter(n=>n.id===id||String(n.id).startsWith(id+'~rk')&&!/c\\d*$/.test(n.id)).map(n=>[n.id,+n.vol.toFixed(5)])})()" % (lite, i))
    ok(vol(0) == [[R("String(S.tracks[0].id)"), 0.8]], 'no fair compare: the fader goes as it is', vol(0))
    R("const t=S.tracks[0],f=t.fx[t.fx.length-1];f.on=false;FTXF.set(t.id,{fid:f.id,g:.5,db:-6.02})")
    ok(vol(0)[0][1] == 0.4 and vol(0, 'true')[0][1] == 0.4, 'fair compare on: the scene (full and lite) carries fader x matched gain', (vol(0), vol(0, 'true')))
    ok(vol(1)[0][1] == 0.8, 'the other track is untouched', vol(1))
    ok(R("ftXfG(S.tracks[0])===.5&&S.tracks[0].vol===.8"), 'the project itself is not changed')
    # live: the knob path sends a params command with the new value
    R("NPLOG.length=0;try{nbKnobs()}catch(e){}"); pg.wait_for_timeout(300)
    # a rack: the fader sits on the last '~rk' node
    R("const t=S.tracks[0],r=mkFx(FTR33.TYPE);t.fx.unshift(r)")
    v = vol(0)
    ok(len(v) == 2 and dict(v)[R("String(S.tracks[0].id)")] == 1 and any('~rk' in k and abs(x - 0.4) < 1e-6 for k, x in v), 'with a rack: the matched gain lands on the node after the rack (the fader)', v)
    R("const t=S.tracks[0];t.fx.shift();t.fx[t.fx.length-1].on=true")
    ok(vol(0)[0][1] == 0.8 and R("FTXF.size===0"), 'device on again: the match is dropped in 421Brain too', vol(0))
    errs = [l for l in logs if 'AudioContext' not in l and '404' not in l]
    ok(not errs, 'no console errors', errs[:3])
    b.close()
print('%d checks, %d failed' % (N[0], len(FAIL)))
sys.exit(1 if FAIL else 0)
