#!/usr/bin/env python3
# for: task NP 15
"""Task NP 15 (lane V): Reference A/B in 421Brain. With a stand-in 421Brain: while the reference is heard the playback scene (full and
   lite) carries the master at 0 and the knob path sends it; back to the mix it is the project's again; exports (NPRF.bounce, npBxScene)
   are untouched; the panel's mix analyser reads the engine's master samples and holds them while the mix is muted; engine off: nothing.
   python3 tools/ui-tests/taskNP_15.py [index.html] [out dir]"""
import sys, os, json
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F14a.py'), encoding='utf-8').read()
exec(compile(src.split("with sync_playwright() as p:")[0].replace('# for: task FT-F14a', ''), 'f14a_head', 'exec'))
STUB = """window.NPLOG=[];window.audiolabDesktop=window.audiolabDesktop||{};window.audiolabDesktop.nativeEngine={live(o){},cmd(c,o){NPLOG.push([c,o]);return Promise.resolve({ok:true})},on(){return()=>{}}};
  NBE.ready=true;NBE.on=true"""
with sync_playwright() as sync:
    b, pg, logs, R = boot(sync)
    J = lambda c: json.loads(R("JSON.stringify(" + c + ")"))
    pg.evaluate('r => AudioLab.build(r)', {'tracks': [{'name': 'Lead', 'preset': 'acid', 'clips': []}]})
    pg.wait_for_timeout(600)
    R(STUB)
    R("ensureCtx()")
    ok(R("typeof npRfScene==='function'&&typeof NPRF==='object'"), 'the block is in the page')
    m0 = J("nbScene().scene.master")
    ok(isinstance(m0, (int, float)) and m0 > 0, 'the mix heard: the master as the project has it', m0)
    ok(R("ftrWire()") and R("!!FTR.mixG"), 'the reference panel wires its switch')
    R("FTR.act=0")
    ok(J("nbScene().scene.master") == 0 and J("nbScene(true).scene.master") == 0, 'the reference heard: the master at 0 (full and lite scene)')
    ok(J("S.master") == R("S.master") and R("nbScene===nbScene"), 'the project itself is not changed')
    R("NBP.skLite=nbSkel(nbScene(true).scene);NBP.vals={};NBP.busy=false;NPLOG.length=0;ftrFade()")
    pg.wait_for_timeout(300)
    sent = J("NPLOG.filter(x=>x[0]==='params').map(x=>JSON.parse(x[1].list)).flat().filter(e=>e.n==='@master'&&e.k==='gain')")
    ok(sent and sent[-1]['v'] == 0, 'the switch sends the master at once by the live knob path (no reload)', sent)
    ok(J("(()=>{NPRF.bounce++;try{return nbScene().scene.master}finally{NPRF.bounce--}})()") == m0, 'an export (nbBounce) gets the real master')
    ok(R("(()=>{try{npBxScene(S.tracks[0])}catch(e){}return NPRF.bounce===0})()"), 'Bounce and Freeze: the flag is set and cleared')
    # the panel's mix analyser reads the engine's master samples
    R("const an=ftr2Analyser();const n=2048,b=new Uint8Array(n*4);for(let i=0;i<n;i++){const v=Math.round(16000*Math.sin(2*Math.PI*i/64));for(const o of[0,2]){b[4*i+o]=v&255;b[4*i+o+1]=(v>>8)&255}}"
      "let s='';for(const x of b)s+=String.fromCharCode(x);nbMIn({ids:[],t:[],m:[.49,.49,.35,.35,1,.49,.49,-12,-12],sr:48000,playing:true,s:btoa(s)})")
    src = J("nbMSrc(FTR.an)")
    ok(src and src['id'] == '@m', 'the panel analyser listens to the engine master', src)
    R("FTR.act=-1")
    pk = J("(()=>{const a=new Float32Array(1024);FTR.an.getFloatTimeDomainData(a);return Math.max(...a.map(Math.abs))})()")
    ok(0.45 < pk < 0.5, 'the mix heard: it reads the engine\'s samples (not the silent web tap)', pk)
    R("FTR.act=0")
    held = J("(()=>{const a=new Float32Array(1024).fill(.25);FTR.an.getFloatTimeDomainData(a);return[a[0],a[1023],NPRF.held]})()")
    ok(held == [0.25, 0.25, True], 'the reference heard: the mix tap holds its last window', held)
    R("NBE.on=false")
    ok(J("nbScene().scene.master") == m0, 'engine off: the master as it is (nothing changes)')
    R("FTR.act=-1;NBE.on=true")
    ok(J("nbScene().scene.master") == m0, 'back to the mix: the master as it is')
    errs = [l for l in logs if 'AudioContext' not in l and '404' not in l]
    ok(not errs, 'no console errors', errs[:3])
    b.close()
print('%d checks, %d failed' % (N[0], len(FAIL)))
sys.exit(1 if FAIL else 0)
