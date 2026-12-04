#!/usr/bin/env python3
# for: task NP 6
"""Task NP 6 (lane V): Bounce with a tap point, Freeze (and up to a device) and Bounce to new track rendered by 421Brain.
   With a stand-in 421Brain: a clip bounce goes to the engine's bounce with the one track only, the clip at beat 0, the devices
   cut at the tap point (before effects: none; after one device: up to it; after the fader: the fader kept, otherwise 0 dB),
   a master at 1 with no devices and no automation; the result has the web bounce's length and rate; the project is put back;
   a freeze renders the track as trackRender set it (devices cut, fader 0 dB); engine off or an error: the web engine renders.
   python3 tools/ui-tests/taskNP_6.py"""
import sys, os, json
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F14a.py'), encoding='utf-8').read()
exec(compile(src.split("with sync_playwright() as p:")[0].replace('# for: task FT-F14a', ''), 'f14a_head', 'exec'))
STUB = """window.NPB=[];window.NPFAIL=false;window.audiolabDesktop=window.audiolabDesktop||{};window.audiolabDesktop.nativeEngine={live(o){},
  cmd(c,o){return Promise.resolve({ok:true})},on(){return()=>{}},
  bounce(scene,bufs,o){NPB.push({scene:JSON.parse(JSON.stringify(scene)),bufs:bufs.length,o});if(NPFAIL)return Promise.resolve({ok:false,error:'test'});
    const n=Math.round(((o.to-o.from)*60/S.bpm+o.tail)*o.rate),L=new Float32Array(n).fill(.25),R=new Float32Array(n).fill(.25);return Promise.resolve({ok:true,L,R,frames:n,rate:o.rate,realtime:50})}};
  NBE.ready=true;NBE.on=true"""
BNC = """(async a=>{const[tap,tail]=a;const t=S.tracks[0],c=t.clips[0],n0=NPB.length;const b=await bounceRender(t,c,null,undefined,undefined,tail,tap);
  const x=NPB.length>n0?NPB[NPB.length-1]:null;return{native:!!x,scene:x&&x.scene,o:x&&x.o,len:b.length,sr:b.sampleRate,v:b.getChannelData(0)[200],
  want:Math.ceil((c.len*60/S.bpm+(tail>0?tail:3))*44100),ntr:S.tracks.length,start:c.start}})(%s)"""
FRZ = """(async m=>{const t=S.tracks[0],n0=NPB.length,f0=t.fx.length;const r=await trackRender(t,m);const x=NPB.length>n0?NPB[NPB.length-1]:null;
  return{native:!!x,scene:x&&x.scene,o:x&&x.o,v:r&&r.buf.getChannelData(0)[300],len:r&&r.buf.length,fx:t.fx.length===f0,vol:t.vol,ntr:S.tracks.length}})(%s)"""
with sync_playwright() as sync:
    b, pg, logs, R = boot(sync)
    J = lambda c: json.loads(R("JSON.stringify(" + c + ")"))
    pg.evaluate('r => AudioLab.build(r)', {'tracks': [{'name': 'Lead', 'preset': 'acid', 'clips': []}, {'name': 'Bass', 'preset': 'acid', 'clips': []}]})
    pg.wait_for_timeout(600)
    R("const t=S.tracks[0];t.clips.push(mkClip({start:8,len:4,name:'np6',notes:[{p:57,s:0,l:1,v:.8},{p:60,s:1,l:1,v:.8}]}));"
      "const a=mkFx('comp'),d=mkFx('delay');a.id='npA';d.id='npD';t.fx.push(a,d);t.vol=.5;t.pan=.3")
    R(STUB)
    ok(R("typeof npBxRender==='function'&&typeof NPBX==='object'"), 'the block is there (npBxRender, NPBX)')
    tid = J("String(S.tracks[0].id)")
    r = R(BNC % json.dumps(['fx', 3]))
    sc = r['scene'] or {'nodes': [{}], 'inputs': {}}
    ok(r['native'], 'a clip bounce goes to 421Brain', r.get('o'))
    ok([n.get('id') for n in sc['nodes']] == [tid] and sc['inputs'] == {'@master': [{'from': tid}]}, 'the scene holds that track only, straight to the master', sc.get('inputs'))
    cl = (sc['nodes'][0].get('clips') or [{}])
    ok(len(cl) == 1 and cl[0].get('s') == 0 and len(cl[0].get('notes') or []) == 2 and r['start'] == 8, 'one clip, at beat 0 (the project clip stays at 8)', cl[:1])
    ok(sc.get('master') == 1 and sc.get('masterFx') == [] and r['o']['auto'] == '[]' and r['o']['from'] == 0 and r['o']['to'] == 4 and r['o']['tail'] == 3, 'master at 1, no master devices, no automation, beats 0 to the clip length, the tail', r['o'])
    ok(len(sc['nodes'][0].get('fx') or []) == 2 and sc['nodes'][0]['vol'] == 1 and sc['nodes'][0]['pan'] == 0, 'after effects: both devices, fader at 0 dB', sc['nodes'][0].get('fx'))
    ok(r['len'] == r['want'] and r['sr'] == 44100 and abs(r['v'] - .25) < 1e-6 and r['ntr'] == 2, 'the web bounce\'s length and rate, the engine\'s sound, the project put back', r)
    r = R(BNC % json.dumps(['in', 1]))
    ok(r['native'] and (r['scene']['nodes'][0].get('fx') or []) == [] and r['o']['tail'] == 1, 'before effects: no devices; tail 1 s', r['scene'] and r['scene']['nodes'][0].get('fx'))
    r = R(BNC % json.dumps(['d:npA', 3]))
    ok(r['native'] and [f['type'] for f in r['scene']['nodes'][0].get('fx') or []] == ['comp'], 'after the Compressor: the chain stops there', r['scene'] and r['scene']['nodes'][0].get('fx'))
    r = R(BNC % json.dumps(['fader', 3]))
    n0 = r['scene']['nodes'][0] if r['native'] else {}
    ok(abs(n0.get('vol', 0) - .5) < 1e-9 and abs(n0.get('pan', 0) - .3) < 1e-9 and len(n0.get('fx') or []) == 2, 'after the fader: the fader and pan kept', [n0.get('vol'), n0.get('pan')])
    R("S.tracks[1].solo=true")
    r = R(BNC % json.dumps(['fx', 3]))
    ok(r['native'] and r['scene']['nodes'][0]['vol'] > 0 and R("S.tracks[1].solo===true"), 'another track soloed: the bounce still has its sound, solo kept', r['scene'] and r['scene']['nodes'][0]['vol'])
    R("S.tracks[1].solo=false")
    # freeze up to a device
    r = R(FRZ % json.dumps({'upTo': 'npA'}))
    n0 = r['scene']['nodes'][0] if r['native'] else {}
    ok(r['native'] and [f['type'] for f in n0.get('fx') or []] == ['comp'] and n0.get('vol') == 1 and n0.get('pan') == 0, 'Freeze up to the Compressor: rendered by 421Brain, devices cut, fader at 0 dB', n0.get('fx'))
    ok(r['fx'] and abs(r['vol'] - .5) < 1e-9 and r['ntr'] == 2 and abs((r['v'] or 0) - .25) < 1e-6, 'the track is put back after; the recording is the engine\'s', r)
    r = R(FRZ % json.dumps('pre'))
    ok(r['native'] and (r['scene']['nodes'][0].get('fx') or []) == [], 'Freeze without effects: no devices in the scene', r['scene'] and r['scene']['nodes'][0].get('fx'))
    # engine error and engine off: the web engine
    R("NPFAIL=true")
    r = R(BNC % json.dumps(['fx', 1]))
    ok(r['native'] and r['len'] == r['want'] and abs(r['v'] - .25) > 1e-6 and not R("NBX.busy"), 'an engine error: the web engine renders the bounce', r.get('v'))
    R("NPFAIL=false;NBE.on=false")
    r = R(BNC % json.dumps(['fx', 1]))
    ok(not r['native'] and r['len'] == r['want'], 'engine off: the web engine as before')
    R("NBE.on=true")
    errs = [l for l in logs if 'AudioContext' not in l and '404' not in l and 'native bounce' not in l and 'native export' not in l]
    ok(not errs, 'no console errors', errs[:3])
    b.close()
print('%d checks, %d failed' % (N[0], len(FAIL)))
sys.exit(1 if FAIL else 0)
