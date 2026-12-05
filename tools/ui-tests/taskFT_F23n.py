#!/usr/bin/env python3
# for: task FT-F23n
"""Task FT-F23n (lane I2): a sliced Sampler (FT-F23) goes to 421Brain as one zone per key whose sample is that key's slice;
   Drum kit slice pads send their sample key. With a stand-in 421Brain (as taskNP_2).
   python3 tools/ui-tests/taskFT_F23n.py [index.html] [out dir]"""
import sys, os, json
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F14a.py'), encoding='utf-8').read()
exec(compile(src.split("with sync_playwright() as p:")[0].replace('# for: task FT-F14a', ''), 'f14a_head', 'exec'))
STUB = """window.audiolabDesktop=window.audiolabDesktop||{};window.audiolabDesktop.nativeEngine={live(o){},cmd(c,o){return Promise.resolve({ok:true})},on(){return()=>{}}};
  NBE.ready=true;NBE.on=true"""
with sync_playwright() as sync:
    b, pg, logs, R = boot(sync)
    J = lambda c: json.loads(R("JSON.stringify(" + c + ")"))
    pg.evaluate('r => AudioLab.build(r)', {'tracks': [{'name': 'Keys', 'preset': 'sampler', 'clips': []}, {'name': 'Kit', 'preset': 'drums', 'clips': []}]})
    pg.wait_for_timeout(600)
    R(STUB)
    R("ensureCtx();const B=ctx.createBuffer(2,48000,48000),d=B.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=(i%4800)/4800+.1;B.getChannelData(1).set(d);"
      "window.F23B=addBuf(B);const I=S.tracks[0].inst;I.buf=F23B;I.mode='classic';I.slices=[[0,.25],[.25,.5],[.5,.75],[.75,1]]")
    inst = lambda ti, lite='false': J("(()=>{const r=nbScene(%s),n=r.scene.nodes.find(n=>n.id===String(S.tracks[%d].id));return{inst:n.inst,bufs:r.bufs.map(b=>({key:b.key,n:b.ch&&b.ch[0]?b.ch[0].length:-1,a:b.ch&&b.ch[0]?b.ch[0][0]:0,m:b.ch&&b.ch[0]?b.ch[0][600]:0}))}})()" % (lite, ti))
    full, lite = inst(0), inst(0, 'true')
    z = full['inst'].get('npz') or []
    ok(len(z) == 128 and 'slices' not in full['inst'], 'a sliced Sampler sends 128 key zones and no slices', len(z))
    keys = [e['f'] for e in z]
    ok(len(set(keys)) == 4 and keys[36] == keys[40] == keys[32] and keys[36] != keys[37], 'key 36 is slice 1, wrapping round every 4 keys as the page plays', keys[30:42])
    ok(all(e['lo'] == e['hi'] == e['root'] for e in z), 'each zone plays its key at its own pitch')
    I = full['inst']
    ok(I.get('mode') == 'oneshot' and I.get('loop') is False and I.get('start') == 0 and I.get('end') == 1, 'One-shot, no loop, whole slice', {k: I.get(k) for k in ('mode', 'loop', 'start', 'end')})
    sb = [x for x in full['bufs'] if x['key'] in keys]
    ok(len(sb) == 4 and all(x['n'] == 12000 for x in sb), 'the four slices go with the scene files, a quarter each', sb)
    ok(sb and all(abs(x['a']) < 1e-6 for x in sb) and abs(sb[1]['m'] - ((12000 + 600) % 4800 / 4800 + .1)) < 1e-4, 'slice audio cut from the right place, faded in', sb[:2])
    ok(lite['inst'].get('npz') == z and not lite['bufs'], 'the lite scene carries the same zones (no files)')
    ok(inst(0)['inst'].get('npz') == z, 'the same keys next time (slices cut once)')
    R("S.tracks[0].inst.mode='grain'")
    ok('npz' not in inst(0)['inst'], 'Grains: no zones (the page ignores slices there)')
    R("S.tracks[0].inst.mode='classic';S.tracks[0].inst.slices=null")
    ok('npz' not in inst(0)['inst'], 'no slices: the Sampler goes as before')
    # drum kit slice pads send their sample key
    R("const K=S.tracks[1].inst;ensurePads(K);K.pads[0]={...K.pads[0],type:'smp',buf:F23B,s:0,e:.25}")
    k = inst(1)
    p0 = k['inst']['pads'][0]
    ok(p0.get('type') == 'smp' and p0.get('f') and p0['f'] in [x['key'] for x in k['bufs']], 'a slice pad sends its sample key and file', p0)
    ok('f' not in k['inst']['pads'][1], 'other pads unchanged')
    ok(R("S.tracks[1].inst.pads[0].f===undefined&&!!S.tracks[0].inst.buf"), 'the song itself is untouched')
    errs = [l for l in logs if 'AudioContext' not in l and '404' not in l]
    ok(not errs, 'no console errors', errs[:3])
    b.close()
print('%d checks, %d failed' % (N[0], len(FAIL)))
sys.exit(1 if FAIL else 0)
