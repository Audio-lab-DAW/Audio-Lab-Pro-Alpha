#!/usr/bin/env python3
# for: task VX
"""Task VX-4 (Mouth Kit records, lane V): a fake microphone beatboxes K H S H K H S O into an armed Mouth Kit track; Record writes the hits as pad notes
   into one take (one undo step); "Plays" sends the hits to a Drum kit track, whose take then holds them; the choice saves and reopens in the .421 file.
   python3 tools/ui-tests/taskVX_4.py [index.html] [out dir]"""
import sys, os, json, wave, struct, math, random, tempfile
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F14a.py'), encoding='utf-8').read()
exec(compile(src.split("with sync_playwright() as p:")[0].replace('# for: task FT-F14a', ''), 'f14a_head', 'exec'))
sr = 48000; TMP = tempfile.mkdtemp(); rnd = random.Random(5)
def hit(kind, d=.3):
    n = int(d*sr); o = []; ph = 0; a = b = c = e = 0.0
    for i in range(n):
        t = i/sr; z = rnd.uniform(-1, 1); y = 0.0
        if kind == 'K':
            ph += 2*math.pi*75*(1+1.8*math.exp(-t/.007))/sr; a += .06*(z-a); y = math.sin(ph)*math.exp(-t/.07) + a*2.5*math.exp(-t/.005)
        elif kind == 'S':
            a += .5*(z-a); hp = a-b; b += .1*(a-b); y = hp*2*math.exp(-t/.085) + .3*math.sin(2*math.pi*215*t)*math.exp(-t/.03)
        else:
            h1 = z-c; c = z; h2 = h1-e; e = h1; y = h2*.33*min(1, t/.0015)*math.exp(-t/(.26 if kind == 'O' else .018))
        o.append(.5*y + rnd.uniform(-1, 1)*3e-4)
    return o
def wav(name, x):
    fn = os.path.join(TMP, name)
    with wave.open(fn, 'wb') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr)
        f.writeframes(b''.join(struct.pack('<h', int(max(-1, min(1, v))*32767)) for v in x))
    return fn
PAT = 'KHSHKHSO'
x = [0.0]*int(.5*sr)
for _ in range(6):
    for k in PAT: x += hit(k)
BB = wav('beatbox.wav', x)
ARGS[:] = ARGS + ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--use-file-for-fake-audio-capture='+BB]
with sync_playwright() as sync:
    b, pg, logs, R = boot(sync, dsf=1.75)
    pg.set_viewport_size({'width': 2194, 'height': 1139})
    J = lambda c: json.loads(R("JSON.stringify("+c+")"))
    pg.evaluate('r => AudioLab.build(r)', {'tracks': [{'name': 'Mouth', 'preset': 'vxkit', 'clips': []}, {'name': 'Drums', 'preset': 'drums', 'clips': []}]})
    pg.wait_for_timeout(600)
    R("UI.vxk=null;S.bpm=120;S.loop=false;const t=S.tracks[0];selT=t.id;renderFx()"); pg.wait_for_timeout(300)
    R("armTrack(S.tracks[0])"); pg.wait_for_timeout(900)
    ok(R("!!(VXKT.live&&VXKT.live.t===S.tracks[0])"), 'arming the Mouth Kit track turns Listen on')
    ok(R("!!fxin.querySelector('.dev[data-d=inst] select[data-vxkt]')"), 'the device shows the Plays choice')
    pg.wait_for_timeout(1500)
    R("recStart()"); pg.wait_for_timeout(7000)
    live = J("(REC.notes.get(S.tracks[0].id)||[]).length")
    ok(live >= 12, 'hits collect in the take while recording', live)
    pg.screenshot(path=os.path.join(OUT, 'vx4_rec_dark.png'))
    R("tmApply('chart')"); pg.wait_for_timeout(600); pg.screenshot(path=os.path.join(OUT, 'vx4_rec_light.png')); R("tmApply('orbit')")
    nu = R("UNDO.length"); R("recStop()"); pg.wait_for_timeout(800)
    ok(R("UNDO.length") == nu + 1, 'one undo step for the take', (nu, R("UNDO.length")))
    cl = J("S.tracks[0].clips.map(c=>({s:c.start,n:c.notes.map(n=>[n.p,+(c.start+n.s).toFixed(3),n.l,n.v])}))")
    ok(len(cl) == 1, 'one clip on the Mouth Kit track', len(cl))
    ns = sorted(cl[0]['n'] if cl else [], key=lambda n: n[1])
    sym = ''.join({36: 'K', 38: 'S', 42: 'H', 46: 'O'}.get(n[0], '?') for n in ns)
    best = max((sum(1 for i, ch in enumerate(sym) if ch == PAT[(i+o) % 8]) for o in range(8)), default=0)
    ok(len(ns) >= 12 and best >= .85*len(sym), 'the take holds the pattern as pad notes (kick 36, snare 38, hats 42 and 46)', (sym, best))
    gaps = [round(ns[i+1][1]-ns[i][1], 3) for i in range(len(ns)-1)]
    good = [g for g in gaps if .5 < g < .7]
    ok(len(good) >= .85*len(gaps), 'hits 0.3 s (0.6 beats at 120) apart, as beatboxed', gaps[:12])
    ok(all(.3 <= n[3] <= 1 and n[2] == .25 for n in ns), 'velocity from loudness, each note a sixteenth', [n[3] for n in ns][:8])
    rn = R("(async()=>{const bf=await renderMix(48000,0,4,0,false,null,false);const a=bf.getChannelData(0);let pk=0,nan=0;for(const v of a){if(v!==v)nan++;else pk=Math.max(pk,Math.abs(v))}return{pk,nan}})()")
    ok(rn['nan'] == 0 and rn['pk'] > .05, 'the take plays the kit in an export', rn)
    R("undo()"); pg.wait_for_timeout(300)
    ok(R("S.tracks[0].clips.length") == 0, 'Undo removes the whole take')
    # play another drum track
    R("selT=S.tracks[0].id;renderFx()"); pg.wait_for_timeout(300)
    pg.locator('.dev[data-d=inst] select[data-vxkt]').first.select_option(label='Plays Drums'); pg.wait_for_timeout(300)
    ok(R("String(S.tracks[0].inst.tgt)===String(S.tracks[1].id)"), 'Plays: the Drums track is chosen')
    if not R("VXKT.live"): R("vxkListen(S.tracks[0])"); pg.wait_for_timeout(800)
    R("recStart()"); pg.wait_for_timeout(4000); R("recStop()"); pg.wait_for_timeout(800)
    ok(R("S.tracks[0].clips.length") == 0 and R("S.tracks[1].clips.length") == 1, 'the take is written on the Drums track, not the Mouth Kit', [R("S.tracks[0].clips.length"), R("S.tracks[1].clips.length")])
    ok(R("S.tracks[1].clips.length&&S.tracks[1].clips[0].notes.length>=6&&S.tracks[1].clips[0].notes.every(n=>[36,37,38,39,42,45,46].includes(n.p))"), 'the Drums take holds the pad notes')
    pg.screenshot(path=os.path.join(OUT, 'vx4_plays_dark.png'))
    rt = R("""(async()=>{const{blob}=await pfPack(curP());const K=await unpackProject(new File([blob],'R.421'));const a=K.project.tracks[0],d=K.project.tracks[1];
      return String(a.inst.tgt)===String(d.id)&&d.clips.length===1?'same':'differs'})()""")
    ok(rt == 'same', 'the Plays choice and the take save and reopen in the .421 file', rt)
    R("vxkStop()")
    errs = [l for l in logs if 'AudioContext' not in l and '404' not in l]
    ok(not errs, 'no console errors', errs[:3])
    b.close()
print('\n%d checks, %d failed' % (N[0], len(FAIL))); sys.exit(1 if FAIL else 0)
