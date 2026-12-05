#!/usr/bin/env python3
# for: task NP 16
"""Task NP 16 (lane V): user devices (XT-EX4) in 421Brain. With a stand-in 421Brain: a user device on a track goes to the engine as
   its device "xu" (structure g, settings v worked out from the file's formulas, rs), in the full and the lite scene and on the
   master; a knob turn changes only v and goes by the live knob path (no reload); another file changes the structure (nbSkel);
   Reset safety raises rs and sends it; built-in devices and the project are untouched; engine off: nothing new is sent.
   python3 tools/ui-tests/taskNP_16.py [index.html] [out dir]"""
import sys, os, json
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F14a.py'), encoding='utf-8').read()
exec(compile(src.split("with sync_playwright() as p:")[0].replace('# for: task FT-F14a', ''), 'f14a_head', 'exec'))
STUB = """window.NPLOG=[];window.audiolabDesktop=window.audiolabDesktop||{};window.audiolabDesktop.nativeEngine={live(o){},cmd(c,o){NPLOG.push([c,o]);return Promise.resolve({ok:true})},on(){return()=>{}}};
  NBE.ready=true;NBE.on=true"""
with sync_playwright() as sync:
    b, pg, logs, R = boot(sync)
    J = lambda c: json.loads(R("JSON.stringify(" + c + ")"))
    pg.evaluate('r => AudioLab.build(r)', {'tracks': [{'name': 'Gtr', 'preset': 'acid', 'clips': []}]})
    pg.wait_for_timeout(600)
    R(STUB)
    R("ensureCtx()")
    ok(R("typeof npXuFx==='function'&&typeof NP_XU==='object'"), 'the block is in the page')
    ty = J("XT_HOOKS.userDevices.newDevice()")
    ok(isinstance(ty, str) and ty.startswith('xu_'), 'a user device (the starter Warm echo) is in My devices', ty)
    R("const t=S.tracks[0];const f=mkFx(%s);t.fx.push(f);t.fx.push(mkFx('delay'));S.mfx=S.mfx||[];S.mfx.push(mkFx(%s));changed()" % (json.dumps(ty), json.dumps(ty)))
    fx = J("nbScene().scene.nodes[0].fx")
    e = fx[0] if fx else {}
    ok(e.get('type') == 'xu' and e.get('p', {}).get('xu') == ty, 'the track\'s user device goes as the engine\'s "xu"', e)
    ok(e.get('p', {}).get('v') == [0.33, 0.48], 'its settings worked out from the file\'s formulas (330 ms / 1000, 48 % / 100)', e.get('p', {}).get('v'))
    g = json.loads(e['p']['g']) if e.get('p') else {}
    ok(g.get('b') == [['delay', ''], ['gain', '']] and [-1, 0, ''] in g.get('w', []) and [1, 0, ''] in g.get('w', []), 'its structure: blocks and wires by index (the feedback loop kept)', g)
    ok(len(fx) == 2 and fx[1]['type'] == 'delay', 'the built-in Echo next to it is untouched', [x['type'] for x in fx])
    ok(J("nbScene().scene.masterFx.map(x=>x.type)")[-1] == 'xu', 'a user device on the master goes too')
    ok(J("nbScene(true).scene.nodes[0].fx[0].type") == 'xu', 'the lite scene (knob check) too')
    ok(J("S.tracks[0].fx[0].type") == ty, 'the project itself keeps its device')
    # a knob turn: only v changes, by the live knob path
    R("NBP.skLite=nbSkel(nbScene(true).scene);NBP.vals=nbVals(nbScene(true).scene);NBP.busy=false;NPLOG.length=0;S.tracks[0].fx[0].p.time=120;nbKnobs()")
    pg.wait_for_timeout(300)
    sent = J("NPLOG.filter(x=>x[0]==='params').map(x=>JSON.parse(x[1].list)).flat().filter(e=>e.k==='fx')")
    ok(sent and sent[-1]['p']['v'] == [0.12, 0.48] and sent[-1]['i'] == 0, 'Time 120 ms: the knob path sends v [0.12, 0.48] (no reload)', sent)
    ok(J("nbSkel(nbScene(true).scene)===NBP.skLite"), 'a knob turn keeps the structure')
    sk0 = R("nbSkel(nbScene(true).scene)")
    ty2 = J("XT_HOOKS.userDevices.newDevice()")
    R("S.tracks[0].fx[0]=mkFx(%s)" % json.dumps(ty2))
    ok(R("nbSkel(nbScene(true).scene)") != sk0, 'another device file: the structure changes (the whole project goes again)')
    # Reset safety
    R("NPLOG.length=0;NBP.vals=nbVals(nbScene(true).scene);NBP.skLite=nbSkel(nbScene(true).scene);NACT[%s].rst(S.tracks[0].fx[0])" % json.dumps(ty2))
    pg.wait_for_timeout(300)
    rs = J("nbScene().scene.nodes[0].fx[0].p.rs")
    sent = J("NPLOG.filter(x=>x[0]==='params').map(x=>JSON.parse(x[1].list)).flat().filter(e=>e.k==='fx')")
    ok(rs == 1 and sent and sent[-1]['p']['rs'] == 1, 'Reset safety: rs goes up and is sent to the engine', [rs, sent])
    R("NBE.on=false;NPLOG.length=0;S.tracks[0].fx[0].p.time=200;nbKnobs()")
    pg.wait_for_timeout(200)
    ok(J("NPLOG.length") == 0, 'engine off: nothing is sent')
    errs = [l for l in logs if 'AudioContext' not in l and '404' not in l]
    ok(not errs, 'no console errors', errs[:3])
    b.close()
print('%d checks, %d failed' % (N[0], len(FAIL)))
sys.exit(1 if FAIL else 0)
