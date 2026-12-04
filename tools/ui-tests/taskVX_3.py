#!/usr/bin/env python3
# for: task VX-3
"""Task VX-3 (Mouth Kit, lane V): a fake microphone beatboxes kick, hat, snare, hat, kick, hat, snare, open hat; the kit plays the matching pads live,
   a taught clap is learned from 8 hits, notes in a clip play the kit, and the kit saves and reopens in the .421 file.
   python3 tools/ui-tests/taskVX_3.py [index.html] [out dir]"""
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
    ok(R("!!PRESETS.vxkit&&PRESETS.vxkit.name==='Mouth Kit'"), 'Mouth Kit is an instrument preset')
    ok(J("Object.keys(VXKPRE)") == ['psy', 'techno', 'k808', 'acou'], 'kits: Psytrance, Techno, 808, Acoustic-ish', J("Object.keys(VXKPRE)"))
    ok(R("IBG.some(g=>g[2].includes('vxkit'))") and R("!!DVIRULE.vxkit"), 'in the instrument browser (and Change), display-first rail open')
    ok(J("vxkParams('k808').vp.map(p=>p.type)") == ['kick', 'snare', 'chat', 'ohat', 'clap', 'rim', 'tom'], 'seven pads: kick, snare, closed hat, open hat, clap, rim, tom')
    # the classifier on fresh synthetic mouth sounds it was not built from
    acc = J("(()=>{let ok=0,n=0;for(const c of VXK_DEF)for(let s=7;s<=11;s++){const x=vxkSynth(c,48000,s);let on=0;while(Math.abs(x[on])<.01)on++;on-=48;const r=vxkClass(vxkFeat(x.subarray(on,on+48*21),48000),20,48000);n++;if(r.cls===c)ok++}return ok/n})()")
    ok(acc >= .85, 'the built-in examples tell kick, snare, closed and open hat apart', acc)
    pg.evaluate('r => AudioLab.build(r)', {'tracks': [{'name': 'Mouth', 'preset': 'vxkit', 'clips': [{'start': 0, 'len': 4, 'notes': [{'p': 36, 's': 0, 'l': .25, 'v': .9}, {'p': 42, 's': .5, 'l': .25, 'v': .9}, {'p': 38, 's': 1, 'l': .25, 'v': .9}, {'p': 46, 's': 1.5, 'l': .25, 'v': .9}]}]}]})
    pg.wait_for_timeout(600)
    R("UI.vxk=null;S.bpm=120;const t=S.tracks[0];selT=t.id;renderFx()"); pg.wait_for_timeout(400)
    d = J("(()=>{const d=fxin.querySelector('.dev[data-d=inst]');return{c:d&&d.className,cv:!!(d&&d.querySelector('canvas[data-k=vxk_main]')),lis:!!(d&&d.querySelector('[data-vkb=listen]')),eye:!!(d&&d.querySelector('.dvtr>.dveye'))}})()")
    ok(d['c'] and 'dvf' in d['c'] and d['cv'] and d['lis'] and d['eye'], 'device: DV frame, eye, the pads picture and a Listen button', d)
    rn = R("(async()=>{const bf=await renderMix(48000,0,1.2,0,false,null,false);const a=bf.getChannelData(0);let pk=0,nan=0;for(const v of a){if(v!==v)nan++;else pk=Math.max(pk,Math.abs(v))}return{pk,nan}})()")
    ok(rn['nan'] == 0 and rn['pk'] > .05, 'notes in a clip play the kit in an export (not silent, no NaN)', rn)
    ok(R("VXKT.live")==None, 'the microphone is off until Listen is pressed')
    pg.locator('[data-vkb=listen]').first.click(); pg.wait_for_timeout(6500)
    ok(R("!!VXKT.live"), 'Listen opens the microphone')
    hs = J("VXKT.live?VXKT.live.hits.filter(h=>!h.tch).map(h=>[h.cls,+h.conf.toFixed(2),+h.v.toFixed(2),h.up||0]):[]")
    sym = ''.join({'kick': 'K', 'snare': 'S', 'chat': 'H', 'ohat': 'O'}.get(h[0], '?') for h in hs)
    best = max((sum(1 for i, ch in enumerate(sym) if ch == PAT[(i+o) % 8]) for o in range(8)), default=0)
    ok(len(hs) >= 12, 'every beatboxed hit triggers a pad', len(hs))
    ok(best >= .85*len(sym), 'the pads follow the pattern kick, hat, snare, hat, kick, hat, snare, open hat', (sym, best))
    ok(all(.3 <= h[2] <= 1 for h in hs), 'velocity from loudness, between 0.3 and 1', [h[2] for h in hs][:8])
    pg.screenshot(path=os.path.join(OUT, 'vx3_dark.png'))
    R("tmApply('chart')"); pg.wait_for_timeout(700); pg.screenshot(path=os.path.join(OUT, 'vx3_light.png')); R("tmApply('orbit')")
    # teach the clap pad: 8 hits (three quick noise bursts, like a sharp "ka")
    R("""(()=>{const t=S.tracks[0],L=VXKT.live;t.inst.vsel=4;VXKT.teach={t,cls:'clap',n:0};const sr=48000;
      const clap=s=>{let q=s*977+3;const rn=()=>{q=(q*1103515245+12345)&0x7fffffff;return q/1073741824-1};const x=new Float32Array(sr*.05);let a=0,b=0;for(let i=48;i<x.length;i++){const t=(i-48)/sr,z=rn();a+=.35*(z-a);const bp=a-b;b+=.05*(a-b);const k=Math.floor(t/.008);x[i]=bp*.6*(k<3?Math.exp(-(t-k*.008)/.002):Math.exp(-t/.04))}return x};
      for(let s=1;s<=8;s++){const x=clap(s),fs={};for(const D of[12,20,30])fs[D]=vxkFeat(x.subarray(0,48*(D+1)),sr);vxkFrame(L,{h:900+s,t:ctx.currentTime,pk:-14-s,fs})}
      const y=clap(20);window.__clap=vxkClass(vxkFeat(y.subarray(0,48*21),sr),20,sr).cls;window.__kick=vxkClass(vxkFeat((()=>{const x=vxkSynth('kick',sr,9);let o=0;while(Math.abs(x[o])<.01)o++;return x.subarray(o-48,o+48*20)})(),sr),20,sr).cls})()""")
    ok(J("(UI.vxk.ex.clap||[]).length") == 8 and R("VXKT.teach") is None, 'Teach learns 8 hits for the clap pad, then stops by itself')
    ok(R("window.__clap") == 'clap' and R("window.__kick") == 'kick', 'a new clap now plays the clap pad; a kick still plays the kick', [R("window.__clap"), R("window.__kick")])
    ok(R("JSON.parse(localStorage.getItem('audiolab-ui')||'{}').vxk!==undefined||(saveUINow(),JSON.parse(localStorage.getItem('audiolab-ui')).vxk.ex.clap.length===8)"), 'the taught sounds are kept per user (saved with the user settings)')
    # the pad knobs and the kit preset
    R("(()=>{const t=S.tracks[0];instApply(t.inst,'k808')})()"); pg.wait_for_timeout(300)
    ok(R("S.tracks[0].inst.vp[0].kp") == 'trap', 'the 808 kit sets the pads (kick from the Trap 808 designer)')
    nt = R("[...fxin.querySelectorAll('.dev[data-d=inst] input,.dev[data-d=inst] select,.dev[data-d=inst] .knob,.dev[data-d=inst] button')].filter(e=>!(e.title||(e.tagName==='BUTTON'&&e.textContent.trim())||e.getAttribute('aria-label')||e.closest('[title]'))).length")
    ok(nt == 0, 'every control has a tooltip', nt)
    rt = R("""(async()=>{S.tracks[0].inst.vp[1].tune=3;const{blob}=await pfPack(curP());const K=await unpackProject(new File([blob],'R.421'));const a=K.project.tracks[0].inst,b=S.tracks[0].inst;
      return a.preset==='vxkit'&&JSON.stringify(a.vp)===JSON.stringify(b.vp)&&a.lat===b.lat&&a.ipk==='k808'?'same':'differs'})()""")
    ok(rt == 'same', 'the Mouth Kit and its pads save and reopen in the .421 file', rt)
    pg.locator('[data-vkb=forgetall]').first.click(); pg.wait_for_timeout(200)
    ok(J("Object.keys(UI.vxk.ex).length") == 0, 'Forget all goes back to the built-in examples')
    pg.locator('[data-vkb=listen]').first.click(); pg.wait_for_timeout(300)
    ok(R("VXKT.live")==None, 'Listen again closes the microphone')
    errs = [l for l in logs if 'AudioContext' not in l and '404' not in l]
    ok(not errs, 'no console errors', errs[:3])
    b.close()
print('\n%d checks, %d failed' % (N[0], len(FAIL))); sys.exit(1 if FAIL else 0)
