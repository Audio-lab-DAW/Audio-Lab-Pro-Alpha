#!/usr/bin/env python3
# for: task VX
"""Task VX-2 (Sing Synth records, lane V): a fake microphone hums C, E, G slightly sharp into an armed Sing Synth track; Record writes the corrected notes into one take (one undo step), and the take saves and reopens in the .421 file.
   python3 tools/ui-tests/taskVX_2.py [index.html] [out dir]"""
import sys, os, json, wave, struct, math, tempfile
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F14a.py'), encoding='utf-8').read()
exec(compile(src.split("with sync_playwright() as p:")[0].replace('# for: task FT-F14a', ''), 'f14a_head', 'exec'))
sr = 48000; TMP = tempfile.mkdtemp()
def tone(f, d, amp=.5):
    n = int(d*sr); o = []; ph = 0
    for i in range(n):
        t = i/sr; ph += 2*math.pi*f*(1+.004*math.sin(2*math.pi*5.5*t))/sr
        env = min(1, i/(.01*sr))*min(1, (n-i)/(.02*sr)); o.append(amp*env*(math.sin(ph)+.4*math.sin(2*ph)+.2*math.sin(3*ph))/1.6)
    return o
sil = lambda d: [0.0]*int(d*sr)
def wav(name, x):
    fn = os.path.join(TMP, name)
    with wave.open(fn, 'wb') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr)
        f.writeframes(b''.join(struct.pack('<h', int(max(-1, min(1, v))*32767)) for v in x))
    return fn
sharp = 2**(.35/12)  # 35 cents sharp: C, E, G of C major
x = sil(1.0)
for f, d in [(261.63*sharp, .7), (329.63*sharp, .7), (392.0*sharp, .7)]: x += tone(f, d) + sil(.3)
MEL = wav('hum.wav', (x + sil(1.0))*3)
ARGS[:] = ARGS + ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--use-file-for-fake-audio-capture='+MEL]
with sync_playwright() as sync:
    b, pg, logs, R = boot(sync, dsf=1.75)
    pg.set_viewport_size({'width': 2194, 'height': 1139})
    J = lambda c: json.loads(R("JSON.stringify("+c+")"))
    pg.evaluate('r => AudioLab.build(r)', {'tracks': [{'name': 'Sing', 'preset': 'vxsyn', 'clips': []}]})
    pg.wait_for_timeout(600)
    R("S.bpm=120;S.loop=false;const t=S.tracks[0];selT=t.id;t.inst.key='0';t.inst.scale='major';t.inst.rt=0;t.inst.glide=0;t.inst.vib=-100;renderFx()"); pg.wait_for_timeout(300)
    R("armTrack(S.tracks[0])"); pg.wait_for_timeout(800)
    ok(R("!!(VXS.live&&VXS.live.t===S.tracks[0])"), 'arming the Sing Synth track turns Listen on')
    ok(R("S.tracks[0].clips.length") == 0, 'no clip before recording')
    R("recStart()"); pg.wait_for_timeout(300)
    ok(R("REC.on"), 'Record runs')
    pg.wait_for_timeout(7000)
    live = J("(REC.notes.get(S.tracks[0].id)||[]).length")
    ok(live >= 3, 'notes collect in the take while recording', live)
    pg.screenshot(path=os.path.join(OUT, 'vx2_rec_dark.png'))
    R("tmApply('chart')"); pg.wait_for_timeout(600); pg.screenshot(path=os.path.join(OUT, 'vx2_rec_light.png')); R("tmApply('orbit')")
    nu = R("UNDO.length")
    R("recStop()"); pg.wait_for_timeout(800)
    ok(R("UNDO.length") == nu + 1, 'one undo step for the take', (nu, R("UNDO.length")))
    cl = J("S.tracks[0].clips.map(c=>({s:c.start,l:c.len,n:c.notes.map(n=>[n.p,+n.s.toFixed(3),+n.l.toFixed(3),n.v])}))")
    ok(len(cl) == 1, 'one clip on the Sing Synth track', len(cl))
    ns = cl[0]['n'] if cl else []
    ps = [n[0] for n in ns]
    ok(len(ns) >= 4 and set(ps) <= {60, 64, 67}, 'the clip holds the corrected notes C, E, G only', ps)
    seq = all((ps[i], ps[i+1]) in [(60, 64), (64, 67), (67, 60)] for i in range(len(ps)-1))
    ok(seq, 'in the hummed order C, E, G, C, ...', ps)
    ls = [n[2] for n in ns[1:-1]]
    ok(all(.9 < l < 1.8 for l in ls), 'each note about as long as hummed (0.7 s = 1.4 beats at 120)', ls)
    ok(all(.3 <= n[3] <= 1 for n in ns), 'velocity from loudness, between 0.3 and 1', [n[3] for n in ns])
    st = sorted(n[1] for n in ns)[1:]; gaps = [round(st[i+1]-st[i], 2) for i in range(len(st)-1)]
    ok(all(1.7 < g < 2.3 for g in gaps if g < 2.6), 'notes one second (2 beats) apart, as hummed (the first may start with Record)', gaps)
    rt = R("""(async()=>{const{blob}=await pfPack(curP());const K=await unpackProject(new File([blob],'R.421'));const a=K.project.tracks[0],b=S.tracks[0];
      return a.inst.preset===b.inst.preset&&a.inst.key===b.inst.key&&a.inst.scale===b.inst.scale&&JSON.stringify(a.clips.map(c=>c.notes.map(n=>[n.p,n.s,n.l])))===JSON.stringify(b.clips.map(c=>c.notes.map(n=>[n.p,n.s,n.l])))?'same':'differs'})()""")
    ok(rt == 'same', 'the Sing Synth and its take save and reopen in the .421 file', rt)
    rn = R("(async()=>{const bf=await renderMix(48000,0,6,0,false,null,false);const a=bf.getChannelData(0);let pk=0,nan=0;for(const v of a){if(v!==v)nan++;else pk=Math.max(pk,Math.abs(v))}return{pk,nan}})()")
    ok(rn['nan'] == 0 and rn['pk'] > .02, 'the take plays the Sing Synth in an export', rn)
    R("undo()"); pg.wait_for_timeout(300)
    ok(R("S.tracks[0].clips.length") == 0, 'Undo removes the whole take')
    R("vxsStop()")
    errs = [l for l in logs if 'AudioContext' not in l and '404' not in l]
    ok(not errs, 'no console errors', errs[:3])
    b.close()
print('\n%d checks, %d failed' % (N[0], len(FAIL))); sys.exit(1 if FAIL else 0)
