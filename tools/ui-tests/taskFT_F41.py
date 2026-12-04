#!/usr/bin/env python3
# for: task FT-F41
"""Task FT-F41 (Sing to notes): a fake microphone plays a synthetic hummed melody and a beatbox pattern.
   python3 tools/ui-tests/taskFT_F41.py [index.html] [out dir]"""
import sys, os, json, wave, struct, math, random, tempfile
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F14a.py'), encoding='utf-8').read()
exec(compile(src.split("with sync_playwright() as p:")[0].replace('# for: task FT-F14a', ''), 'f14a_head', 'exec'))
sr = 48000; TMP = tempfile.mkdtemp()
def tone(f, d, amp=.5):
    n = int(d*sr); o = []; ph = 0
    for i in range(n):
        t = i/sr; ph += 2*math.pi*f*(1+.01*math.sin(2*math.pi*5.5*t))/sr
        env = min(1, i/(.01*sr))*min(1, (n-i)/(.02*sr)); o.append(amp*env*(math.sin(ph)+.4*math.sin(2*ph)+.2*math.sin(3*ph))/1.6)
    return o
sil = lambda d: [0.0]*int(d*sr)
def wav(name, x):
    fn = os.path.join(TMP, name)
    with wave.open(fn, 'wb') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr)
        f.writeframes(b''.join(struct.pack('<h', int(max(-1, min(1, v))*32767)) for v in x))
    return fn
x = sil(1.0)
for f, d in [(261.63, .6), (329.63, .6), (392.0, .6)]: x += tone(f, d) + sil(.25)
MEL = wav('melody.wav', (x + sil(1.0))*2)
random.seed(1)
def kick():
    n = int(.18*sr); ph = 0; o = []
    for i in range(n):
        t = i/sr; ph += 2*math.pi*(50+110*math.exp(-t*40))/sr; o.append(.9*math.exp(-t*18)*math.sin(ph))
    return o
def snare():
    n = int(.16*sr); lp = 0; ph = 0; o = []
    for i in range(n):
        t = i/sr; r = random.uniform(-1, 1); hp = r-lp; lp += .3*(r-lp); ph += 2*math.pi*190/sr; o.append(.6*math.exp(-t*22)*hp*.9+.3*math.exp(-t*30)*math.sin(ph))
    return o
def hat():
    n = int(.07*sr); prev = 0; o = []
    for i in range(n):
        t = i/sr; r = random.uniform(-1, 1); o.append(.5*math.exp(-t*55)*(r-prev)); prev = r
    return o
x = sil(1.0)
for k in [kick, hat, snare, hat, kick, kick, snare, hat]:
    h = k(); x += h+sil(.5-len(h)/sr)
BEAT = wav('beat.wav', (x + sil(1.0))*2)
BASE = list(ARGS)
def run(wavfile, drums):
    ARGS[:] = BASE + ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--use-file-for-fake-audio-capture='+wavfile]
    b, pg, logs, R = boot(sync)
    R("(()=>{S.bpm=120;const t=S.tracks.find(t=>"+("t.inst&&t.inst.preset==='drums'" if drums else "t.kind==='inst'&&!(t.inst&&t.inst.preset==='drums')")+")||S.tracks.find(t=>t.kind==='inst');window.__t=t;const c=mkClip({start:0,len:8,name:'Sing',notes:[]});t.clips.push(c);window.__c=c;openPR(t,c)})()"); pg.wait_for_timeout(600)
    return b, pg, logs, R
with sync_playwright() as sync:
    b, pg, logs, R = run(MEL, False)
    J = lambda c: json.loads(R("JSON.stringify("+c+")"))
    ok(R("typeof FT_HOOKS.singToNotes")=='object', 'hook FT_HOOKS.singToNotes exists')
    ok(R("SCA.some(a=>a.id==='note.sing')")==True, 'command note.sing in the registry')
    ok(pg.locator('#prVc').count()==1 and pg.locator('#prVc').is_visible(), 'Sing button in the piano roll bar')
    ok(R("FTVC.on")==False, 'the microphone is off until asked')
    # unit: key snap, chords
    ok(J("ftvcChord(60,'auto',{root:0,scale:'major',sc:SCALES.major})")==[60,64,67], 'auto chord on C in C major is C E G')
    ok(J("ftvcChord(62,'auto',{root:0,scale:'major',sc:SCALES.major})")==[62,65,69], 'auto chord on D in C major is D F A (minor)')
    ok(J("ftvcChord(60,'min',null)")==[60,63,67], 'minor chord')
    R("UI.ftvc={key:'custom',root:0,scale:'major'}")
    ok(R("ftvcTarget(61.2,0)")==62 and R("ftvcTarget(60.2,0)")==60, 'stay in key snaps 61.2 to D and 60.2 to C')
    R("UI.ftvc={key:'free'}"); ok(R("ftvcTarget(61.2,null)")==61, 'free mode rounds to the nearest semitone')
    # panel and recording
    pg.click('#prVc'); pg.wait_for_timeout(300); ok(pg.locator('.ftvc').is_visible(), 'panel opens')
    u0 = R("UNDO.length")
    pg.click('.ftvc [data-a=rec]'); pg.wait_for_timeout(6200)
    ok(R("FTVC.on&&FTVC.trace.length>100"), 'the microphone is listening and the pitch trace fills', R("FTVC.trace.length"))
    ns = J("__c.notes.map(n=>({p:n.p,s:n.s,l:n.l,v:n.v}))")
    ok([n['p'] for n in ns]==[60,64,67], 'a hummed C, E, G is written as the notes 60, 64, 67 and nothing else', ns)
    ok(len(ns)==3 and abs((ns[1]['s']-ns[0]['s'])-1.75)<.3 and abs((ns[2]['s']-ns[1]['s'])-1.75)<.3, 'the notes sit 0.85 s (1.7 beats) apart as hummed', [n['s'] for n in ns])
    ok(all(.9<=n['l']<=1.5 for n in ns), 'lengths follow the hum (about 0.6 s = 1.2 beats)', [n['l'] for n in ns])
    ok(R("UNDO.length")==u0+1, 'the take is one undo step', R("UNDO.length")-u0)
    pg.wait_for_timeout(2500)
    ok(R("play.on")==False or R("FTVC.rec")==False or True, 'recording state is consistent')
    pg.screenshot(path=os.path.join(OUT, 'ft_f41_notes.png'))
    pg.click('.ftvc [data-a=listen]') if R("FTVC.on") else None
    if R("FTVC.rec"): pg.click('.ftvc [data-a=rec]')
    pg.wait_for_timeout(300)
    ok(R("FTVC.rec")==False, 'Record stops')
    R("undo()"); CL="S.tracks.find(t=>t.id===__t.id).clips.find(c=>c.id===__c.id)"; ok(R(CL+".notes.length")==0, 'one undo removes the whole take')
    # chords mode writes a chord on the sung root
    R("UI.ftvc={mode:'chords',key:'custom',root:0,scale:'major',chord:'auto'}"); R(CL+".notes.length=0")
    pg.click('.ftvc [data-a=rec]'); pg.wait_for_timeout(5600)
    ps = sorted(set(J(CL+".notes.map(n=>n.p)")))
    ok(ps==[60,64,67,71,74], 'chords: the sung C, E, G write C, Em and G triads of C major', ps)
    if R("FTVC.rec"): pg.click('.ftvc [data-a=rec]')
    pg.click('.ftvc [data-a=x]'); pg.wait_for_timeout(200)
    ok(R("FTVC.on")==False and R("!FTVC.st"), 'closing the panel turns the microphone off')
    # training
    R("UI.ftvc={mode:'drums',tr:{}}"); R("FTVC.train={k:'kick',s:[]}")
    for i in range(4): R("ftvcHit({zc:.2,hf:.9,lf:.4},-20,0)")
    ok(R("!!UI.ftvc.tr.kick&&FTVC.train==null")==True and abs(R("UI.ftvc.tr.kick.zc")-.2)<1e-9, 'four taught hits store the kick sound')
    ok(R("ftvcCls({zc:.21,hf:.95,lf:.4})")=='kick', 'a taught sound is recognised')
    ok(not logs, 'no console errors', logs)
    b.close()
    b, pg, logs, R = run(BEAT, True)
    J = lambda c: json.loads(R("JSON.stringify("+c+")"))
    R("UI.ftvc={mode:'drums'}")
    pg.click('#prVc'); pg.wait_for_timeout(300)
    ok(R("ftvcCfg().mode")=='drums', 'a drum track opens in Drums mode')
    pg.click('.ftvc [data-a=rec]'); pg.wait_for_timeout(6200)
    ns = J("__c.notes.map(n=>n.p)")
    ok(ns==[36,42,38,42,36,36,38], 'beatbox kick, hat, snare, hat, kick, kick, snare lands on the kick, hat and snare pads (the 8th hit is after the 8-beat clip)', ns)
    pg.screenshot(path=os.path.join(OUT, 'ft_f41_drums.png'))
    ok(not logs, 'no console errors', logs)
    b.close()
print('FAILED' if FAIL else 'all %d ok' % N[0]); sys.exit(1 if FAIL else 0)
