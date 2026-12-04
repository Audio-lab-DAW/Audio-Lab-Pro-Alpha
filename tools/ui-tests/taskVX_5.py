#!/usr/bin/env python3
# for: task VX-5
"""Task VX-5 (Sing Synth and Mouth Kit in 421Brain, lane V): with a stand-in 421Brain (its live input recorded), a fake microphone hums a slightly
   sharp C, E, G: every tracker frame goes to the Sing Synth's track as cc 102 (pitch) and cc 103 (loudness, brightness, breath), and cc 104
   when Listen stops; the scene carries the resolved key (kr, ks). A beatboxed K H S H pattern goes to the Mouth Kit's track as live pad notes.
   With 421Brain off the frames are not sent.   python3 tools/ui-tests/taskVX_5.py [index.html] [out dir]"""
import sys, os, json, wave, struct, math, random, tempfile
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F14a.py'), encoding='utf-8').read()
exec(compile(src.split("with sync_playwright() as p:")[0].replace('# for: task FT-F14a', ''), 'f14a_head', 'exec'))
sr = 48000; TMP = tempfile.mkdtemp(); rnd = random.Random(5)
def tone(f, d, amp=.5):
    n = int(d*sr); o = []; ph = 0
    for i in range(n):
        ph += 2*math.pi*f/sr; env = min(1, i/(.01*sr))*min(1, (n-i)/(.02*sr)); o.append(amp*env*(math.sin(ph)+.4*math.sin(2*ph)+.2*math.sin(3*ph))/1.6)
    return o
def hit(kind, d=.3):
    n = int(d*sr); o = []; ph = 0; a = b = c = e = 0.0
    for i in range(n):
        t = i/sr; z = rnd.uniform(-1, 1); y = 0.0
        if kind == 'K': ph += 2*math.pi*75*(1+1.8*math.exp(-t/.007))/sr; a += .06*(z-a); y = math.sin(ph)*math.exp(-t/.07) + a*2.5*math.exp(-t/.005)
        elif kind == 'S': a += .5*(z-a); hp = a-b; b += .1*(a-b); y = hp*2*math.exp(-t/.085) + .3*math.sin(2*math.pi*215*t)*math.exp(-t/.03)
        else: h1 = z-c; c = z; h2 = h1-e; e = h1; y = h2*.33*min(1, t/.0015)*math.exp(-t/.018)
        o.append(.5*y + rnd.uniform(-1, 1)*3e-4)
    return o
sil = lambda d: [0.0]*int(d*sr)
x = sil(.8)
sh = 2**(.3/12)
for f in (261.63*sh, 329.63*sh, 392.0*sh): x += tone(f, .7) + sil(.3)
x += sil(.6)
for _ in range(4):
    for k in 'KHSH': x += hit(k)
fn = os.path.join(TMP, 'mic.wav')
with wave.open(fn, 'wb') as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes(b''.join(struct.pack('<h', int(max(-1, min(1, v))*32767)) for v in x*4))
ARGS[:] = ARGS + ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--use-file-for-fake-audio-capture='+fn]
STUB = """window.VXNLOG=[];window.audiolabDesktop=window.audiolabDesktop||{};window.audiolabDesktop.nativeEngine={live(o){VXNLOG.push(o)},cmd(){return Promise.resolve({ok:true})},on(){return()=>{}}};
  NBE.ready=true;NBE.on=true"""
with sync_playwright() as sync:
    b, pg, logs, R = boot(sync, dsf=1.75)
    pg.set_viewport_size({'width': 2194, 'height': 1139})
    J = lambda c: json.loads(R("JSON.stringify("+c+")"))
    pg.evaluate('r => AudioLab.build(r)', {'tracks': [{'name': 'Sing', 'preset': 'vxsyn', 'clips': []}, {'name': 'Mouth', 'preset': 'vxkit', 'clips': []}]})
    pg.wait_for_timeout(600)
    R("S.bpm=120;const t=S.tracks[0];selT=t.id;t.inst.key='0';t.inst.scale='major';renderFx()"); pg.wait_for_timeout(300)
    k = J("niSmpInst(S.tracks[0].inst,null)")
    ok(k.get('kr') == 0 and k.get('ks') == 'major' and k.get('preset') == 'vxsyn', 'the scene carries the resolved key: kr 0, ks major', {a: k.get(a) for a in ('kr', 'ks')})
    R("S.tracks[0].inst.key='free'"); ok(J("niSmpInst(S.tracks[0].inst,null).kr") == -1, 'Free key: kr -1'); R("S.tracks[0].inst.key='0'")
    ok(R("S.tracks[0].inst.kr===undefined"), 'the project itself is not changed by the scene')
    # web only first: no frames go anywhere
    R("vxsListen(S.tracks[0])"); pg.wait_for_timeout(1500)
    ok(R("!!VXS.live&&!VXS.live.nb"), 'Listen without 421Brain: the page plays (no native frames)')
    R("vxsStop()"); pg.wait_for_timeout(200)
    R(STUB)
    R("vxsListen(S.tracks[0])"); pg.wait_for_timeout(5000)
    L = J("(()=>{const n=String(S.tracks[0].id),a=VXNLOG.filter(o=>o.n===n);return{c2:a.filter(o=>o.p===102).map(o=>o.v),c3:a.filter(o=>o.p===103).length,on:a.filter(o=>o.t==='on').length}})()")
    ok(len(L['c2']) > 300 and abs(len(L['c2']) - L['c3']) <= 2, 'every tracker frame goes to 421Brain (cc 102 and cc 103 in pairs)', (len(L['c2']), L['c3']))
    notes = sorted(set(round(v*128) for v in L['c2'] if v > 0))
    sung = [round(v*128, 2) for v in L['c2'] if v > 0]
    near = lambda m: sum(1 for s in sung if abs(s-m-.3) < .25)
    ok(near(60) > 20 and near(64) > 20 and near(67) > 20, 'the sung pitch reaches it unsnapped (C, E, G about 30 cents sharp)', (near(60), near(64), near(67), notes[:12]))
    ok(L['on'] == 0, 'no notes are played for the voice (the synth follows the frames)')
    ok(R("VXS.live&&VXS.live.nb===true"), 'the worklet posts every frame while 421Brain plays')
    pg.screenshot(path=os.path.join(OUT, 'vx5_sing_dark.png'))
    R("tmApply('chart')"); pg.wait_for_timeout(600); pg.screenshot(path=os.path.join(OUT, 'vx5_sing_light.png')); R("tmApply('orbit')")
    R("VXNLOG.length=0;vxsStop()"); pg.wait_for_timeout(200)
    ok(R("VXNLOG.some(o=>o.p===104&&o.n===String(S.tracks[0].id))"), 'Listen stops: cc 104 closes the voice in 421Brain')
    # the Mouth Kit
    R("VXNLOG.length=0;selT=S.tracks[1].id;renderFx();vxkListen(S.tracks[1])"); pg.wait_for_timeout(9000)
    K = J("VXNLOG.filter(o=>o.n===String(S.tracks[1].id)&&o.t==='on').map(o=>[o.p,+o.v.toFixed(2)])")
    ok(len(K) >= 8, 'beatboxed hits go to 421Brain as live notes on the Mouth Kit track', len(K))
    ok(all(p in (36, 37, 38, 39, 42, 45, 46) for p, v in K) and any(p == 36 for p, v in K) and any(p == 38 for p, v in K), 'pad notes: kick 36, snare 38, hats', [p for p, v in K][:16])
    H = [(p, v) for p, v in K if v > .011]   # v .01: the nearly silent closed hat that chokes an open hat played too soon
    ok(all(.05 <= v <= 1 for p, v in H) and all(p == 42 for p, v in K if v <= .011), 'velocity from loudness (and the choke is a silent closed hat)', [v for p, v in K][:8])
    pg.wait_for_timeout(1200)
    ok(R("VXNLOG.filter(o=>o.n===String(S.tracks[1].id)&&o.t==='off').length") >= len(K), 'each hit is released again', (R("VXNLOG.filter(o=>o.n===String(S.tracks[1].id)&&o.t==='off').length"), len(K)))
    pg.screenshot(path=os.path.join(OUT, 'vx5_kit_dark.png'))
    R("vxkStop()")
    errs = [l for l in logs if 'AudioContext' not in l and '404' not in l]
    ok(not errs, 'no console errors', errs[:3])
    b.close()
print('\n%d checks, %d failed' % (N[0], len(FAIL))); sys.exit(1 if FAIL else 0)
