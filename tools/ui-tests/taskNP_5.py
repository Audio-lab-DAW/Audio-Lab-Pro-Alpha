#!/usr/bin/env python3
# for: task NP 5
"""Task NP 5 (lane V): stems rendered by 421Brain. With a stand-in 421Brain: a stem of the Export dialog goes to the engine's
   bounce with the scene cut to that track (its node only, no sends, its output to the master, the master kept), a soloed song
   still gives the stem its sound (solo put back after), the mix and a non-export one-track render keep their old paths, a track
   in a muted group and an engine error fall back to the web engine (nbApi put back).   python3 tools/ui-tests/taskNP_5.py"""
import sys, os, json
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F14a.py'), encoding='utf-8').read()
exec(compile(src.split("with sync_playwright() as p:")[0].replace('# for: task FT-F14a', ''), 'f14a_head', 'exec'))
STUB = """window.NPB=[];window.NPFAIL=false;window.audiolabDesktop=window.audiolabDesktop||{};window.audiolabDesktop.nativeEngine={live(o){},
  cmd(c,o){return Promise.resolve({ok:true})},on(){return()=>{}},
  bounce(scene,bufs,o){NPB.push({scene:JSON.parse(JSON.stringify(scene)),bufs:bufs.length,o});if(NPFAIL)return Promise.resolve({ok:false,error:'test'});
    const n=Math.round((o.to-o.from)*60/S.bpm*o.rate),L=new Float32Array(n).fill(.25),R=new Float32Array(n).fill(.25);return Promise.resolve({ok:true,L,R,frames:n,rate:o.rate,realtime:50})}};
  NBE.ready=true;NBE.on=true"""
RUN = """(async a=>{const[only,stems,label]=a;EXR={stems,phase:'render',label,t0:performance.now(),lastQ:0,lastT:performance.now(),k:0,n:0,done:0,jobs:1,base:0,span:1};
  const c=document.getElementById('exCancel');if(c)c.hidden=false;const n0=NPB.length;let b;
  try{b=await renderMixChunked(48000,0,4,0,false,only,null,false)}finally{if(c)c.hidden=true}
  const x=NPB.length>n0?NPB[NPB.length-1]:null;return{native:!!x,scene:x&&x.scene,v:b?b.getChannelData(0)[100]:null,api:nbApi()===window.audiolabDesktop.nativeEngine}})(%s)"""
with sync_playwright() as sync:
    b, pg, logs, R = boot(sync)
    J = lambda c: json.loads(R("JSON.stringify(" + c + ")"))
    pg.evaluate('r => AudioLab.build(r)', {'tracks': [{'name': 'Lead', 'preset': 'acid', 'clips': []}, {'name': 'Bass', 'preset': 'acid', 'clips': []}]})
    pg.wait_for_timeout(600)
    R(STUB)
    ok(R("typeof npStemCut==='function'&&typeof NPST==='object'"), 'the block is there (npStemCut, NPST)')
    ids = J("S.tracks.map(t=>String(t.id))")
    run = lambda only, stems=True, label=None: R(RUN % json.dumps([only, stems, label]))
    r = run(J("S.tracks[0].id"), True, 'Lead')
    ok(r['native'], 'a stem goes to 421Brain', r.get('scene') and [n['id'] for n in r['scene']['nodes']])
    sc = r['scene'] or {'nodes': [], 'inputs': {}}
    ok([n['id'] for n in sc['nodes']] == [ids[0]] and sc['inputs'] == {'@master': [{'from': ids[0]}]}, 'the scene holds that track only, straight to the master', sc.get('inputs'))
    ok(abs((r['v'] or 0) - .25) < 1e-6 and r['api'], 'the engine\'s render is the stem; nbApi is put back', r)
    ok(sc.get('master') is not None and 'masterFx' in sc, 'the master level and devices stay in the scene')
    # soloed song: the stem's track keeps its level
    R("S.tracks[1].solo=true")
    r = run(J("S.tracks[0].id"), True, 'Lead')
    ok(r['native'] and r['scene']['nodes'][0]['vol'] > 0, 'another track soloed: the stem still has its sound', r['scene'] and r['scene']['nodes'][0]['vol'])
    ok(R("S.tracks[1].solo===true&&!S.tracks[0].solo"), 'the solo buttons are put back')
    R("S.tracks[1].solo=false")
    # not a stem export: old paths
    r = run(J("S.tracks[0].id"), False, 'Lead')
    ok(not r['native'], 'a one-track render outside a stem export stays on the web engine (analysis renders)')
    r = run(J("S.tracks[0].id"), True, 'Bass')
    ok(not r['native'], 'a render that is not the dialog\'s current stem stays on the web engine')
    # muted group: web engine
    R("const g=S.tracks[1];g.kind='group';g.mute=true;S.tracks[0].grp=g.id")
    r = run(J("S.tracks[0].id"), True, 'Lead')
    ok(not r['native'], 'a track inside a muted group: the web engine renders the stem')
    R("const g=S.tracks[1];g.mute=false;g.kind=undefined;delete S.tracks[0].grp")
    # engine error: falls back, nbApi back
    R("NPFAIL=true")
    r = run(J("S.tracks[0].id"), True, 'Lead')
    ok(r['native'] and r['api'] and r['v'] is not None and abs(r['v'] - .25) > 1e-6, 'an engine error: the web engine renders it, nbApi put back', r.get('v'))
    R("NPFAIL=false")
    errs = [l for l in logs if 'AudioContext' not in l and '404' not in l and 'native stem' not in l and 'native export' not in l]
    ok(not errs, 'no console errors', errs[:3])
    b.close()
print('%d checks, %d failed' % (N[0], len(FAIL)))
sys.exit(1 if FAIL else 0)
