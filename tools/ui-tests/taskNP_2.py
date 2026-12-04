#!/usr/bin/env python3
# for: task NP 2
"""Task NP 2 (lane V): Sampler zones (FT-F24) in 421Brain, the page side. With a stand-in 421Brain, a Sampler with zones sends
   "npz" (one entry per zone, own files by buffer key with their samples in the scene's bufs, built-ins by name), the same in the lite
   scene, no "npz" in Grains mode or without zones, and the web engine's zone pick is unchanged.
   python3 tools/ui-tests/taskNP_2.py [index.html] [out dir]"""
import sys, os, json
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F14a.py'), encoding='utf-8').read()
exec(compile(src.split("with sync_playwright() as p:")[0].replace('# for: task FT-F14a', ''), 'f14a_head', 'exec'))
STUB = """window.audiolabDesktop=window.audiolabDesktop||{};window.audiolabDesktop.nativeEngine={live(o){},cmd(c,o){return Promise.resolve({ok:true})},on(){return()=>{}}};
  NBE.ready=true;NBE.on=true"""
with sync_playwright() as sync:
    b, pg, logs, R = boot(sync)
    J = lambda c: json.loads(R("JSON.stringify(" + c + ")"))
    pg.evaluate('r => AudioLab.build(r)', {'tracks': [{'name': 'Keys', 'preset': 'sampler', 'clips': []}]})
    pg.wait_for_timeout(600)
    R(STUB)
    R("ensureCtx();const I=S.tracks[0].inst;const mk=hz=>{const B=ctx.createBuffer(1,4800,ctx.sampleRate),d=B.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.sin(i*hz/ctx.sampleRate*6.283);return addBuf(B)};"
      "window.NPZ=[mk(220),mk(660)];ftZnAdd(I,NPZ[0],'Low C4',60);ftZnAdd(I,NPZ[1],'High C5',72);ftZnAdd(I,'@glass','Glass',84);ftZnSpread(I);I.zrr='rand'")
    inst = lambda lite='false': J("(()=>{const r=nbScene(%s),n=r.scene.nodes.find(n=>n.id===String(S.tracks[0].id));return{inst:n.inst,bufs:r.bufs.map(b=>b.key)}})()" % lite)
    full, lite = inst(), inst('true')
    z = full['inst'].get('npz') or []
    ok(len(z) == 3 and 'zones' not in full['inst'], 'a Sampler with zones sends npz, one entry per zone (and not the page zones)', full['inst'])
    ok(z and z[0].get('f') and z[1].get('f') and z[2].get('b') == '@glass' and z[0]['f'] != z[1]['f'], 'own samples by buffer key, built-ins by name', z)
    ok(z and all(k in full['bufs'] for k in (z[0].get('f'), z[1].get('f'))), "the zones' samples go with the scene's files", full['bufs'])
    ok(z and [(e['lo'], e['hi'], e['root']) for e in z] == [(0, 66, 60), (67, 78, 72), (79, 127, 84)], 'the ranges and roots as the page has them', z)
    ok(full['inst'].get('zrr') == 'rand', 'the round robin choice goes too')
    ok(lite['inst'].get('npz') == z and not lite['bufs'], 'the lite scene carries the same npz (no files)', lite)
    R("S.tracks[0].inst.mode='grain'")
    ok('npz' not in inst()['inst'], 'Grains mode: no zones are sent (as the page ignores them)')
    R("S.tracks[0].inst.mode='oneshot';S.tracks[0].inst.zones=[]")
    ok('npz' not in inst()['inst'], 'no zones: the Sampler goes as before')
    # the web engine's own pick is untouched
    R("const I=S.tracks[0].inst;I.zrr='cycle';ftZnAdd(I,NPZ[0],'A',60);ftZnAdd(I,NPZ[1],'B',60)")
    ok(J("[0,1,2].map(i=>ftZnPick(S.tracks[0].inst,60,.8,i)[0].n)") == ['A', 'B', 'A'], 'the web engine still takes turns as before')
    errs = [l for l in logs if 'AudioContext' not in l and '404' not in l]
    ok(not errs, 'no console errors', errs[:3])
    b.close()
print('%d checks, %d failed' % (N[0], len(FAIL)))
sys.exit(1 if FAIL else 0)
