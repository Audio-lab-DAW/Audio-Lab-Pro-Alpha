#!/usr/bin/env python3
# for: task VX-1
"""Task VX-1 (Sing Synth, lane V): a fake microphone hums three slightly sharp notes; the synth plays them corrected into the key, never the raw voice.
   python3 tools/ui-tests/taskVX_1.py [index.html] [out dir]"""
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
    ok(R("!!PRESETS.vxsyn&&PRESETS.vxsyn.name==='Sing Synth'"), 'Sing Synth is an instrument preset')
    ok(J("Object.keys(VXSPRE)") == ['init', 'psy', 'acid', 'roll', 'pad', 'pluck', 'screech'], 'presets: Init, Psy lead, Acid line, Rolling bass, Pad, Pluck, Screech', J("Object.keys(VXSPRE)"))
    ok(R("IBG.some(g=>g[2].includes('vxsyn'))"), 'in the instrument browser (and so in Change)')
    ok(R("!!DVIRULE.vxsyn&&DVIRULE.vxsyn.open===true"), 'display-first: rail open by DVIRULE')
    ok(J("vxsParams('roll')")['g16'] == 'roll' and J("vxsParams('roll')")['oct'] == -2, 'Rolling bass preset: two octaves down, rolling 16th gate')
    pg.evaluate('r => AudioLab.build(r)', {'tracks': [{'name': 'Sing', 'preset': 'vxsyn', 'clips': [{'start': 0, 'len': 4, 'notes': [{'p': 57, 's': 0, 'l': 1, 'v': .9}, {'p': 60, 's': 1, 'l': 1, 'v': .9}]}]}]})
    pg.wait_for_timeout(600)
    R("S.bpm=120;const t=S.tracks[0];selT=t.id;t.inst.key='0';t.inst.scale='major';t.inst.rt=0;t.inst.glide=0;t.inst.vib=-100;t.inst.lat='balanced';renderFx()"); pg.wait_for_timeout(400)
    d = J("(()=>{const d=fxin.querySelector('.dev[data-d=inst]');return{c:d&&d.className,cv:!!(d&&d.querySelector('canvas[data-k=vxs_main]')),lis:!!(d&&d.querySelector('[data-vxb=listen]')),eye:!!(d&&d.querySelector('.dvtr>.dveye'))}})()")
    ok(d['c'] and 'dvf' in d['c'] and d['cv'] and d['lis'] and d['eye'], 'device: DV frame, eye, the picture and a Listen button', d)
    ok(R("VXS.live")==None, 'the microphone is off until Listen is pressed')
    # note mode: the clip renders through the same synth, no NaN, not silent
    rn = R("(async()=>{const bf=await renderMix(48000,0,2.2,0,false,null,false);const a=bf.getChannelData(0);let pk=0,nan=0;for(const v of a){if(v!==v)nan++;else pk=Math.max(pk,Math.abs(v))}return{pk,nan}})()")
    ok(rn['nan'] == 0 and rn['pk'] > .02, 'notes in a clip play the Sing Synth in an export (not silent, no NaN)', rn)
    # live: hum into the fake microphone
    pg.locator('[data-vxb=listen]').first.click(); pg.wait_for_timeout(300)
    R("(()=>{const L=VXS.live;if(!L)return 0;const an=ctx.createAnalyser();an.fftSize=2048;L.node.connect(an);window.__an=an;window.__pk=0;window.__iv=setInterval(()=>{const a=new Float32Array(2048);an.getFloatTimeDomainData(a);for(const v of a)window.__pk=Math.max(window.__pk,Math.abs(v))},20);return 1})()")
    pg.wait_for_timeout(5200)
    ok(R("!!VXS.live"), 'Listen opens the microphone')
    tr = J("VXS.live?VXS.live.trace.map(x=>[+x[1].toFixed(2),+x[2].toFixed(2),x[3]]):[]")
    raw = [x[0] for x in tr if x[0] > 0]; out = [x[1] for x in tr if x[1] > 0]; tg = sorted(set(round(x[2]) for x in tr if x[2] > 0))
    ok(len(raw) > 200, 'the pitch trace fills while humming', len(raw))
    ok(set([60, 64, 67]).issubset(set(tg)) and all(t in (60, 64, 67) for t in tg), 'the corrected notes are C, E and G of C major', tg)
    rs = [r for r in raw if abs(r - 60.35) < .3]; ok(len(rs) > 20, 'the sung pitch is about 35 cents sharp of C', (len(rs), raw[:5]))
    good = [o for o in out if abs(o - round(o)) < .06]; ok(len(good) > .85*len(out), 'with strength 100% and retune 0 the synth plays exactly on the notes', (len(good), len(out)))
    ok(R("window.__pk") > .02, 'the synth sounds while humming', R("window.__pk"))
    pg.screenshot(path=os.path.join(OUT, 'vx1_dark.png'))
    R("tmApply('chart')"); pg.wait_for_timeout(700); pg.screenshot(path=os.path.join(OUT, 'vx1_light.png')); R("tmApply('orbit')")
    # the presets change the sound and the correction
    R("(()=>{const t=S.tracks[0];Object.assign(t.inst,vxsParams('psy'),{ipk:'psy'});vxsPush(t.inst);renderFx()})()"); pg.wait_for_timeout(300)
    ok(R("S.tracks[0].inst.uni")==5, 'a preset sets the synth (Psy lead: 5 unison voices)')
    for tb in ['s', 'e', 'v']:
        pg.locator('[data-vxb="vtab:%s"]' % tb).first.click(); pg.wait_for_timeout(200)
    nt = R("[...fxin.querySelectorAll('.dev[data-d=inst] input,.dev[data-d=inst] select,.dev[data-d=inst] .knob,.dev[data-d=inst] button')].filter(e=>!(e.title||(e.tagName==='BUTTON'&&e.textContent.trim())||e.getAttribute('aria-label')||e.closest('[title]'))).length")
    ok(nt == 0, 'every control has a tooltip', nt)
    pg.locator('[data-vxb=listen]').first.click(); pg.wait_for_timeout(300)
    ok(R("VXS.live")==None, 'Listen again closes the microphone')
    errs = [l for l in logs if 'AudioContext' not in l and '404' not in l]
    ok(not errs, 'no console errors', errs[:3])
    b.close()
print('\n%d checks, %d failed' % (N[0], len(FAIL))); sys.exit(1 if FAIL else 0)
